---
description: Reverse engineer a file, binary, app, API, protocol or firmware image and explain how it works
argument-hint: <path | URL | description of target> [what you want to learn]
---

Reverse engineer this target: $ARGUMENTS

Follow the `reverse-engineering` skill from this plugin:

1. Identify the target. If no target was given, ask for one. Confirm in one line what
   it is and that the user may analyze it (their own, CTF, authorized, malware for defense).
2. If REA's MCP tools (server `rea`) are available, use them as the main analysis
   engine and follow their tool descriptions. Either way, for a local file, run the
   triage script first:
   `python3 -I "${CLAUDE_PLUGIN_ROOT}/skills/reverse-engineering/scripts/triage.py" "<file>"`
   For a URL or API, start from the web-and-api playbook instead.
3. Choose the matching playbook from the skill's `references/` and work the
   hypothesize → test → record loop. Never run an untrusted executable on the host.
4. Finish with the write-up the skill describes (what it is, how it works, evidence,
   artifacts, unknowns), focused on the question the user asked.

For large targets (whole apps, firmware, many binaries), delegate subtasks to the
`re-analyst` agent so each one runs in its own context, and merge what they find.
