"""Daily Missions: missions, quizzes, XP/levels, achievements and records."""
from __future__ import annotations

import random

from PySide6.QtWidgets import QGridLayout, QProgressBar, QPushButton

from app.aim_engine.world import exercise_name
from app.missions.service import ACHIEVEMENTS

from ..theme import T
from ..widgets import Card, Kpi, hbox, label, page
from .base import Page


class MissionsPage(Page):
    title = "Daily Missions"
    subtitle = "New missions every day. Quizzes are generated from the local agent and map database."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        scroll, lay = page("Daily Missions", "New missions every day. Quizzes are generated from "
                           "the local agent and map database.")
        self.root.addWidget(scroll)
        self.k_level, self.k_xp, self.k_streak = Kpi("Level"), Kpi("Total XP"), Kpi("Streak")
        self.k_ach = Kpi("Achievements")
        lay.addLayout(hbox(self.k_level, self.k_xp, self.k_streak, self.k_ach))
        self.level_bar = QProgressBar()
        lay.addWidget(self.level_bar)

        g = QGridLayout()
        g.setSpacing(16)
        lay.addLayout(g)
        self.mcard = Card("Today's missions")
        g.addWidget(self.mcard, 0, 0)

        quiz = Card("Knowledge quiz")
        self.q_kind = "agent"
        kinds = hbox()
        for kd in ("agent", "map", "utility"):
            b = QPushButton(f"{kd.capitalize()} question")
            b.clicked.connect(lambda _=False, x=kd: self.next_question(x))
            kinds.addWidget(b)
        kinds.addStretch(1)
        quiz.add(kinds)
        self.q_text = label("Pick a quiz type to start.", "h2", wrap=True)
        quiz.add(self.q_text)
        self.q_box = hbox()
        quiz.add(self.q_box)
        self.q_result = label("", wrap=True)
        quiz.add(self.q_result)
        quiz.lay.addStretch(1)
        g.addWidget(quiz, 0, 1)

        self.ach = Card("Achievements")
        self.ach_lbl = label("", wrap=True)
        self.ach.add(self.ach_lbl)
        self.ach.lay.addStretch(1)
        g.addWidget(self.ach, 1, 0)
        rec = Card("Personal records")
        self.rec_lbl = label("", wrap=True)
        rec.add(self.rec_lbl)
        rec.lay.addStretch(1)
        g.addWidget(rec, 1, 1)
        lay.addStretch(1)
        self.rng = random.Random()
        self.question: dict | None = None

    def refresh(self):
        pr = self.ctx.progression
        lvl, into, need = pr.level()
        self.k_level.set(str(lvl))
        self.k_xp.set(str(pr.total_xp()))
        st = self.ctx.analytics.streak()
        self.k_streak.set(f"{st} day{'s' if st != 1 else ''}")
        un = pr.unlocked()
        self.k_ach.set(f"{len(un)}/{len(ACHIEVEMENTS)}")
        self.level_bar.setMaximum(need)
        self.level_bar.setValue(into)
        self.level_bar.setFormat(f"Level {lvl} · {into}/{need} XP to level {lvl + 1}")

        lay = self.mcard.lay
        while lay.count() > 1:
            it = lay.takeAt(1)
            if it.widget():
                it.widget().hide()
                it.widget().deleteLater()
        for m in pr.missions():
            done = bool(m["completed_at"])
            lay.addWidget(label(("✔ " if done else "○ ") + m["title"] + f"  (+{m['xp']} XP)", wrap=True))
            bar = QProgressBar()
            bar.setMaximum(int(m["target"]))
            bar.setValue(int(m["progress"]))
            bar.setFormat(f"{int(m['progress'])}/{int(m['target'])}")
            lay.addWidget(bar)

        self.ach_lbl.setText("<br>".join(
            (f"<span style='color:{T['good']}'>🏆 <b>{n}</b></span> — {d}" if k in un
             else f"<span style='color:{T['muted']}'>🔒 {n} — {d}</span>")
            for k, (n, d) in ACHIEVEMENTS.items()))
        prs = self.ctx.analytics.personal_records()
        self.rec_lbl.setText("\n".join(
            f"{exercise_name(k)}: {v['best_score']:.0f} pts · "
            f"{v['best_accuracy']:.1f}%" for k, v in prs.items()) or "Train to set records.")

    def next_question(self, kind: str):
        self.q_kind = kind
        self.question = self.ctx.progression.quiz_question(kind, self.rng)
        self.q_text.setText(self.question["question"])
        self.q_result.setText("")
        while self.q_box.count():
            w = self.q_box.takeAt(0).widget()
            if w:
                w.hide()
                w.deleteLater()
        for c in self.question["choices"]:
            b = QPushButton(c)
            b.clicked.connect(lambda _=False, x=c: self.answer(x))
            self.q_box.addWidget(b)

    def answer(self, choice: str):
        if not self.question:
            return
        ok = choice == self.question["answer"]
        done = self.ctx.progression.on_quiz(self.q_kind, ok)
        self.q_result.setText(
            f"<span style='color:{T['good']}'>Correct! +10 XP</span>" if ok else
            f"<span style='color:{T['bad']}'>Not quite — the answer is <b>{self.question['answer']}</b>.</span>")
        for m in done:
            self.notify(f"Mission complete: {m}")
        self.question = None
        for i in range(self.q_box.count()):
            w = self.q_box.itemAt(i).widget()
            if w:
                w.setEnabled(False)
        self.refresh()
