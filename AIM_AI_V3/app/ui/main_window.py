"""Main window: sidebar navigation + lazily built pages."""
from __future__ import annotations

import logging

from PySide6.QtCore import Qt, QTimer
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

# section label shown above the first item of each group (order is unchanged)
NAV_GROUPS = {"command": "OVERVIEW", "aim": "TRAINING", "maps": "KNOWLEDGE", "missions": "PROGRESS",
              "settings": "SYSTEM"}

TOAST_STYLES = {  # kind -> (text colour, background)
    "success": ("#2BD47D", "#0c2219"), "warning": ("#F5A524", "#33240a"),
    "error": ("#FF4D4D", "#2a1013"), "info": ("#F1F3F6", "#171B22"),
}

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
        side.setFixedWidth(220)
        sv = QVBoxLayout(side)
        sv.setContentsMargins(0, 0, 0, 14)
        sv.setSpacing(0)
        sv.addWidget(label("AIM.AI", "brand"))
        sv.addWidget(label("V3 · COMMAND", "brandSub"))
        self.group = QButtonGroup(self)
        self.buttons: dict[str, QPushButton] = {}
        for i, (key, text, _cls) in enumerate(NAV):
            if key in NAV_GROUPS:
                sv.addWidget(label(NAV_GROUPS[key], "navGroup"))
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
        sv.addWidget(label("STANDALONE · LOCAL FIRST", "sideFooter"))
        sv.addWidget(label(f"Knowledge patch {ctx.knowledge.patch} · app {__version__}", "sideFooterSub"))
        h.addWidget(side)

        content = QWidget()
        cv = QVBoxLayout(content)
        cv.setContentsMargins(0, 0, 0, 0)
        cv.setSpacing(0)
        header = QWidget()
        header.setObjectName("header")
        hh = QHBoxLayout(header)
        hh.setContentsMargins(24, 16, 24, 14)
        titles = QVBoxLayout()
        titles.setSpacing(2)
        self.h_title = label("", "headerTitle")
        self.h_sub = label("", "headerSub", wrap=True)
        titles.addWidget(self.h_title)
        titles.addWidget(self.h_sub)
        hh.addLayout(titles, 1)
        self.chip_ai = label("", "chip")
        self.chip_local = label("● LOCAL FIRST", "chipOk")
        self.chip_patch = label(f"PATCH {ctx.knowledge.patch}", "chip")
        for c in (self.chip_ai, self.chip_local, self.chip_patch):
            hh.addWidget(c, 0, Qt.AlignVCenter)
        cv.addWidget(header)
        h.addWidget(content, 1)

        self.toast = label("", "toast")
        self.toast.hide()
        self.statusBar().addWidget(self.toast)
        self._toast_timer = QTimer(self, singleShot=True, interval=6000)
        self._toast_timer.timeout.connect(self.toast.hide)
        self.stack = QStackedWidget()
        cv.addWidget(self.stack, 1)
        self.pages: dict[str, QWidget] = {}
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
        self.h_title.setText(getattr(p, "title", ""))
        self.h_sub.setText(getattr(p, "subtitle", ""))
        ai = self.ctx.config.get("ai", "llm_enabled")
        self.chip_ai.setText("AI · LOCAL MODEL" if ai else "AI · OFFLINE COACH")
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

    def notify(self, msg: str, kind: str | None = None) -> None:
        """Non-blocking toast in the status bar. Kind is guessed from the text if not given."""
        low = msg.lower()
        if kind is None:
            kind = ("error" if any(w in low for w in ("error", "failed", "could not")) else
                    "success" if any(w in low for w in ("saved", "complete", "personal best", "exported",
                                                        "imported", "backup")) else "info")
        fg, bg = TOAST_STYLES.get(kind, TOAST_STYLES["info"])
        self.toast.setStyleSheet(f"color: {fg}; background: {bg};")
        self.toast.setText(msg)
        self.toast.show()
        self._toast_timer.start()

    def closeEvent(self, ev):
        for p in self.pages.values():
            if hasattr(p, "shutdown"):
                p.shutdown()  # end runs (incl. full-screen ones) while the database is still open
            p.hide()  # flush pending note saves
        self.ctx.db.close()
        super().closeEvent(ev)
