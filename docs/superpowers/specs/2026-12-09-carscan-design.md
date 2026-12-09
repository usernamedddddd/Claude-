# CarScan: OBD2 scanner web app for Veepeak BLE

## Intent
The user owns a Veepeak OBD2 adapter (Bluetooth LE model). They want a phone app that works
like a pro handheld scan tool (Autel / Topdon style): tile home screen, auto VIN, codes,
live data, readiness. Original look, no copied branding.

## Goals
- Connect to the Veepeak over Web Bluetooth and initialise the ELM327.
- Auto VIN on connect (mode 09 PID 02) with model year and maker from the VIN.
- Diagnose: stored (03), pending (07), permanent (0A) codes; short descriptions for common
  codes; clear codes (04) only after confirmation.
- Live Data: detect supported PIDs (01 00/20/40/60/80/A0/C0), list all decoded values,
  graph up to 4.
- Freeze Frame (mode 02) for the PIDs the car stored.
- I/M Readiness (01 01): monitors ready / not ready / n/a, MIL state, inspection verdict.
- Vehicle Info (09): VIN, calibration IDs, ECU name.
- Health Report: summary screen, save as a text file or share.

## Non-goals
- ABS, SRS, transmission-specific codes from manufacturer modules.
- Service resets, bidirectional tests, coding. These need licensed maker protocols.
- iPhone (Safari has no Web Bluetooth), Wi-Fi and classic-Bluetooth adapters.
- Logging to disk, cloud sync.

## Anti-goals
- Pretending to support features the adapter can't do.
- Clearing codes without an explicit confirm.

## Constraints
- Chrome on Android or desktop, HTTPS (or localhost).
- Same pattern as `dealbot/web`: plain HTML/JS modules, PWA, no build step, Node tests.

## Approaches
1. **Web Bluetooth PWA (chosen).** No app store, one codebase, works with BLE adapters.
2. Native Android / iOS app: store builds, more code, no feature gain for BLE.
3. Laptop program (Python): needs a laptop in the car.

## Design
- `carscan/web/logic.js`: pure functions, tested: response cleaning, PID table and
  decoders, supported-PID bitmaps, DTC parsing, readiness decoding, VIN decoding,
  mode 09 multi-frame parsing, report text.
- `carscan/web/app.js`: BLE transport (service `FFF0` write `FFF2` notify `FFF1`, fallback
  `FFE0`/`FFE1`, else any write+notify pair), command queue that waits for `>` prompt,
  ELM init (`ATZ ATE0 ATL0 ATS0 ATH0 ATSP0`), screens.
- `carscan/web/index.html`, `sw.js`, `manifest.webmanifest`, icon.

## Left to the builder
Exact visuals, DTC description list size, poll interval (~1 s budget split across PIDs).

## v2 (user decisions, 2026-12-09)
- **Native app**: Capacitor 8 wraps `carscan/web` into iOS and Android apps. Built on GitHub
  Actions (Android APK artifact; iOS simulator build, TestFlight when Apple secrets exist).
  The web build stays on GitHub Pages.
- **Transports**: Web Bluetooth (browser), `@capacitor-community/bluetooth-le` (native),
  Wi-Fi ELM327 over TCP via `capacitor-tcp-socket` (native only; default 192.168.0.10:35000).
- **New features**: full system scan (UDS 0x19 over CAN 11-bit, beta), Mode 06 test results,
  O2 sensor graphs, battery and cranking test, live data recording with playback and CSV export,
  scan history per vehicle, 0-60 / 0-100 / quarter-mile timing, live fuel economy and trip stats.
- **Still out**: service resets, bidirectional tests, coding (make-specific, risky).
- Calls made: UDS sweep covers request IDs 0x700-0x7F7 with reply = request + 8 (VW group
  + 0x6A); 29-bit CAN cars get the OBD scan only. Storage is localStorage.
