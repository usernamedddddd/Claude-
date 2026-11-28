---
name: reverse-engineering
description: Reverse engineer an unknown artifact and explain how it works. Use when the user wants to understand, decode, document or reimplement something without its source or spec, such as a binary or executable (ELF/PE/Mach-O), a .NET/Java/Python/Go/Rust/WASM program, an unknown or proprietary file format, a web or mobile app's private API, a network or serial protocol, firmware or a device image, obfuscated or minified JavaScript, a save file, a database, or a CTF crackme. Triggers include "reverse engineer", "what is this file", "how does this work", "decompile", "disassemble", "decode this format", "figure out this API", "unpack", "deobfuscate" and "crackme".
---

# Reverse engineering anything

The goal is a **verified model of how the target works**, written up so someone else
could reproduce it. That might be a format spec, an API client, annotated pseudocode,
a protocol diagram or a working parser. Guessing doesn't count. Every claim should
trace back to something you observed.

## 0. Scope check (do this first, briefly)

Reverse engineering is legitimate and common. Typical reasons are interoperability,
security research, malware analysis, CTFs, recovering your own data, debugging, and
learning. Before you start, confirm in one line what the target is and that the user
owns it or is authorized to analyze it. Don't lecture. Help fully with:
- the user's own files, devices, accounts and software;
- CTF challenges and crackmes;
- analyzing malware samples for defense, in a sandbox, without running them on the host;
- interoperability: reading a format or talking to an API the user is entitled to use.

Decline or redirect: cracking license checks or DRM on software the user doesn't own,
pirating, getting into other people's accounts or systems, bypassing anti-cheat for
online play, or building malware from what you learn. If an analysis turns up
credentials or personal data, report that they exist without spreading them further.

## REA tools (preferred when connected)

This plugin starts the **REA** ("Reverse Engineer Anything", rea.tools, MIT) MCP
server as `rea`, pinned to `rea-agents@6.10.1`. When its tools show up in your tool
list, use them as the main engine. They inspect Electron/JS apps statically, map
websites and APIs, and drive Ghidra, Hopper, IDA or JEB for native, Android and .NET
targets, returning structured results with file and line references. Follow the
connected server's own tool descriptions, which are the source of truth. Keep
`triage.py` and the playbooks below for first-pass identification, for anything REA
doesn't cover, and as the fallback when REA isn't connected.

If the REA tools are missing or say a provider needs attention, don't guess. Tell
the user what's wrong:
- REA needs Node.js 22.23.4+, 24.22.1+ or 26.12.1+ on PATH, and network access to npm
  the first time it starts.
- Native binaries need an analysis provider. For Ghidra, install Ghidra 12.2 and
  JDK 25+, then export `GHIDRA_INSTALL_DIR` and `JAVA_HOME` before starting Claude.
  Hopper and IDA are the other options. Check one with
  `npx -y rea-agents@6.10.1 doctor --provider ghidra --json`.
- Don't also run `rea setup --client claude_code`. That would register a second
  REA server next to this plugin's.

## 1. Identify the target type

| Target | Start with | Playbook |
|---|---|---|
| Any unknown file | `triage.py FILE` | this file, §2 |
| Native executable or library (ELF/PE/Mach-O) | triage, then `file`, `readelf`/`objdump`, disassembly | [references/binaries.md](references/binaries.md) |
| Managed or bytecode (.NET, JVM/JAR/APK/DEX, .pyc, WASM, Lua, PyInstaller) | Decompile. Don't disassemble it as native code. | [references/bytecode.md](references/bytecode.md) |
| Unknown or proprietary data format, save file, database | triage, hexdump, diff several samples | [references/file-formats.md](references/file-formats.md) |
| Web app or HTTP API, minified or obfuscated JS | Capture traffic, read the JS bundle | [references/web-and-api.md](references/web-and-api.md) |
| Mobile app (APK/IPA) | Unzip, decompile, then capture traffic | [references/bytecode.md](references/bytecode.md) + [references/web-and-api.md](references/web-and-api.md) |
| Network, serial, BLE or USB protocol | Capture, then segment and diff | [references/protocols.md](references/protocols.md) |
| Firmware, flash dump, disk or device image | triage, carve embedded signatures, extract filesystems | [references/firmware.md](references/firmware.md) |

Read only the playbook you need.

## 2. Universal triage

Always start here, whatever the target.

```bash
python3 -I <skill-dir>/scripts/triage.py TARGET            # human-readable report
python3 -I <skill-dir>/scripts/triage.py TARGET --json     # machine-readable
```

`<skill-dir>` is the directory holding this SKILL.md. Inside the plugin that's
`${CLAUDE_PLUGIN_ROOT}/skills/reverse-engineering`. The script uses only the Python
standard library and never executes the target. It reports:
- hashes (worth noting for lookups and reports), the format detected from magic bytes,
  and parsed headers for ELF, PE (including imported DLLs and .NET), Mach-O, Java class,
  ZIP/APK/JAR/OOXML/IPA, gzip, PDF (JS, embedded files, OpenAction), PNG (trailing data),
  SQLite (table names), DEX, WASM sections and .pyc version;
- entropy for the whole file and per 4 KiB block. Above about 7.2 means compressed or
  encrypted. A high-entropy section inside an executable usually means it's packed;
- **embedded signatures at non-zero offsets**, which point to files appended or nested
  inside (firmware, droppers, polyglots);
- interesting strings (URLs, IPs, emails, filesystem paths, secret-like tokens, AWS
  keys, JWTs) plus a sample of the ASCII and UTF-16 strings.

Then add whatever system tools are installed (check with `command -v`):
`file`, `strings -n 8` / `strings -el`, `xxd | head`, `readelf -a`, `objdump -d`,
`nm -D`, `ldd` (**only on trusted binaries**, since it can run code), `binwalk`,
`radare2`/`rizin`, Ghidra headless, `jadx`, `ilspycmd`, `pycdc`, `wasm2wat`.
If a tool is missing, say so and offer to install it with the package manager.
Don't pretend you ran it.

## 3. Work loop

1. **Hypothesize.** Use triage results and context (file name, where it came from,
   strings) to form a specific hypothesis, for example "this is a zlib-compressed
   payload behind a 16-byte header with a length at offset 8".
2. **Test it.** Write a small script that parses, decodes or calls according to the
   hypothesis and checks it against real data, ideally **several samples**. Diffing
   samples that differ in one known way, such as a save before and after gaining one
   coin, is the most powerful technique there is.
3. **Record it.** Keep a running `NOTES.md` (or a section in your answer) with offsets,
   field meanings, function addresses, endpoints, and confidence (confirmed / likely /
   guess).
4. **Repeat** until the user's question is answered. Go breadth first: map the whole
   structure roughly before polishing any one field.

Safety rules throughout:
- **Never run an untrusted executable on the host.** Analyze it statically. Only run
  it dynamically when the user asks, and then only inside a disposable sandbox,
  container or VM with no secrets and limited network access. Treat files extracted
  from the target as untrusted too, and run any Python that reads them with `-I`.
- Work on a copy, never the original, especially for firmware or anything you patch.
- Keep any scripts you write in a separate directory from the extracted contents.

## 4. Deliverable

End with a write-up that matches what the user asked for:
- **What it is**: format, language and toolchain, purpose, in one paragraph.
- **How it works**: structure diagram, field table, control-flow summary, or the API
  endpoint list with request and response shapes.
- **Evidence**: offsets, addresses, hashes, and the commands or scripts that confirm it.
- **Artifacts**: a working parser, decoder, client, patched build (for the user's own
  software only), or an extracted file, saved in the project.
- **Unknowns**: what's still a guess and how to pin it down.

For malware or suspicious files, also include indicators of compromise (hashes,
domains, IPs, mutexes, paths) and a behaviour summary. Defang URLs in the report
(`hxxp://evil[.]com`).
