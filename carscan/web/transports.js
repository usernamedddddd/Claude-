// Ways to reach an ELM327 adapter. Each returns { name, write(text), disconnect(), onData, onClose }.
// The app sets onData/onClose; the Elm queue (elm.js) does the rest.

// Veepeak BLE adapters use service FFF0 (notify FFF1, write FFF2); many ELM327 clones use FFE0/FFE1.
const SERVICES = [0xfff0, 0xffe0, 0x18f0, "e7810a71-73ae-499d-8c15-faa9aef0c3f2"];
const NO_SERIAL = "This device has no serial service. Pick your OBD adapter (often named VEEPEAK or OBDII).";

const cap = () => globalThis.Capacitor;
export const isNative = () => !!cap()?.isNativePlatform?.();
export const platform = () => cap()?.getPlatform?.() || "web";
// Calls a native plugin through the Capacitor bridge directly, so the app needs no bundler.
// Promise methods use nativePromise; event listeners use nativeCallback (as @capacitor/core does).
export function plugin(name) {
  const c = cap();
  if (!c?.PluginHeaders?.some((p) => p.name === name)) throw new Error(`${name} is missing from this app build`);
  return new Proxy({}, {
    get: (_, method) => (method === "addListener"
      ? async (eventName, cb) => {
        const callbackId = await c.nativeCallback(name, "addListener", { eventName }, cb);
        return { remove: () => c.nativePromise(name, "removeListener", { eventName, callbackId }) };
      }
      : (opts = {}) => c.nativePromise(name, method, opts)),
  });
}

export const canBluetooth = () => isNative() || !!globalThis.navigator?.bluetooth;
export const canWifi = () => isNative();

function base(name) {
  return { name, onData: () => {}, onClose: () => {} };
}

// ---------- Web Bluetooth (Chrome on Android / desktop) ----------
async function webBle() {
  const device = await navigator.bluetooth.requestDevice({ acceptAllDevices: true, optionalServices: SERVICES });
  const server = await device.gatt.connect();
  let write = null, notify = null;
  for (const svc of await server.getPrimaryServices()) {
    let chars;
    try { chars = await svc.getCharacteristics(); } catch { continue; }
    const w = chars.find((c) => c.properties.write || c.properties.writeWithoutResponse);
    const n = chars.find((c) => c.properties.notify || c.properties.indicate);
    if (w && n) { write = w; notify = n; break; }
  }
  if (!write) { server.disconnect(); throw new Error(NO_SERIAL); }
  const t = base(device.name || "OBD adapter");
  t.write = async (text) => {
    const bytes = new TextEncoder().encode(text);
    for (let i = 0; i < bytes.length; i += 20) {
      const chunk = bytes.slice(i, i + 20);
      if (write.properties.writeWithoutResponse) await write.writeValueWithoutResponse(chunk);
      else await write.writeValue(chunk);
    }
  };
  t.disconnect = async () => { if (device.gatt.connected) device.gatt.disconnect(); };
  const decoder = new TextDecoder();
  notify.addEventListener("characteristicvaluechanged", (e) => t.onData(decoder.decode(e.target.value)));
  try { await notify.startNotifications(); } catch (e) { server.disconnect(); throw e; }
  device.addEventListener("gattserverdisconnected", () => t.onClose());
  return t;
}

// ---------- Native Bluetooth LE (iOS and Android app) ----------
const uuid = (n) => (typeof n === "number" ? `0000${n.toString(16).padStart(4, "0")}-0000-1000-8000-00805f9b34fb` : n.toLowerCase());
const toHex = (text) => [...new TextEncoder().encode(text)].map((b) => b.toString(16).padStart(2, "0")).join("");
function fromHex(hex) {
  const clean = String(hex || "").replace(/[^0-9a-f]/gi, "");
  const bytes = new Uint8Array(clean.length / 2);
  for (let i = 0; i < bytes.length; i++) bytes[i] = parseInt(clean.slice(i * 2, i * 2 + 2), 16);
  return new TextDecoder().decode(bytes);
}

async function nativeBle() {
  const Ble = plugin("BluetoothLe");
  await Ble.initialize({});
  const { deviceId, name } = await Ble.requestDevice({ optionalServices: SERVICES.map(uuid) });
  const t = base(name || "OBD adapter");
  const listeners = [await Ble.addListener(`disconnected|${deviceId}`, () => t.onClose())];
  const cleanup = async () => {
    for (const l of listeners) await l.remove().catch(() => {});
    await Ble.disconnect({ deviceId }).catch(() => {});
  };
  try {
    await Ble.connect({ deviceId, timeout: 15000 });
    const { services } = await Ble.getServices({ deviceId });
    let svc = null, w = null, n = null;
    for (const s of services) {
      const cw = s.characteristics.find((c) => c.properties.write || c.properties.writeWithoutResponse);
      const cn = s.characteristics.find((c) => c.properties.notify || c.properties.indicate);
      if (cw && cn) { svc = s.uuid; w = cw; n = cn; break; }
    }
    if (!svc) throw new Error(NO_SERIAL);
    listeners.push(await Ble.addListener(`notification|${deviceId}|${svc}|${n.uuid}`, (e) => t.onData(fromHex(e.value))));
    await Ble.startNotifications({ deviceId, service: svc, characteristic: n.uuid });
    const noResponse = !!w.properties.writeWithoutResponse;
    t.write = async (text) => {
      for (let i = 0; i < text.length; i += 20) {
        const opts = { deviceId, service: svc, characteristic: w.uuid, value: toHex(text.slice(i, i + 20)) };
        await (noResponse ? Ble.writeWithoutResponse(opts) : Ble.write(opts));
      }
    };
    t.disconnect = cleanup;
    return t;
  } catch (e) {
    await cleanup();
    throw e;
  }
}

export const bluetooth = () => (isNative() ? nativeBle() : webBle());

// ---------- Wi-Fi adapter over TCP (native app only) ----------
// Most Wi-Fi ELM327 adapters, Veepeak included, listen on 192.168.0.10:35000.
export async function wifi(host, port) {
  if (!isNative()) throw new Error("Wi-Fi adapters need the CarScan app. Browsers can't open a connection to them.");
  const Tcp = plugin("TcpSocket");
  let client;
  try {
    ({ client } = await Tcp.connect({ ipAddress: host, port, timeout: 8 }));
  } catch {
    throw new Error(`Couldn't reach the adapter at ${host}:${port}. Join its Wi-Fi network first${platform() === "android" ? ", and turn mobile data off if it still fails" : ""}.`);
  }
  let open = true;
  const t = base(`Wi-Fi ${host}`);
  t.write = (text) => Tcp.send({ client, data: text, encoding: "utf8" });
  t.disconnect = async () => { open = false; await Tcp.disconnect({ client }).catch(() => {}); };
  (async () => {
    while (open) {
      try {
        const r = await Tcp.read({ client, expectLen: 1024, timeout: 1, encoding: "utf8" });
        if (r.result) t.onData(r.encoding === "base64" ? atob(r.result) : r.result);
      } catch (e) {
        if (e.code === "TIMEOUT" || /time.?out/i.test(e.message || "")) continue; // no data this second
        if (open) { open = false; t.onClose(); }
      }
    }
  })();
  return t;
}
