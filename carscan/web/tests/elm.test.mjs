// Run with: node --test carscan/web/tests/*.test.mjs
import assert from "node:assert/strict";
import test from "node:test";
import { Elm } from "../elm.js";

function fakeTransport() {
  const t = { sent: [], onData: () => {}, async write(s) { t.sent.push(s); } };
  return t;
}

test("Elm resolves a reply at the prompt, even across chunks", async () => {
  const t = fakeTransport();
  const elm = new Elm(t);
  const p = elm.send("0100");
  await Promise.resolve();
  t.onData("41 00 BE");
  t.onData(" 1F A8 13\r\r>");
  assert.equal(await p, "41 00 BE 1F A8 13\r\r>");
  assert.deepEqual(t.sent, ["0100\r"]);
});

test("Elm drops a late reply after a timeout instead of handing it to the next command", async () => {
  const t = fakeTransport();
  const elm = new Elm(t, { drainMs: 200 });
  await assert.rejects(elm.send("010C", 20), /No reply to 010C/);
  const next = elm.send("03");
  await new Promise((r) => setTimeout(r, 10));
  t.onData("41 0C 1A F8\r\r>"); // late reply to 010C
  await new Promise((r) => setTimeout(r, 10));
  assert.ok(t.sent.includes("03\r"), "03 sent after the drain");
  t.onData("43 01 01 71\r\r>");
  assert.equal(await next, "43 01 01 71\r\r>");
});

test("Elm rejects pending and later sends after close", async () => {
  const t = fakeTransport();
  const elm = new Elm(t);
  const p = elm.send("ATZ");
  await Promise.resolve();
  elm.close();
  await assert.rejects(p, /disconnected/);
  await assert.rejects(elm.send("ATI"), /disconnected/);
});
