"""Render every page offscreen into PNGs (uses a throwaway data folder with sample sessions).

Usage: python tools/screenshots.py OUT_DIR
"""
import os
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["AIMAI_HOME"] = tempfile.mkdtemp(prefix="aimai-shots-")

from PySide6.QtWidgets import QApplication  # noqa: E402

from app.aim_engine.exercises import EXERCISES  # noqa: E402
from app.aim_engine.session import AimSession  # noqa: E402
from app.core.context import AppContext  # noqa: E402
from app.ui.main_window import NAV, MainWindow  # noqa: E402
from app.ui.theme import QSS  # noqa: E402


def seed(ctx):
    """Simulated sessions so charts have something to show. Screenshot data only."""
    import random
    rng = random.Random(7)
    for day in range(14, -1, -1):
        for ex in ("flick", "tracking", "reaction", "microflick"):
            s = AimSession(EXERCISES[ex], 1000, 700, seed=rng.randint(0, 9999), duration_ms=20000)
            t, skill = 0, 0.55 + (14 - day) * 0.02
            while not s.finished:
                t += 16
                if s.spec.kind == "tracking" and s.targets:
                    tg = s.targets[0]
                    s.move(tg.x + rng.gauss(0, tg.r / skill), tg.y)
                s.tick(t)
                if s.spec.kind == "click" and t % 400 < 16 and s.targets:
                    tg = s.targets[0]
                    s.click(tg.x + rng.gauss(0, tg.r * 1.1 / skill), tg.y + rng.gauss(0, tg.r / skill))
                if s.spec.kind == "reaction" and s.reaction_state == "go" and t - s.go_at_ms > rng.gauss(260 - day * 3, 25):
                    s.click(1, 1)
            when = (datetime.now() - timedelta(days=day)).isoformat(timespec="seconds")
            res = s.result()
            ctx.analytics.record_session(res, s.events, 5, started_at=when)
            ctx.progression.on_session(res)


def main(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication([])
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)
    ctx = AppContext.create()
    seed(ctx)
    ctx.lineups.create({"title": "Example: my own B recon", "map": "Bind", "agent": "Sova", "site": "B",
                        "ability": "Recon Bolt", "ability_type": "recon", "category": "execute",
                        "source": "screenshot sample"})
    w = MainWindow(ctx)
    w.resize(1440, 900)
    w.show()
    for key, _t, _c in NAV:
        w.navigate(key, **({"select": "haven"} if key == "maps" else {}))
        for _ in range(30):
            app.processEvents()
        w.grab().save(str(out / f"{key}.png"))
    print("saved to", out)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
