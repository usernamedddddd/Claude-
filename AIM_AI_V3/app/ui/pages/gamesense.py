"""Game Sense: recon recall, smoke placement, movement prediction, utility and sound recognition."""
from __future__ import annotations

import random
import time

from PySide6.QtCore import QElapsedTimer, QPointF, QRectF, Qt, QTimer, QUrl
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (QComboBox, QFileDialog, QHeaderView, QLineEdit, QPushButton, QSlider,
                               QTableWidget, QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget)

from app.core import paths
from app.gamesense.drills import DRILL_NAMES, MoverRound, ReconRound, SmokeScene, dist, summary
from app.gamesense.sounds import AUDIO_TYPES, SoundLibrary

from ..theme import T
from ..widgets import Card, hbox, label
from .base import Page

ROUNDS = 5


class DrillCanvas(QWidget):
    """Square play area in unit coordinates. The owning tab sets `painter_fn` and `click_fn`."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(420, 420)
        self.setMouseTracking(True)
        self.painter_fn = None
        self.click_fn = None
        self.message = ""

    def area(self) -> QRectF:
        side = min(self.width(), self.height()) - 8
        return QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)

    def to_px(self, p) -> QPointF:
        r = self.area()
        return QPointF(r.left() + p[0] * r.width(), r.top() + p[1] * r.height())

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(T["panel"]))
        r = self.area()
        p.fillRect(r, QColor("#0b0c0f"))
        p.setPen(QPen(QColor(255, 255, 255, 12), 1))
        for i in range(1, 10):
            p.drawLine(QPointF(r.left() + r.width() * i / 10, r.top()), QPointF(r.left() + r.width() * i / 10, r.bottom()))
            p.drawLine(QPointF(r.left(), r.top() + r.height() * i / 10), QPointF(r.right(), r.top() + r.height() * i / 10))
        p.setPen(QPen(QColor(T["accent_dim"]), 2))
        p.drawRect(r)
        if self.painter_fn:
            self.painter_fn(p, self)
        if self.message:
            f = QFont(self.font())
            f.setPointSize(13)
            f.setBold(True)
            p.setFont(f)
            box = r.adjusted(20, 0, -20, -16)
            text_rect = p.boundingRect(box, Qt.AlignHCenter | Qt.AlignBottom | Qt.TextWordWrap, self.message)
            p.fillRect(text_rect.adjusted(-10, -6, 10, 6), QColor(0, 0, 0, 190))  # keep it readable over the scene
            p.setPen(QColor(T["text"]))
            p.drawText(box, Qt.AlignHCenter | Qt.AlignBottom | Qt.TextWordWrap, self.message)

    def mousePressEvent(self, ev):
        r = self.area()
        pos = ev.position()
        if self.click_fn and r.contains(pos):
            self.click_fn(((pos.x() - r.left()) / r.width(), (pos.y() - r.top()) / r.height()),
                          ev.button() == Qt.RightButton)


def dot(p: QPainter, c: QPointF, r: float, col: str):
    p.setPen(QPen(QColor(0, 0, 0), 1.5))
    p.setBrush(QColor(col))
    p.drawEllipse(c, r, r)


class GameSensePage(Page):
    title = "Game Sense"

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        body = QWidget()
        body.setObjectName("root")
        v = QVBoxLayout(body)
        v.setContentsMargins(20, 20, 20, 20)
        self.root.addWidget(body)
        v.addWidget(label("Game Sense", "h1"))
        v.addWidget(label("Information, utility and prediction drills on abstract scenes. "
                          "Results are saved to Analytics like aim sessions.", "muted", wrap=True))
        self.diff = QSlider(Qt.Horizontal, minimum=1, maximum=10, value=5)
        self.diff_lbl = label("Difficulty 5/10")
        self.diff.valueChanged.connect(lambda x: self.diff_lbl.setText(f"Difficulty {x}/10"))
        v.addLayout(hbox(self.diff_lbl, self.diff, None))
        self.tabs = QTabWidget()
        v.addWidget(self.tabs, 1)
        self.rng = random.Random()
        self._build_recon()
        self._build_smoke()
        self._build_predict()
        self._build_utility()
        self._build_sound()

    def _save(self, key: str, hits: int, shots: int, score: float, started: float, err=None) -> None:
        res = summary(DRILL_NAMES[key], key, hits, shots, score, time.time() - started, err)
        self.ctx.analytics.record_session(res, [], self.diff.value())
        out = self.ctx.progression.on_session(res)
        for m in out["missions_completed"]:
            self.notify(f"Mission complete: {m}")
        self.notify(f"{DRILL_NAMES[key]} saved – score {score:.0f}")

    # ------------------------------------------------------------ recon recall
    def _build_recon(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(label("Enemies flash up as if revealed by recon, then hide. Click where each one "
                            "was. Five rounds per set.", "muted", wrap=True))
        self.recon_btn = QPushButton("Start set")
        self.recon_btn.setObjectName("primary")
        self.recon_btn.clicked.connect(self._recon_start)
        self.recon_lbl = label("")
        lay.addLayout(hbox(self.recon_btn, self.recon_lbl, None))
        self.recon_cv = DrillCanvas()
        self.recon_cv.painter_fn = self._recon_paint
        self.recon_cv.click_fn = self._recon_click
        lay.addWidget(self.recon_cv, 1)
        self.tabs.addTab(w, "Recon Recall")
        self.recon = None
        self.recon_state = "idle"   # idle | reveal | guess | result
        self.recon_guess = []
        self.recon_tot = [0, 0, 0.0]
        self.recon_round = 0
        self.recon_result = None

    def _recon_start(self):
        self.recon_round = 0
        self.recon_tot = [0, 0, 0.0]
        self.recon_started = time.time()
        self._recon_next()

    def _recon_next(self):
        self.recon_round += 1
        self.recon = ReconRound.generate(self.diff.value(), self.rng)
        self.recon_guess, self.recon_result = [], None
        self.recon_state = "reveal"
        self.recon_cv.message = f"Round {self.recon_round}/{ROUNDS}: memorise!"
        self.recon_cv.update()
        QTimer.singleShot(self.recon.reveal_ms, self._recon_hide)

    def _recon_hide(self):
        if self.recon_state != "reveal":
            return
        self.recon_state = "guess"
        self.recon_cv.message = f"Click where the {len(self.recon.enemies)} enemies were"
        self.recon_cv.update()

    def _recon_click(self, pt, right):
        if self.recon_state == "guess" and not right:
            self.recon_guess.append(pt)
            if len(self.recon_guess) == len(self.recon.enemies):
                r = self.recon_result = self.recon.score(self.recon_guess)
                self.recon_tot[0] += r["found"]
                self.recon_tot[1] += r["enemies"]
                self.recon_tot[2] += r["avg_error"] or 0
                self.recon_state = "result"
                if self.recon_round >= ROUNDS:
                    acc = 100 * self.recon_tot[0] / self.recon_tot[1]
                    self._save("gs_recon", self.recon_tot[0], self.recon_tot[1], acc * 10,
                               self.recon_started, round(self.recon_tot[2] / ROUNDS, 4))
                    self.recon_cv.message = f"Set done: found {self.recon_tot[0]}/{self.recon_tot[1]} ({acc:.0f}%)"
                    self.recon_state = "idle"
                else:
                    self.recon_cv.message = f"Found {r['found']}/{r['enemies']}. Next round…"
                    QTimer.singleShot(1300, self._recon_next)
            self.recon_cv.update()
        self.recon_lbl.setText(f"Round {self.recon_round}/{ROUNDS} · found {self.recon_tot[0]}/{self.recon_tot[1]}"
                               if self.recon_round else "")

    def _recon_paint(self, p, cv):
        if not self.recon:
            return
        r = cv.area().width() * 0.022
        if self.recon_state == "reveal" or self.recon_result:
            for e in self.recon.enemies:
                dot(p, cv.to_px(e), r, T["accent"])
        for g in self.recon_guess:
            dot(p, cv.to_px(g), r * 0.7, T["info"])
        if self.recon_result:
            p.setPen(QPen(QColor(T["muted"]), 1, Qt.DashLine))
            for g, e in self.recon_result["pairs"]:
                p.drawLine(cv.to_px(g), cv.to_px(e))

    # ------------------------------------------------------------ smoke lab
    def _build_smoke(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(label("Defender angles (blue) watch the entries (red). Click to place smokes and "
                            "block as many sightlines as you can; right-click removes a smoke. Then "
                            "compare with the computed benchmark.", "muted", wrap=True))
        new = QPushButton("New scene")
        new.clicked.connect(self._smoke_new)
        check = QPushButton("Check")
        check.setObjectName("primary")
        check.clicked.connect(self._smoke_check)
        self.smoke_lbl = label("")
        lay.addLayout(hbox(new, check, self.smoke_lbl, None))
        self.smoke_cv = DrillCanvas()
        self.smoke_cv.painter_fn = self._smoke_paint
        self.smoke_cv.click_fn = self._smoke_click
        lay.addWidget(self.smoke_cv, 1)
        self.tabs.addTab(w, "Smoke Lab")
        self.smoke = None
        self.smokes = []
        self.smoke_best = None
        self._smoke_new()

    def _smoke_new(self):
        self.smoke = SmokeScene.generate(self.diff.value(), self.rng)
        self.smokes, self.smoke_best = [], None
        self.smoke_started = time.time()
        self.smoke_cv.message = f"Place {self.smoke.smokes_allowed} smokes"
        self._smoke_status()

    def _smoke_status(self):
        cov = self.smoke.coverage(self.smokes)
        self.smoke_lbl.setText(f"Smokes {len(self.smokes)}/{self.smoke.smokes_allowed} · "
                               f"sightlines blocked {cov:.0f}%")
        self.smoke_cv.update()

    def _smoke_click(self, pt, right):
        if self.smoke_best:
            return
        if right:
            if self.smokes:
                self.smokes.remove(min(self.smokes, key=lambda s: dist(s, pt)))
        elif len(self.smokes) < self.smoke.smokes_allowed:
            self.smokes.append(pt)
        self._smoke_status()

    def _smoke_check(self):
        if self.smoke_best or not self.smokes:
            return
        best, best_cov = self.smoke.greedy_best()
        self.smoke_best = best
        cov = self.smoke.coverage(self.smokes)
        rel = 100 * cov / best_cov if best_cov else 100.0
        blocked = self.smoke.blocked(self.smokes)
        self._save("gs_smoke", sum(blocked), len(blocked), min(rel, 150) * 10, self.smoke_started)
        self.smoke_cv.message = (f"You blocked {cov:.0f}% · benchmark {best_cov:.0f}% "
                                 f"({rel:.0f}% of benchmark). Dashed circles = benchmark.")
        self.smoke_cv.update()

    def _smoke_paint(self, p, cv):
        if not self.smoke:
            return
        side = cv.area().width()
        blocked = self.smoke.blocked(self.smokes)
        for (a, b), bl in zip(self.smoke.lines, blocked):
            p.setPen(QPen(QColor(255, 255, 255, 30) if bl else QColor(T["bad"]), 1.2))
            p.drawLine(cv.to_px(a), cv.to_px(b))
        for s in self.smokes:
            p.setPen(QPen(QColor("#c8cdd8"), 1))
            p.setBrush(QColor(170, 178, 192, 150))
            p.drawEllipse(cv.to_px(s), self.smoke.radius * side, self.smoke.radius * side)
        if self.smoke_best:
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(T["good"]), 1.5, Qt.DashLine))
            for s in self.smoke_best:
                p.drawEllipse(cv.to_px(s), self.smoke.radius * side, self.smoke.radius * side)
        for wpt in self.smoke.watchers:
            c = cv.to_px(wpt)
            p.setPen(QPen(QColor(0, 0, 0), 1))
            p.setBrush(QColor(T["info"]))
            p.drawPolygon(QPolygonF([c + QPointF(0, -8), c + QPointF(8, 7), c + QPointF(-8, 7)]))
        for e in self.smoke.entries:
            c = cv.to_px(e)
            p.setBrush(QColor(T["accent"]))
            p.drawRect(QRectF(c.x() - 6, c.y() - 6, 12, 12))

    # ------------------------------------------------------------ movement prediction
    def _build_predict(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(label("A player runs, then goes behind cover (the grey band). Click where they "
                            "will be when the timer runs out. Five rounds per set.", "muted", wrap=True))
        self.pred_btn = QPushButton("Start set")
        self.pred_btn.setObjectName("primary")
        self.pred_btn.clicked.connect(self._pred_start)
        self.pred_lbl = label("")
        lay.addLayout(hbox(self.pred_btn, self.pred_lbl, None))
        self.pred_cv = DrillCanvas()
        self.pred_cv.painter_fn = self._pred_paint
        self.pred_cv.click_fn = self._pred_click
        lay.addWidget(self.pred_cv, 1)
        self.tabs.addTab(w, "Movement Prediction")
        self.mover = None
        self.pred_guess = None
        self.pred_state = "idle"
        self.pred_clock = QElapsedTimer()
        self.pred_timer = QTimer(self)
        self.pred_timer.timeout.connect(self._pred_tick)
        self.pred_tot = [0, 0.0, 0.0]

    def _pred_start(self):
        self.pred_round = 0
        self.pred_tot = [0, 0.0, 0.0]
        self.pred_started = time.time()
        self._pred_next()

    def _pred_next(self):
        self.pred_round += 1
        self.mover = MoverRound.generate(self.diff.value(), self.rng)
        self.pred_guess = None
        self.pred_state = "moving"
        self.pred_cv.message = f"Round {self.pred_round}/{ROUNDS}"
        self.pred_clock.start()
        self.pred_timer.start(16)

    def _pred_tick(self):
        t = self.pred_clock.elapsed()
        m = self.mover
        if self.pred_state == "moving" and t >= m.visible_ms:
            self.pred_state = "hidden"
            self.pred_cv.message = f"Where will they be in {self.mover.hidden_ms / 1000:.1f} s? Click it"
        if self.pred_state == "hidden" and t >= m.visible_ms + m.hidden_ms and self.pred_guess:
            self._pred_reveal()
        self.pred_cv.update()

    def _pred_click(self, pt, right):
        if self.pred_state in ("moving", "hidden") and not right and self.pred_guess is None:
            self.pred_guess = pt
            if self.pred_clock.elapsed() >= self.mover.visible_ms + self.mover.hidden_ms:
                self._pred_reveal()

    def _pred_reveal(self):
        self.pred_timer.stop()
        r = self.mover.score(self.pred_guess)
        self.pred_tot[0] += r["hit"]
        self.pred_tot[1] += r["points"]
        self.pred_tot[2] += r["error"]
        self.pred_state = "result"
        if self.pred_round >= ROUNDS:
            self._save("gs_predict", self.pred_tot[0], ROUNDS, self.pred_tot[1] * 2, self.pred_started,
                       round(self.pred_tot[2] / ROUNDS, 4))
            self.pred_cv.message = f"Set done: {self.pred_tot[0]}/{ROUNDS} spot on · {self.pred_tot[1]:.0f} points"
            self.pred_state = "done"
        else:
            self.pred_cv.message = ("Spot on!" if r["hit"] else f"Off by {r['error'] * 100:.0f}% of the area") + " Next…"
            QTimer.singleShot(1200, self._pred_next)
        self.pred_lbl.setText(f"Round {self.pred_round}/{ROUNDS} · points {self.pred_tot[1]:.0f}")
        self.pred_cv.update()

    def _pred_paint(self, p, cv):
        m = self.mover
        if not m:
            return
        r = cv.area()
        x0, x1 = m.cover
        band = QRectF(r.left() + x0 * r.width() - 6, r.top(), (x1 - x0) * r.width() + 12, r.height())
        p.fillRect(band, QColor(90, 96, 110, 170))
        t = self.pred_clock.elapsed() if self.pred_state in ("moving", "hidden") else m.visible_ms + m.hidden_ms
        if self.pred_state == "moving":
            dot(p, cv.to_px(m.position(min(t, m.visible_ms))), r.width() * 0.02, T["accent"])
        if self.pred_guess:
            dot(p, cv.to_px(self.pred_guess), r.width() * 0.014, T["info"])
        if self.pred_state in ("result", "done"):
            dot(p, cv.to_px(m.answer), r.width() * 0.02, T["accent"])
            p.setPen(QPen(QColor(T["muted"]), 1, Qt.DashLine))
            p.drawLine(cv.to_px(m.start), cv.to_px(m.answer))
            if self.pred_guess:
                p.drawLine(cv.to_px(self.pred_guess), cv.to_px(m.answer))

    # ------------------------------------------------------------ utility recognition
    def _build_utility(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(label("Recognise the ability from its description (defensive utility comes up most). "
                            "Ten questions per set.", "muted", wrap=True))
        start = QPushButton("Start set")
        start.setObjectName("primary")
        start.clicked.connect(self._util_start)
        self.util_lbl = label("")
        lay.addLayout(hbox(start, self.util_lbl, None))
        card = Card()
        self.util_q = label("", "h2", wrap=True)
        card.add(self.util_q)
        self.util_box = QVBoxLayout()
        card.add(self.util_box)
        self.util_res = label("", wrap=True)
        card.add(self.util_res)
        lay.addWidget(card)
        lay.addStretch(1)
        self.tabs.addTab(w, "Utility Recognition")
        self.util_n = 0

    def _util_start(self):
        self.util_n, self.util_ok = 0, 0
        self.util_started = time.time()
        self._util_next()

    def _clear(self, box):
        while box.count():
            wdg = box.takeAt(0).widget()
            if wdg:
                wdg.hide()
                wdg.deleteLater()

    def _util_next(self):
        self.util_n += 1
        self.util_qd = self.ctx.progression.quiz_question("utility", self.rng)
        self.util_q.setText(f"{self.util_n}/10 · {self.util_qd['question']}")
        self.util_res.setText("")
        self._clear(self.util_box)
        for c in self.util_qd["choices"]:
            b = QPushButton(c)
            b.clicked.connect(lambda _=False, x=c: self._util_answer(x))
            self.util_box.addWidget(b)

    def _util_answer(self, choice):
        if not getattr(self, "util_qd", None):
            return
        ok = choice == self.util_qd["answer"]
        self.util_ok += ok
        self.ctx.progression.on_quiz("utility", ok)
        self.util_res.setText(f"<span style='color:{T['good']}'>Correct</span>" if ok else
                              f"<span style='color:{T['bad']}'>It was {self.util_qd['answer']}</span>")
        self.util_qd = None
        self.util_lbl.setText(f"{self.util_ok}/{self.util_n} correct")
        if self.util_n >= 10:
            self._save("gs_utility", self.util_ok, 10, self.util_ok * 100, self.util_started)
            self.util_q.setText(f"Set done: {self.util_ok}/10")
            self._clear(self.util_box)
        else:
            QTimer.singleShot(900, self._util_next)

    # ------------------------------------------------------------ sound recognition
    def _build_sound(self):
        self.lib = SoundLibrary(self.ctx.db, paths.user_dir() / "sound_clips")
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(label("AIM.AI ships no game audio. Import short clips you recorded yourself, tag "
                            "each with its agent and ability, then quiz yourself.", "muted", wrap=True))
        k = self.ctx.knowledge
        self.snd_agent = QComboBox()
        self.snd_agent.addItems(sorted(a["name"] for a in k.agents.values()))
        self.snd_ability = QComboBox()
        self.snd_agent.currentTextChanged.connect(self._snd_abilities)
        self._snd_abilities(self.snd_agent.currentText())
        self.snd_note = QLineEdit(placeholderText="Note (optional)")
        add = QPushButton("Add clip…")
        add.clicked.connect(self._snd_add)
        lay.addLayout(hbox(self.snd_agent, self.snd_ability, self.snd_note, add))
        self.snd_table = QTableWidget(0, 4)
        self.snd_table.setHorizontalHeaderLabels(["Agent", "Ability", "Note", "File"])
        self.snd_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.snd_table.verticalHeader().setVisible(False)
        self.snd_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.snd_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.snd_table.setMaximumHeight(180)
        lay.addWidget(self.snd_table)
        play_sel = QPushButton("Play selected")
        play_sel.clicked.connect(self._snd_play_selected)
        dele = QPushButton("Delete selected")
        dele.setObjectName("danger")
        dele.clicked.connect(self._snd_delete)
        quiz = QPushButton("Quiz me")
        quiz.setObjectName("primary")
        quiz.clicked.connect(self._snd_quiz)
        replay = QPushButton("Replay clip")
        replay.clicked.connect(lambda: self._snd_play(self.snd_qd["clip"]["path"]) if getattr(self, "snd_qd", None) else None)
        lay.addLayout(hbox(play_sel, dele, None, quiz, replay))
        self.snd_q = label("", "h2", wrap=True)
        lay.addWidget(self.snd_q)
        self.snd_box = QVBoxLayout()
        lay.addLayout(self.snd_box)
        lay.addStretch(1)
        self.tabs.addTab(w, "Sound Recognition")
        self.player = None
        self.snd_qd = None
        self.snd_stats = [0, 0]
        self._snd_fill()

    def _snd_abilities(self, agent):
        self.snd_ability.clear()
        self.snd_ability.addItems([ab["name"] for ab in self.ctx.knowledge.abilities(agent) if ab["slot"] != "passive"])

    def _snd_fill(self):
        clips = self.lib.clips()
        self.snd_table.setRowCount(len(clips))
        for i, c in enumerate(clips):
            for j, v in enumerate([c["agent"], c["ability"], c["note"], c["path"].rsplit("/", 1)[-1].rsplit("\\", 1)[-1]]):
                it = QTableWidgetItem(v)
                it.setData(Qt.UserRole, c["id"])
                self.snd_table.setItem(i, j, it)

    def _snd_add(self):
        path, _ = QFileDialog.getOpenFileName(self, "Ability clip", "",
                                              "Audio (" + " ".join("*" + t for t in AUDIO_TYPES) + ")")
        if not path:
            return
        try:
            self.lib.add(path, self.snd_agent.currentText(), self.snd_ability.currentText(), self.snd_note.text())
        except ValueError as exc:
            return self.error(str(exc))
        self.snd_note.clear()
        self._snd_fill()

    def _selected_clip(self):
        rows = {i.row() for i in self.snd_table.selectedIndexes()}
        if not rows:
            return None
        cid = self.snd_table.item(rows.pop(), 0).data(Qt.UserRole)
        return next((c for c in self.lib.clips() if c["id"] == cid), None)

    def _snd_play_selected(self):
        c = self._selected_clip()
        if c:
            self._snd_play(c["path"])

    def _snd_delete(self):
        c = self._selected_clip()
        if c and self.confirm(f"Delete the clip for {c['agent']} – {c['ability']}?"):
            self.lib.delete(c["id"])
            self._snd_fill()

    def _snd_play(self, path):
        try:
            from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
        except ImportError:
            return self.error("Audio playback is not available on this system.")
        if self.player is None:
            self.player = QMediaPlayer(self)
            self.audio = QAudioOutput(self)
            self.player.setAudioOutput(self.audio)
        self.player.setSource(QUrl.fromLocalFile(path))
        self.player.play()

    def _snd_quiz(self):
        self.snd_qd = self.lib.question(self.ctx.knowledge, self.rng)
        self._clear(self.snd_box)
        if not self.snd_qd:
            self.snd_q.setText("Add at least one clip first.")
            return
        self.snd_q.setText("Which ability is this? (listen, then pick)")
        self._snd_play(self.snd_qd["clip"]["path"])
        for c in self.snd_qd["choices"]:
            b = QPushButton(c)
            b.clicked.connect(lambda _=False, x=c: self._snd_answer(x))
            self.snd_box.addWidget(b)

    def _snd_answer(self, choice):
        if not self.snd_qd:
            return
        ok = choice == self.snd_qd["answer"]
        self.snd_stats[0] += ok
        self.snd_stats[1] += 1
        self.snd_q.setText(("Correct! " if ok else f"It was {self.snd_qd['answer']}. ")
                           + f"Session: {self.snd_stats[0]}/{self.snd_stats[1]}")
        self._clear(self.snd_box)
        self.snd_qd = None
        if self.snd_stats[1] % 10 == 0:
            self._save("gs_sound", self.snd_stats[0], self.snd_stats[1], self.snd_stats[0] * 100,
                       time.time() - 60)
            self.snd_stats = [0, 0]

    def shutdown(self):
        self.pred_timer.stop()
        if self.player is not None:
            self.player.stop()
