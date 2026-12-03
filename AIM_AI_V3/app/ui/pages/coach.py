"""AI Coach page: chat (local LLM optional) plus always-available rule-based analysis."""
from __future__ import annotations

import html

from PySide6.QtWidgets import QGridLayout, QLineEdit, QPushButton, QTextBrowser

from app.aim_engine.exercises import EXERCISES
from app.core.tasks import run_async

from ..theme import T
from ..widgets import Card, hbox, label, page
from .base import Page


class CoachPage(Page):
    title = "AI Coach"
    subtitle = "Runs on this computer. Works without a language model; a local Ollama-compatible model is optional."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        scroll, lay = page("AI Coach", "Runs on this computer. Works without a language model; "
                           "enable a local Ollama-compatible model in Settings for free-form chat.")
        self.root.addWidget(scroll)
        self.status = label("", "badge")
        lay.addLayout(hbox(self.status, None))

        g = QGridLayout()
        g.setSpacing(16)
        lay.addLayout(g)
        chat = Card("Ask the coach")
        self.log = QTextBrowser()
        self.log.setPlaceholderText("Ask about your weaknesses, today's plan, your progress, or any agent, "
                                    "ability or map in the local database.")
        self.log.setOpenExternalLinks(False)
        self.log.setMinimumHeight(380)
        chat.add(self.log)
        self.input = QLineEdit()
        self.input.setPlaceholderText("e.g. What are my weaknesses?  ·  Explain Viper's Toxic Screen  ·  Plan for today")
        self.input.returnPressed.connect(self.send)
        self.send_btn = QPushButton("Send")
        self.send_btn.setObjectName("primary")
        self.send_btn.clicked.connect(self.send)
        chat.add(hbox(self.input, self.send_btn))
        quick = hbox()
        for short, q in (("My weaknesses", "What are my weaknesses?"), ("Today's plan", "What should I train today?"),
                         ("My progress", "How am I progressing?")):
            b = QPushButton(short)
            b.setToolTip(q)
            b.clicked.connect(lambda _=False, t=q: (self.input.setText(t), self.send()))
            quick.addWidget(b)
        quick.addStretch(1)
        chat.add(quick)
        g.addWidget(chat, 0, 0, 2, 2)

        self.weak = Card("Identified weaknesses")
        self.weak_lbl = label("", wrap=True)
        self.weak.add(self.weak_lbl)
        g.addWidget(self.weak, 0, 2)
        self.plan = Card("Today's training plan")
        self.plan_box = self.plan.lay
        g.addWidget(self.plan, 1, 2)
        lt = Card("Long-term")
        self.lt_lbl = label("", wrap=True)
        lt.add(self.lt_lbl)
        g.addWidget(lt, 2, 0, 1, 3)
        g.setColumnStretch(0, 2)
        g.setColumnStretch(2, 1)
        self._loaded = False

    def refresh(self):
        c = self.ctx.coach
        c.ai_config = self.ctx.config.data["ai"]
        if c.ai_config.get("llm_enabled"):
            self.status.setText(f"Local model: {c.ai_config['model']} (falls back to offline coach on error)")
        else:
            self.status.setText("Offline coach · no language model needed")
        ws = c.weaknesses()
        self.weak_lbl.setText("\n\n".join(f"• {w['text']}\n  {c.EXPLAIN[w['issue']]}" for w in ws[:5])
                              or "Nothing flagged. Train a few sessions of each exercise.")
        while self.plan_box.count() > 1:
            it = self.plan_box.takeAt(1)
            if it.widget():
                it.widget().hide()
                it.widget().deleteLater()
            elif it.layout():
                while it.layout().count():
                    w = it.layout().takeAt(0).widget()
                    if w:
                        w.hide()
                        w.deleteLater()
        for i, p in enumerate(c.daily_plan(), 1):
            b = QPushButton("Train")
            b.clicked.connect(lambda _=False, ex=p["exercise"]: self.go("aim", select=ex))
            self.plan_box.addLayout(hbox(label(f"{i}. {EXERCISES[p['exercise']].name} · {p['minutes']} min", "h2"), None, b))
            self.plan_box.addWidget(label(p["why"], "muted", wrap=True))
        self.lt_lbl.setText(c.long_term())
        if not self._loaded:
            self._loaded = True
            for m in c.history(30):
                self._append(m["role"], m["content"])

    def _append(self, role: str, text: str, source: str | None = None):
        who, col = ("You", T["muted"]) if role == "user" else ("Coach", T["accent_hi"])
        if role != "user" and source:
            who += " · local model" if source == "llm" else " · offline coach"
        body = html.escape(text).replace("\n", "<br>")
        self.log.append(f"<p><b style='color:{col}'>{who}</b><br>{body}</p>")

    def send(self):
        q = self.input.text().strip()
        if not q:
            return
        self.input.clear()
        self._append("user", q)
        self.send_btn.setEnabled(False)
        self.log.append(f"<p style='color:{T['muted']}'>…thinking</p>")

        def done(result):
            answer, source = result
            self._drop_thinking()
            self._append("assistant", answer, source)
            self.send_btn.setEnabled(True)

        def fail(err):
            self._drop_thinking()
            self._append("assistant", f"Something went wrong: {err}")
            self.send_btn.setEnabled(True)

        run_async(lambda: self.ctx.coach.ask(q), done, fail)

    def _drop_thinking(self):
        cur = self.log.textCursor()
        cur.movePosition(cur.MoveOperation.End)
        cur.select(cur.SelectionType.BlockUnderCursor)
        if "thinking" in cur.selectedText():
            cur.removeSelectedText()
            cur.deletePreviousChar()
