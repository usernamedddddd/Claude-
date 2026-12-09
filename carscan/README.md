# CarScan

OBD2 scan tool for Veepeak adapters (and other ELM327 adapters): a web app in `web/`, also
built as iPhone and Android apps with [Capacitor](https://capacitorjs.com).

- **Diagnose:** stored, pending and permanent trouble codes, with descriptions; clear codes.
- **Full system scan (beta):** ABS, airbag, body and other modules over UDS on 11-bit CAN cars;
  clear codes per module.
- **Live data:** every sensor the car supports; graph up to 4; record, play back, export CSV.
- **Sensor tests:** Mode 06 self-test results with limits, O2 sensor graphs.
- **Battery test:** resting, cranking and charging voltage.
- **Performance:** 0-60 mph, 0-100 km/h, quarter mile with trap speed.
- **Trip and fuel:** live and average fuel economy, distance, fuel used, idle time.
- **Scan history:** every scan saved per vehicle.
- **Freeze frame:** the sensor snapshot saved when the check-engine light came on.
- **Inspection readiness:** emissions monitors and a likely pass/fail verdict.
- **Vehicle info:** VIN (with model year and make), ECU name, calibration ID, protocol, battery voltage.
- **Health report:** a text summary to save or share.

Service resets, actuator tests and coding are not included: they need each carmaker's own
protocols and can damage modules if done wrong.

| | Bluetooth LE adapter | Wi-Fi adapter |
|---|---|---|
| iPhone app | yes | yes |
| Android app | yes | yes |
| Chrome (Android, computer) | yes | no |
| Safari / iPhone browser | no | no |

## Get the apps

The **CarScan apps** workflow (`.github/workflows/carscan-apps.yml`) builds both apps on every push
to `carscan/`.

- **Android:** open the workflow run on GitHub, download the `app-debug` artifact, unzip it and
  open `app-debug.apk` on the phone (allow installing from your browser or files app).
- **iPhone:** Apple only allows installs through TestFlight or the App Store, which needs an
  Apple Developer account ($99/year). Create an app with bundle ID `app.carscan.obd` in App Store
  Connect, add the four secrets listed at the top of the workflow, and every push to the default
  branch uploads a TestFlight build. Install the TestFlight app on the iPhone to get it.

To work on the native apps locally: `cd carscan && npm install && npx cap sync`, then
`npx cap open ios` (Xcode, Mac only) or `npx cap open android` (Android Studio).

## Use it

1. Plug the Veepeak into the OBD2 port under the dash and turn the ignition on.
2. **Bluetooth adapter:** open the app (or the web app in Chrome), tap **Connect Bluetooth
   adapter** and pick it (often named `VEEPEAK`, `OBDII` or `OBDBLE`). Don't pair it in phone
   settings; the app connects itself.
3. **Wi-Fi adapter (apps only):** join the adapter's Wi-Fi network in phone settings, then tap
   **Connect Wi-Fi adapter**. The default address is `192.168.0.10`, port `35000`; change it under
   *Wi-Fi adapter address* if yours differs. On Android, turn mobile data off if it can't connect.

The app is published with the deal finder to GitHub Pages at `/carscan/`. Web Bluetooth only
works over HTTPS or on `localhost`. To try it locally:

```sh
cd carscan/web && python3 -m http.server 8000   # then open http://localhost:8000
```

**Try with a demo car** runs the whole app against a simulated car, with no adapter.

## Tests

```sh
node --test carscan/web/tests/*.test.mjs   # or: cd carscan && npm test
```
