# reverse-engineer: a Claude Code plugin

Teaches Claude to reverse engineer things you're allowed to analyze: native binaries,
.NET/Java/Android/Python/WASM programs, unknown file formats and save files, private
web and mobile APIs, minified JS, network/serial/BLE/USB protocols, and firmware
images. You get a verified explanation of how the target works, plus working
artifacts such as parsers, API clients and extracted files.

## What's inside

| Piece | Path | What it does |
|---|---|---|
| Skill | `skills/reverse-engineering/SKILL.md` | Loads automatically when you ask to reverse engineer, decompile or decode something. Covers scope checks, target routing, the hypothesize → test → record loop and the final write-up. |
| Playbooks | `skills/reverse-engineering/references/*.md` | Binaries, bytecode/decompilation, file formats, web & API, protocols, firmware. |
| Triage script | `skills/reverse-engineering/scripts/triage.py` | Python stdlib only, and it never runs the target. Reports hashes, magic-byte detection, entropy map, headers (ELF, PE incl. imports/.NET, Mach-O, Java, ZIP/APK/JAR/IPA/OOXML, gzip, PDF, PNG, SQLite, DEX, WASM, pyc), embedded-file signatures and interesting strings. Add `--json` for machine output. |
| Command | `/reverse-engineer:analyze <target> [question]` | Starts an analysis. |
| Agent | `re-analyst` | Runs bounded subtasks, such as each binary in a firmware image, in its own context. |

## Install

From Claude Code:

```
/plugin marketplace add usernamedddddd/Claude-
/plugin install reverse-engineer@claude-tools
```

Or, from a local checkout: `/plugin marketplace add ./path/to/Claude-`.

## Use

```
/reverse-engineer:analyze ./firmware.bin what services does this router run?
/reverse-engineer:analyze ./game.sav how are coins stored?
/reverse-engineer:analyze https://example.com map the search API and write a Python client
/reverse-engineer:analyze ./crackme find the password (CTF)
```

You can also just ask, for example "what is this file?" or "decompile this jar". The
skill triggers on its own.

To run the triage script by itself:

```bash
python3 reverse-engineer/skills/reverse-engineering/scripts/triage.py some.bin
python3 reverse-engineer/skills/reverse-engineering/scripts/triage.py some.bin --json | jq .details
```

Optional tools the playbooks use when installed: binutils, radare2/rizin, Ghidra,
binwalk, jadx, apktool, ilspycmd, pycdc, WABT, mitmproxy, Wireshark/tshark, sigrok.

## Ground rules

The plugin helps with your own files, devices and accounts, CTFs, authorized security
work, defensive malware analysis, and interoperability. It won't crack DRM or license
checks on software you don't own, break into other people's systems, or help build
malware. Untrusted executables are analyzed statically and never run on your machine.

## Tests

```bash
cd reverse-engineer && python3 -m pytest tests
```
