# CarScan

OBD2 scan tool in the browser for Veepeak Bluetooth LE adapters (and other BLE ELM327 adapters).

- **Diagnose:** stored, pending and permanent trouble codes, with descriptions; clear codes.
- **Live data:** every sensor the car supports; graph up to 4. US or metric units.
- **Freeze frame:** the sensor snapshot saved when the check-engine light came on.
- **Inspection readiness:** emissions monitors and a likely pass/fail verdict.
- **Vehicle info:** VIN (with model year and make), ECU name, calibration ID, protocol, battery voltage.
- **Health report:** a text summary to save or share.

It reads engine and emissions modules only (standard OBD2). ABS, airbag, body modules,
service resets and coding need manufacturer tools.

## Use it

1. Plug the Veepeak into the OBD2 port under the dash and turn the ignition on.
2. Open the app in **Chrome on Android** (or Chrome/Edge on a computer). iPhone browsers
   can't use Bluetooth. Don't pair the adapter in phone settings; the app connects itself.
3. Tap **Connect adapter** and pick the adapter (often named `VEEPEAK`, `OBDII` or `OBDBLE`).

The app is published with the deal finder to GitHub Pages at `/carscan/`. Web Bluetooth only
works over HTTPS or on `localhost`. To try it locally:

```sh
cd carscan/web && python3 -m http.server 8000   # then open http://localhost:8000
```

**Try with a demo car** runs the whole app against a simulated car, with no adapter.

## Tests

```sh
node --test carscan/web/tests/*.test.mjs
```
