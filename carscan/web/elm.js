// ELM327 command queue: one command at a time; a reply ends at the ">" prompt.
export class Elm {
  constructor(transport, { drainMs = 1500 } = {}) {
    this.t = transport;
    this.buf = "";
    this.pending = null;
    this.drain = null; // set after a timeout until the adapter prints its prompt again
    this.drainMs = drainMs;
    this.chain = Promise.resolve();
    transport.onData = (s) => this.data(s);
  }

  data(s) {
    this.buf += s;
    if (!this.buf.includes(">")) return;
    const out = this.buf;
    this.buf = "";
    if (this.drain) { this.drain(); return; }
    if (this.pending) {
      const p = this.pending;
      this.pending = null;
      clearTimeout(p.timer);
      p.resolve(out);
    }
  }

  // After a timeout the adapter may still be busy. Send a bare CR (which stops a running
  // command) and wait for the prompt, so its late reply isn't read as the next command's.
  waitDrain() {
    return new Promise((resolve) => {
      const done = () => { clearTimeout(timer); this.drain = null; this.buf = ""; resolve(); };
      const timer = setTimeout(done, this.drainMs);
      this.drain = done;
      this.t.write("\r").catch(done);
    });
  }

  send(cmd, ms = 4000) {
    const run = () => new Promise((resolve, reject) => {
      if (this.closed) return reject(new Error("Adapter disconnected"));
      this.buf = "";
      const timer = setTimeout(() => {
        this.pending = null;
        this.stale = true;
        reject(new Error(`No reply to ${cmd}`));
      }, ms);
      this.pending = { resolve, reject, timer };
      this.t.write(`${cmd}\r`).catch((e) => { clearTimeout(timer); this.pending = null; reject(e); });
    });
    const go = async () => {
      if (this.stale && !this.closed) { this.stale = false; await this.waitDrain(); }
      return run();
    };
    const p = this.chain.then(go, go);
    this.chain = p.catch(() => {});
    return p;
  }

  close() {
    this.closed = true;
    if (this.drain) this.drain();
    if (this.pending) {
      clearTimeout(this.pending.timer);
      this.pending.reject(new Error("Adapter disconnected"));
      this.pending = null;
    }
  }
}
