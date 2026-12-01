"""Guard rail: application code must never reference game processes, memory,
anti-cheat, game install folders or input automation."""
from pathlib import Path

from app.core.safety import FORBIDDEN_PATTERNS

ROOT = Path(__file__).resolve().parents[1]


def test_no_game_access_code():
    offenders = []
    for path in list((ROOT / "app").rglob("*.py")) + [ROOT / "main.py"]:
        if path.name == "safety.py":
            continue
        text = path.read_text(encoding="utf-8").lower()
        for pat in FORBIDDEN_PATTERNS:
            if pat in text:
                offenders.append(f"{path.relative_to(ROOT)}: {pat}")
    assert not offenders, offenders


def test_requirements_have_no_input_or_process_libraries():
    req = (ROOT / "requirements.txt").read_text().lower()
    for bad in ("psutil", "pymem", "pyautogui", "pynput", "pywin32", "keyboard", "mouse"):
        assert bad not in req
