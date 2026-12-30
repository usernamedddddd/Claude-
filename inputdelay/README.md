# Input Delay

A Windows 10/11 app that removes the keyboard and mouse delay that Windows settings can add.

It cannot make a key or button faster than the hardware sends it, and it has no fake "0 ms" sliders. Expect a big gain if your mouse polls at 125 Hz or Filter Keys is on. Otherwise the gain is small.

| Control | What it changes |
|---|---|
| Mouse polling test | Nothing. It measures how often the mouse reports. Change the rate in the mouse's own software. |
| Filter Keys off | Accessibility setting that can hold back quick key presses |
| USB power saving off | USB selective suspend in the active power plan, while plugged in |
| Background recording off | "Record what happened" in Windows captures |
| Game Mode on | Windows Game Mode |
| Windowed game optimization | "Optimizations for windowed games" (Windows 11) |
| Mouse acceleration off | "Enhance pointer precision". For accuracy, not delay. |
| Key repeat delay and speed | How a held key repeats. The first press is not faster. |

Original values are saved in `%AppData%\InputDelay\originals.json` before each change. Use **Undo** or **Undo all** before deleting the app.

It uses no drivers, hooks, macros or injected input, and does not touch game files. No app can promise how an anti-cheat will treat it.

If the window is black, run `InputDelay.exe --software`.

## Build

Needs the .NET 10 SDK. Works from Windows, Linux or macOS.

```
dotnet test inputdelay/tests
dotnet publish inputdelay/InputDelay.csproj -c Release -o inputdelay/publish
```
