"""Game-independence policy.

AIM.AI is a standalone trainer. It never touches the game installation, the
game process, its memory or its anti-cheat, and never automates input.
`tests/test_safety.py` scans the source tree for the patterns below and fails
the build if any appear outside this file.
"""

POLICY = (
    "AIM.AI runs fully standalone. It does not search for, read or modify game "
    "files, does not access any game process or its memory, does not inject "
    "code or install hooks, does not interact with anti-cheat software, and "
    "does not automate aiming, recoil, firing or any gameplay input. All "
    "knowledge is stored in AIM.AI's own files. No third-party tool can "
    "guarantee immunity from account enforcement; this separation is a design "
    "rule, not a guarantee."
)

# Case-insensitive substrings that must never appear in application code.
FORBIDDEN_PATTERNS = (
    "readprocessmemory",
    "writeprocessmemory",
    "openprocess",
    "createremotethread",
    "virtualallocex",
    "setwindowshookex",
    "sendinput",
    "mouse_event",
    "pymem",
    "psutil",
    "win32api",
    "pyautogui",
    "pynput",
    "valorant.exe",
    "valorant-win64-shipping",
    "riot client",
    "riotclientservices",
    "vgc.exe",
    "vgk.sys",
    "riot games\\",
    "riot games/",
    "lockfile",
)
