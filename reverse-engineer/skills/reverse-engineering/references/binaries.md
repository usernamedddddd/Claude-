# Native binaries (ELF, PE, Mach-O)

## Orient
- Triage output first: architecture, PIE/DLL, stripped?, imports, high-entropy sections,
  toolchain hints (Go, Rust, UPX, PyInstaller, .NET).
- If it's .NET, PyInstaller, Electron (`app.asar`), Java or Go-with-plugin, **stop** and use
  [bytecode.md](bytecode.md): decompiling beats disassembling.
- Packed (UPX: `upx -d copy.bin`; others: high entropy + tiny import table) → unpack
  first or analyze the unpacking stub; static strings will lie until then.

## Map the surface
```bash
readelf -hlSd bin | less        # ELF headers, segments, sections, needed libs
nm -D --defined-only bin        # exported symbols
objdump -T bin                  # dynamic symbols
objdump -p bin.exe              # PE imports/exports (binutils)
strings -n 8 bin | sort -u      # + strings -el for UTF-16 (Windows)
otool -L / -l bin               # Mach-O (macOS only)
```
Imports tell you capabilities: sockets/WinHTTP (network), CreateRemoteThread /
VirtualAllocEx (injection), Crypt*/EVP_* (crypto), RegSetValue (persistence),
ptrace/IsDebuggerPresent (anti-debug).

## Find the interesting code
1. Start from **strings**: an error message or URL → its cross-references → the function
   using it. In radare2: `r2 -A bin`, `izz~keyword`, `axt @ str.xxx`, `pdf @ fcn`.
2. Start from **imports**: xrefs to `connect`, `strcmp`, `memcmp`, crypto APIs.
3. Start from **entry / main**: for C, `__libc_start_main`'s first arg is `main`.
4. Decompile with Ghidra headless when available:
   ```bash
   analyzeHeadless /tmp/proj p -import bin -postScript DecompileAll.java -deleteProject
   ```
   or `r2 -A -qc 'pdg @ main'` with r2ghidra. Otherwise read `objdump -d -M intel`.

## Reading disassembly efficiently
- Calling conventions: SysV x64 args in rdi, rsi, rdx, rcx, r8, r9; Win64 rcx, rdx, r8, r9;
  AArch64 x0–x7; return in rax/x0.
- Rename as you go; write pseudocode in notes per function, bottom-up from leaves.
- Recognize constants: `0x67452301` MD5/SHA1 init, `0x6a09e667` SHA-256, `0x9e3779b9`
  TEA/XTEA, AES S-box `63 7c 77 7b`, CRC32 `0xedb88320`. Search for them with
  `rg -a` or r2 `/x`.
- Go: use `.gopclntab` for function names (`go tool objdump`, GoReSym, redress).
  Rust: demangle with `rustfilt`; panic strings reveal source paths.
- C++: `c++filt` symbols; vtables in `.rodata`; RTTI names give class names.

## Dynamic analysis (sandbox only, own/authorized software)
- `strace -f -e trace=file,network ./bin`, `ltrace`, `gdb -q bin` (`starti`, `b *addr`,
  `x/s`, `info registers`), Frida for hooking (`frida-trace -i 'recv*' ./bin`).
- Windows samples: never on the host; use an isolated VM. For malware, prefer static and
  public sandbox reports looked up by hash.

## Patching (user's own software / CTF only)
Patch a copy: find the conditional jump, flip `74`(je)↔`75`(jne) or NOP (`90`). Record
the file offset (= section raw offset + (VA − section VA)) and the original bytes.
