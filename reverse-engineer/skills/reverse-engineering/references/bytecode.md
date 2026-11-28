# Managed code and bytecode

Decompilers recover near-source here, so don't read disassembly unless the code is
obfuscated beyond what they handle.

| Target | Tell | Tool |
|---|---|---|
| .NET (exe/dll) | triage says `dotnet: true`, imports `mscoree.dll` | `ilspycmd -p -o out/ file.dll`, dnSpyEx (GUI), de4dot to deobfuscate |
| Java JAR / class | `PK` + `META-INF/MANIFEST.MF`, `CAFEBABE` + version | `jadx`, CFR (`java -jar cfr.jar x.jar --outputdir out`), Procyon |
| Android APK | ZIP with `AndroidManifest.xml`, `classes*.dex` | `jadx -d out app.apk`; `apktool d app.apk` for resources/smali |
| iOS IPA | ZIP with `Payload/*.app/` | Mach-O inside is native ([binaries.md](binaries.md)); `class-dump`; App Store binaries are encrypted, so only decrypted builds you own can be read |
| Python .pyc | triage `pyc` version | `pycdc` (good to 3.12-ish), `decompyle3`/`uncompyle6` (≤3.8), else `python -m dis` with the matching version |
| PyInstaller exe | strings `MEIPASS` / `PyInstaller` | `pyinstxtractor` → .pyc files → as above |
| Nuitka / Cython | `.so`/`.pyd` with Python C-API imports | native: treat as binary, look for `__pyx_` strings |
| Electron app | `resources/app.asar` | `npx @electron/asar extract app.asar out/` → JS |
| WebAssembly | `\0asm` | `wasm2wat`, `wasm-decompile` (WABT), Ghidra wasm plugin; check the `name` custom section and the JS glue |
| Lua | `\x1bLua` | `unluac` (5.1–5.4), `luadec` |
| Go / Rust | native | see [binaries.md](binaries.md) |
| Flutter (Android/iOS) | `libapp.so` + `libflutter.so` | blutter / reFlutter to recover Dart snapshot names |
| React Native | `index.android.bundle` | plain JS, or Hermes bytecode → `hermes-dec` |
| Unity | `Assembly-CSharp.dll` → .NET; IL2CPP (`global-metadata.dat`) | ILSpy; Il2CppDumper for IL2CPP |

## Workflow
1. Decompile into a directory **outside** the project's source tree.
2. Grep the output for entry points (`main`, `Application`, `onCreate`, `MainActivity`
   from the manifest), and for URLs, keys and strings related to the user's question.
3. For obfuscated names (`a.b.c`), rename as you understand things; jadx and dnSpy let you
   save renames. Run string-decryption routines statically by porting them to a script,
   not by running the app.
4. For mobile apps, the API is usually what the user really wants: find the HTTP client
   (OkHttp/Retrofit interfaces, `NSURLSession`, `fetch`) and the base URL, then confirm
   live with [web-and-api.md](web-and-api.md).
