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
| REA MCP server | `.mcp.json` | Starts [REA](https://rea.tools) (`npx -y rea-agents@6.10.1 mcp`, MIT), which gives Claude reverse-engineering tools for Electron/JS apps, websites and APIs, and native, Android and .NET targets through Ghidra, Hopper, IDA or JEB. The skill prefers it and falls back to `triage.py`. |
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

### REA requirements

- Node.js 22.23.4+, 24.22.1+ or 26.12.1+ on PATH. npm downloads `rea-agents` the
  first time the server starts.
- For native binaries, an analysis provider. With Ghidra, install Ghidra 12.2 and
  JDK 25+, then set `GHIDRA_INSTALL_DIR` and `JAVA_HOME` before starting Claude Code.
  Hopper and IDA are also supported; see [rea.tools/get-started](https://rea.tools/get-started/).
  To check one: `npx -y rea-agents@6.10.1 doctor --provider ghidra --json`.
- Don't also run `rea setup --client claude_code`, because that registers a second
  REA server. To update REA, bump the version in `.mcp.json`.

Ask Claude "check that REA is connected and list its tools" to confirm it's working.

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
