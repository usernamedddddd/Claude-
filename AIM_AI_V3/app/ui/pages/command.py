"""Command Center: overview of performance, goals, recommendations and shortcuts."""
from __future__ import annotations

from PySide6.QtWidgets import (QGridLayout, QHeaderView, QProgressBar, QPushButton,
                               QTableWidget, QTableWidgetItem)

from app.aim_engine.world import exercise_name
from app.core import hardware
from app.core.tasks import run_async
from app.missions.service import level_for_xp

from ..theme import T
from ..widgets import EmptyHint, Card, Kpi, hbox, label, line_chart, page, plot_series
from .base import Page


class CommandPage(Page):
    title = "Command Center"
    subtitle = "Your training at a glance. Everything shown comes from sessions stored on this computer."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        scroll, lay = page("Command Center", "Your training at a glance. Everything shown "
                           "comes from sessions stored on this computer.")
        self.root.addWidget(scroll)

        self.k_sessions = Kpi("Sessions (7d)")
        self.k_acc = Kpi("Avg accuracy (7d)")
        self.k_rt = Kpi("Avg reaction (7d)")
        self.k_streak = Kpi("Training streak")
        self.k_level = Kpi("Level")
        lay.addLayout(hbox(self.k_sessions, self.k_acc, self.k_rt, self.k_streak, self.k_level))

        grid = QGridLayout()
        grid.setSpacing(16)
        lay.addLayout(grid)

        perf = Card("Accuracy trend (30 days)")
        self.chart = line_chart(y_label="%")
        perf.add(self.chart)
        grid.addWidget(perf, 0, 0, 1, 2)

        goals = Card("Daily goals")
        self.goals_box = goals.lay
        grid.addWidget(goals, 0, 2)

        recent = Card("Recent sessions")
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["When", "Exercise", "Accuracy", "Reaction", "Score"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setMinimumHeight(220)
        self.table_empty = EmptyHint(self.table, "No sessions yet. Open the Aim Lab and play any scenario — "
                                                 "your results show up here.")
        recent.add(self.table)
        recent.add(hbox(None, self._btn("Open Aim Lab", lambda: self.go("aim"), primary=True)))
        grid.addWidget(recent, 1, 0, 1, 2)

        coach = Card("AI recommendations")
        self.recs = label("", wrap=True)
        coach.add(self.recs)
        coach.add(hbox(None, self._btn("Ask the coach", lambda: self.go("coach"))))
        grid.addWidget(coach, 1, 2)

        shortcuts = Card("Map & agent shortcuts")
        self.map_row = hbox()
        self.agent_row = hbox()
        shortcuts.add(label("Competitive pool", "muted"))
        shortcuts.add(self.map_row)
        shortcuts.add(label("Agents by role", "muted"))
        shortcuts.add(self.agent_row)
        grid.addWidget(shortcuts, 2, 0, 1, 2)
        for m in ctx.knowledge.competitive_pool():
            self.map_row.addWidget(self._btn(m["name"], lambda _=False, i=m["id"]: self.go("maps", select=i)))
        self.map_row.addStretch(1)
        for role in ("Duelist", "Controller", "Initiator", "Sentinel"):
            self.agent_row.addWidget(self._btn(role + "s", lambda _=False, r=role: self.go("agents", role=r)))
        self.agent_row.addStretch(1)

        hw = Card("Hardware status")
        self.hw_label = label("Probing hardware…", "muted", wrap=True)
        hw.add(self.hw_label)
        grid.addWidget(hw, 2, 2)
        grid.setColumnStretch(0, 2)
        grid.setColumnStretch(1, 2)
        grid.setColumnStretch(2, 2)
        lay.addStretch(1)
        self._hw_done = False

    def _btn(self, text, slot, primary=False):
        b = QPushButton(text)
        if primary:
            b.setObjectName("primary")
        b.clicked.connect(slot)
        return b

    def refresh(self):
        a = self.ctx.analytics
        s7 = a.summary(days=7)
        self.k_sessions.set(str(s7["sessions"]), f"{s7['minutes']} min trained")
        self.k_acc.set(f"{s7['avg_accuracy']:.1f}%" if s7["avg_accuracy"] is not None else "—")
        self.k_rt.set(f"{s7['avg_reaction_ms']:.0f} ms" if s7["avg_reaction_ms"] else "—")
        st = a.streak()
        self.k_streak.set(f"{st} day{'s' if st != 1 else ''}", "keep it going" if st else "train today",
                          T["good"] if st else None)
        lvl, into, need = level_for_xp(self.ctx.progression.total_xp())
        self.k_level.set(str(lvl), f"{into}/{need} XP to next")

        series = a.daily_series("accuracy", days=30)
        plot_series(self.chart, [d for d, _ in series], [v for _, v in series])

        rows = a.sessions(limit=8)
        self.table.setRowCount(len(rows))
        self.table_empty.sync(len(rows))
        for i, r in enumerate(rows):
            vals = [r["started_at"].replace("T", " ")[:16],
                    exercise_name(r["exercise"]),
                    f"{r['accuracy']:.1f}%", f"{r['avg_reaction_ms']:.0f} ms" if r["avg_reaction_ms"] else "—",
                    f"{r['score']:.0f}"]
            for j, v in enumerate(vals):
                self.table.setItem(i, j, QTableWidgetItem(v))

        while self.goals_box.count() > 1:
            item = self.goals_box.takeAt(1)
            if item.widget():
                item.widget().hide()
                item.widget().hide()
                item.widget().deleteLater()
        for m in self.ctx.progression.missions():
            self.goals_box.addWidget(label(("✔ " if m["completed_at"] else "") + m["title"], wrap=True))
            bar = QProgressBar()
            bar.setMaximum(int(m["target"]))
            bar.setValue(int(m["progress"]))
            bar.setFormat(f"{int(m['progress'])}/{int(m['target'])}  ·  +{m['xp']} XP")
            self.goals_box.addWidget(bar)
        self.goals_box.addStretch(1)

        self.recs.setText("\n\n".join("• " + r for r in self.ctx.coach.recommendations()))
        if not self._hw_done:
            self._hw_done = True
            run_async(hardware.probe, self._show_hw, lambda e: self.hw_label.setText(f"Probe failed: {e}"))

    def _show_hw(self, info: dict):
        vram = f"{info['vram_gb']} GB VRAM" if info["vram_gb"] else "VRAM unknown"
        llm = "enabled" if self.ctx.config.get("ai", "llm_enabled") else "off (offline coach active)"
        self.hw_label.setText(
            f"GPU: {info['gpu']} ({vram})\nCUDA via PyTorch: {'yes' if info['cuda'] else 'no'}\n"
            f"CPU threads: {info['cpu_count']}\nOS: {info['os']}\nLocal LLM: {llm}\n\n"
            f"{hardware.recommend_num_gpu(info['vram_gb'])}")
