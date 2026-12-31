# Input Delay: design and plan

Approved in chat on 2026-12-30.

**Goal:** a Windows app, styled after a "controller zero delay" video, whose every control changes something real about keyboard and mouse input.

**Not goals:** fake per-key millisecond sliders, drivers, input injection, macros, game file changes, promises about anti-cheat, sharing code with other optimizer apps.

**Approaches considered**
- C# + Avalonia (picked): one `.exe`, and the same UI can be run and checked on Linux and Wine.
- PowerShell + WPF: smaller, but the UI could not be tested here.
- Web page: cannot change Windows settings.

**Rules**
- Save the original value to disk before the first change. If the save fails, change nothing.
- Read the setting back after writing. If Windows did not keep it, say so and restore it.
- A setting that Windows does not offer shows as unavailable instead of failing.
- Key lights work only while the app has focus. Nothing is recorded.

**Parts** (`inputdelay/`)
1. `Settings.cs`: settings, backup and undo, against a small `ISystem` interface. Tested with a fake.
2. `PollingMeter.cs`: report times in, Hz out. Tested.
3. `WindowsSystem.cs`: the real Windows calls. Round-trip tested on Windows in CI.
4. `MainWindow`: keyboard and mouse picture, glow colors, cards, polling test.
