// Run with: node --test carscan/web/tests/*.test.mjs
import assert from "node:assert/strict";
import test from "node:test";
import { isNative, plugin } from "../transports.js";

test("plugin() routes calls and listeners through the Capacitor bridge", async () => {
  const calls = [];
  globalThis.Capacitor = {
    isNativePlatform: () => true,
    PluginHeaders: [{ name: "TcpSocket", methods: [] }],
    nativePromise: async (p, m, o) => { calls.push([p, m, o]); return { client: 7 }; },
    nativeCallback: (p, m, o, cb) => { calls.push([p, m, o]); cb({ value: 1 }); return "cb1"; },
  };
  try {
    assert.equal(isNative(), true);
    const tcp = plugin("TcpSocket");
    assert.deepEqual(await tcp.connect({ ipAddress: "192.168.0.10", port: 35000 }), { client: 7 });
    let got = null;
    const l = await tcp.addListener("evt", (e) => { got = e; });
    assert.deepEqual(got, { value: 1 });
    await l.remove();
    assert.deepEqual(calls, [
      ["TcpSocket", "connect", { ipAddress: "192.168.0.10", port: 35000 }],
      ["TcpSocket", "addListener", { eventName: "evt" }],
      ["TcpSocket", "removeListener", { eventName: "evt", callbackId: "cb1" }],
    ]);
    assert.throws(() => plugin("Nope"), /missing/);
  } finally {
    delete globalThis.Capacitor;
  }
});
