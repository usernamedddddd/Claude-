"""Main window: sidebar navigation + lazily built pages."""
from __future__ import annotations

import logging

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QButtonGroup, QHBoxLayout, QMainWindow,
                               QPushButton, QStackedWidget, QVBoxLayout, QWidget)

from app import __version__
from app.core.context import AppContext

from .pages.agents import AgentsPage
from .pages.aim_lab import AimLabPage
from .pages.analytics import AnalyticsPage
from .pages.coach import CoachPage
from .pages.gamesense import GameSensePage
from .pages.command import CommandPage
from .pages.lineups import LineupsPage
from .pages.maps import MapsPage
from .pages.missions import MissionsPage
from .pages.playbook import PlaybookPage
from .pages.settings import SettingsPage
from .pages.strategy import StrategyPage
from .widgets import label

log = logging.getLogger(__name__)

NAV = [
    ("command", "◈  Command Center", CommandPage),
    ("aim", "◎  Aim Lab", AimLabPage),
    ("gamesense", "◬  Game Sense", GameSensePage),
    ("analytics", "▤  Analytics", AnalyticsPage),
    ("coach", "✦  AI Coach", CoachPage),
    ("maps", "▦  Map Intelligence", MapsPage),
    ("agents", "♟  Agents", AgentsPage),
    ("lineups", "➶  Lineup Lab", LineupsPage),
    ("strategy", "⚑  Strategy Builder", StrategyPage),
    ("playbook", "❏  Playbook", PlaybookPage),
    ("missions", "★  Daily Missions", MissionsPage),
    ("settings", "⚙  Settings", SettingsPage),
]


class MainWindow(QMainWindow):
    def __init__(self, ctx: AppContext):
        super().__init__()
        self.ctx = ctx
        self.setWindowTitle(f"AIM.AI V3 — {__version__}")
        self.resize(1440, 900)
        self.setMinimumSize(1100, 700)

        root = QWidget()
        root.setObjectName("root")
        h = QHBoxLayout(root)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        self.setCentralWidget(root)

        side = QWidget()
        side.setObjectName("sidebar")
        side.setFixedWidth(230)
        sv = QVBoxLayout(side)
        sv.setContentsMargins(0, 0, 0, 12)
        sv.setSpacing(2)
        sv.addWidget(label("AIM.AI", "brand"))
        sv.addWidget(label("V3 · COMMAND", "brandSub"))
        self.group = QButtonGroup(self)
        self.buttons: dict[str, QPushButton] = {}
        for i, (key, text, _cls) in enumerate(NAV):
            b = QPushButton(text)
            b.setObjectName("nav")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setToolTip(f"Ctrl+{i + 1}" if i < 9 else "")
            b.clicked.connect(lambda _=False, k=key: self.navigate(k))
            self.group.addButton(b)
            self.buttons[key] = b
            sv.addWidget(b)
            if i < 9:
                QShortcut(QKeySequence(f"Ctrl+{i + 1}"), self, activated=lambda k=key: self.navigate(k))
        sv.addStretch(1)
        sv.addWidget(label(f"  Standalone · local only\n  Knowledge patch {ctx.knowledge.patch}", "muted"))
        h.addWidget(side)

        self.stack = QStackedWidget()
        h.addWidget(self.stack, 1)
        self.pages: dict[str, QWidget] = {}
        self.statusBar().showMessage("Ready")
        self.navigate(ctx.config.get("ui", "last_page", "command") if
                      ctx.config.get("ui", "last_page", "command") in self.buttons else "command")

    def page(self, key: str):
        if key not in self.pages:
            cls = next(c for k, _t, c in NAV if k == key)
            p = cls(self.ctx, self)
            self.pages[key] = p
            self.stack.addWidget(p)
        return self.pages[key]

    def navigate(self, key: str, **kw) -> None:
        if key == "sens":  # the Sens Finder lives inside the Aim Lab now
            key, kw = "aim", {**kw, "finder": True}
        p = self.page(key)
        self.buttons[key].setChecked(True)
        self.stack.setCurrentWidget(p)
        try:
            p.refresh()
            if key == "maps" and kw.get("select"):
                p.select(kw["select"])
            if key == "agents" and "role" in kw:
                p.set_role(kw["role"])
            if key == "strategy" and kw.get("prefill"):
                pf = kw["prefill"]
                p.prefill(pf["map"], pf["agents"], pf.get("label", ""))
            if key == "aim" and kw.get("finder"):
                p.show_finder()
            if key == "aim" and kw.get("select"):
                p.mode_tabs.setCurrentIndex(0)
                p.select(kw["select"])
            if key == "lineups":
                if kw.get("agent") or kw.get("map"):
                    p.clear_filters()
                    p.set_filter(agent=kw.get("agent"), map=kw.get("map"))
                if kw.get("lineup"):
                    p.load(kw["lineup"])
        except Exception:  # a page bug must never take the whole app down
            log.exception("page %s failed to refresh", key)
            self.notify(f"{key} page hit an error; see the log file")
        if self.ctx.config.get("ui", "last_page") != key:
            self.ctx.config.set("ui", "last_page", key)

    def notify(self, msg: str) -> None:
        self.statusBar().showMessage(msg, 6000)

    def closeEvent(self, ev):
        for p in self.pages.values():
            if hasattr(p, "shutdown"):
                p.shutdown()  # end runs (incl. full-screen ones) while the database is still open
            p.hide()  # flush pending note saves
        self.ctx.db.close()
        super().closeEvent(ev)
