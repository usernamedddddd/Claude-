"""Sens Finder: blind A/B sensitivity search in a first-person test arena."""
from __future__ import annotations

import random
from datetime import datetime

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFormLayout, QHBoxLayout,
                               QHeaderView, QPushButton, QSpinBox, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from app.aim_engine import sensitivity as sens
from app.aim_engine import world
from app.aim_engine.sensfinder import SensFinder

from ..camera_arena import CameraArena
from ..theme import T
from ..widgets import Card, Fullscreen, hbox, label, vscroll
from .base import Page

# horizontal FOV each game renders at 16:9 with default settings
DEFAULT_HFOV = {"valorant": 103.0, "cs2": 106.26, "overwatch2": 103.0, "apex": 106.26, "fortnite": 80.0}


# Rotation used by default: one flick, one tracking and one micro scenario, a round each.
ROTATION = ("w_wide", "w_smooth", "w_micro")
TEST_SCENARIOS = [k for k, s in world.SCENARIOS.items() if s.kind in ("click", "tracking")
                  and k not in ("w_headline",)]


class SensFinderPage(Page):
    """Embedded in the Aim Lab as the "Find my sensitivity" tab."""
    title = "Find my sensitivity"
    subtitle = "Blind A/B sensitivity test on the Aim Lab's 3D scenarios."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        body = QWidget()
        body.setObjectName("root")
        h = QHBoxLayout(body)
        h.setContentsMargins(12, 12, 12, 12)
        h.setSpacing(14)
        self.root.addWidget(body)

        # ---- setup ----
        setup = Card("Find my sensitivity")
        setup.setFixedWidth(236)
        setup.add(label("Blind A/B test using the Aim Lab's 3D scenarios: each round you play the "
                        "low and high end of a sensitivity range (A-B-B-A) in the same scenario, "
                        "the better-scoring half is kept, and the range halves again. You are never "
                        "told which sensitivity you are using.", "muted", wrap=True))
        f = QFormLayout()
        f.setRowWrapPolicy(QFormLayout.WrapAllRows)  # labels above fields: fits the narrow column
        mouse = ctx.config.get("mouse")
        self.game = QComboBox()
        self.game.addItems(list(sens.GAME_YAW))
        self.game.setCurrentText(mouse.get("game_yaw", "valorant"))
        self.dpi = QSpinBox(minimum=50, maximum=32000, singleStep=50, value=int(mouse.get("dpi", 800)))
        self.base = QDoubleSpinBox(decimals=3, minimum=0.01, maximum=100, singleStep=0.01,
                                   value=float(mouse.get("sensitivity", 0.35)))
        self.fov = QDoubleSpinBox(decimals=2, minimum=50, maximum=130, value=DEFAULT_HFOV.get(self.game.currentText(), 103))
        self.game.currentTextChanged.connect(lambda g: self.fov.setValue(DEFAULT_HFOV.get(g, 103)))
        self.rounds = QSpinBox(minimum=4, maximum=14, value=10)
        self.trials = QSpinBox(minimum=1, maximum=3, value=2)
        self.seconds = QSpinBox(minimum=6, maximum=30, value=12, suffix=" s")
        self.test_sc = QComboBox()
        self.test_sc.addItem("Rotate: Wide Flicks · Smooth Track · Micro Adjust", "rotate")
        for k in TEST_SCENARIOS:
            self.test_sc.addItem(world.SCENARIOS[k].name, k)
        self.fullscreen = QCheckBox("Run full screen")
        self.fullscreen.setChecked(True)
        for t, w in (("Game scale", self.game), ("Mouse DPI", self.dpi), ("Starting sensitivity", self.base),
                     ("Horizontal FOV", self.fov), ("Rounds", self.rounds), ("Trials per side", self.trials),
                     ("Trial length", self.seconds), ("Test with", self.test_sc)):
            f.addRow(t, w)
        setup.add(f)
        setup.add(self.fullscreen)
        self.eta = label("", "muted", wrap=True)
        setup.add(self.eta)
        self.resume_lbl = label("", "badgeWarn", wrap=True)
        self.resume_btn = QPushButton("Resume")
        self.resume_btn.setToolTip("Continue the saved test where you stopped")
        self.resume_btn.setObjectName("primary")
        self.resume_btn.clicked.connect(self.resume)
        self.discard_btn = QPushButton("Discard")
        self.discard_btn.setObjectName("danger")
        self.discard_btn.clicked.connect(self.discard_saved)

        for w in (self.rounds, self.trials, self.seconds, self.base):
            w.valueChanged.connect(self._update_eta)
        self.start_btn = QPushButton("Start finder  ▶")
        self.start_btn.setObjectName("primary")
        self.start_btn.clicked.connect(self.start)
        self.abort_btn = QPushButton("Abort")
        self.abort_btn.clicked.connect(self.abort)
        finder_actions = Card()
        finder_actions.setFixedWidth(248)
        finder_actions.add(self.resume_lbl)   # pinned, so a saved test is always visible
        finder_actions.add(hbox(self.resume_btn, self.discard_btn))
        finder_actions.add(hbox(self.start_btn, self.abort_btn))
        setup.add(label("Use the same DPI as in game. On Windows, raw mouse input (Settings) makes "
                        "pointer speed and acceleration irrelevant; without it set pointer speed 6/11 "
                        "and turn OFF \"Enhance pointer precision\".", "muted", wrap=True))
        setup.lay.addStretch(1)
        left_col = QVBoxLayout()  # setup scrolls; Start/Abort stay visible
        left_col.setSpacing(10)
        left_col.addWidget(vscroll(setup, 236), 1)
        left_col.addWidget(finder_actions, 0)
        h.addLayout(left_col, 0)

        # ---- arena ----
        mid = QVBoxLayout()
        h.addLayout(mid, 1)
        self.arena = CameraArena()
        mid.addWidget(self.arena, 1)
        self.fs = Fullscreen(self.arena)
        self.arena.finished.connect(self._trial_done)
        self.arena.key_action.connect(self._key)

        # ---- progress ----
        prog = Card("Progress")
        prog.setFixedWidth(228)
        self.status = label("Not started.", wrap=True)
        self.status.setTextFormat(Qt.RichText)
        prog.add(self.status)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["#", "Low", "High", "Kept"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setMinimumSectionSize(24)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        prog.add(self.table)
        self.result = label("", wrap=True)
        self.result.setTextFormat(Qt.RichText)
        prog.add(self.result)
        self.apply_btn = QPushButton("Use this sensitivity")
        self.apply_btn.setObjectName("primary")
        self.apply_btn.clicked.connect(self.apply)
        self.apply_btn.setEnabled(False)
        prog.add(self.apply_btn)
        self.last = label("", "muted", wrap=True)
        prog.add(self.last)
        h.addWidget(vscroll(prog, 228), 0)

        self.finder: SensFinder | None = None
        self.on_applied = None  # set by the Aim Lab to switch back to training
        self.trial_no = 0
        self.awaiting_decision = False
        self._update_eta()
        self._show_last()
        self._show_resume()

    # ---- helpers ----------------------------------------------------------
    def _update_eta(self, *_):
        n = self.rounds.value() * self.trials.value() * 2
        secs = n * (self.seconds.value() + 1.5)
        spread = 0.5
        ratio = (1 + spread) / (1 - spread)
        precision = (ratio ** (0.5 ** self.rounds.value()) - 1) / 2 * 100
        self.eta.setText(f"{n} trials, about {secs / 60:.1f} min. Search range "
                         f"{self.base.value() * (1 - spread):.3f}–{self.base.value() * (1 + spread):.3f}, "
                         f"final precision ±{precision:.2f}%.")

    def _show_last(self):
        hist = self.ctx.config.get("sens_finder", "history", []) or []
        if hist:
            h = hist[-1]
            self.last.setText(f"Last result ({h['at'][:10]}): {h['sensitivity']} on {h['game']} at "
                              f"{h['dpi']} DPI = {h['cm360']:.2f} cm/360.")

    def _set_running(self, running: bool):
        for w in (self.start_btn, self.game, self.dpi, self.base, self.fov, self.rounds,
                  self.trials, self.seconds, self.test_sc, self.fullscreen):
            w.setEnabled(not running)
        self._show_resume()

    def _status(self):
        f = self.finder
        if not f:
            return
        rnd = min(len(f.history) + 1, f.rounds)
        self.status.setText(
            f"Round <b>{rnd}/{f.rounds}</b> · trial {self.trial_no}/{f.total_trials}<br>"
            f"Range {f.lo:.4f} – {f.hi:.4f} (±{f.precision / ((f.lo * f.hi) ** 0.5) * 100:.2f}%)")

    # ---- flow -------------------------------------------------------------
    def start(self):
        try:
            self.finder = SensFinder(self.base.value(), rounds=self.rounds.value(),
                                     trials_per_side=self.trials.value())
        except ValueError as exc:
            return self.error(str(exc))
        self.trial_no = 0
        self._launch()

    def _launch(self):
        self.table.setRowCount(0)
        for r in self.finder.history:
            self._add_row(r)
        self.result.setText("")
        self.apply_btn.setEnabled(False)
        self._set_running(True)
        self._save_progress()
        if self.fullscreen.isChecked():
            self.fs.enter()
        QTimer.singleShot(300, self._next_trial)  # let the full-screen geometry settle

    # ---- saved progress (resume after closing the app) ----------------------
    def _saved(self) -> dict | None:
        return (self.ctx.config.get("sens_finder") or {}).get("in_progress")

    def _save_progress(self):
        if not self.finder or self.finder.done:
            return
        self.ctx.config.data.setdefault("sens_finder", {})["in_progress"] = {
            "finder": self.finder.to_dict(), "trial_no": self.trial_no,
            "settings": {"game": self.game.currentText(), "dpi": self.dpi.value(), "fov": self.fov.value(),
                         "seconds": self.seconds.value(), "test": self.test_sc.currentData()}}
        self.ctx.config.save()

    def discard_saved(self):
        self.ctx.config.data.setdefault("sens_finder", {}).pop("in_progress", None)
        self.ctx.config.save()
        self._show_resume()

    def _show_resume(self):
        saved = self._saved()
        running = bool(self.arena.session or (self.finder and not self.finder.done))
        if saved and not running:
            f = saved["finder"]
            self.resume_lbl.setText(f"Saved test: round {len(f['history']) + 1} of {f['rounds']}, "
                                    f"range {f['lo']:.3f}–{f['hi']:.3f}")
        for w in (self.resume_lbl, self.resume_btn, self.discard_btn):
            w.setVisible(bool(saved) and not running)

    def resume(self):
        saved = self._saved()
        if not saved:
            return
        try:
            self.finder = SensFinder.from_dict(saved["finder"])
        except (KeyError, TypeError, ValueError) as exc:
            self.discard_saved()
            return self.error(f"The saved test could not be resumed ({exc}); it was discarded.")
        st = saved.get("settings", {})
        self.game.setCurrentText(st.get("game", self.game.currentText()))
        self.dpi.setValue(int(st.get("dpi", self.dpi.value())))
        self.fov.setValue(float(st.get("fov", self.fov.value())))
        self.seconds.setValue(int(st.get("seconds", self.seconds.value())))
        idx = self.test_sc.findData(st.get("test", "rotate"))
        self.test_sc.setCurrentIndex(max(0, idx))
        self.rounds.setValue(self.finder.rounds)
        self.trials.setValue(self.finder.trials_per_side)
        self.trial_no = int(saved.get("trial_no", 0))
        self._launch()

    def _next_trial(self):
        f = self.finder
        if not f:
            return
        if f.done:
            return self._finish()
        if f.round_ready:
            return self._round_screen()
        side, value = f.current()
        self.trial_no += 1
        self._status()
        sc = self.round_scenario(len(f.history))
        session = world.WorldSession(sc, value, sens.GAME_YAW[self.game.currentText()], hfov=self.fov.value(),
                                     duration_ms=self.seconds.value() * 1000, seed=random.randrange(1 << 30))
        hold = " (hold fire)" if sc.kind == "tracking" else ""
        self.arena.use_raw = bool(self.ctx.config.get("mouse", "raw_input", True))
        self.arena.start(session, self.ctx.config.get("crosshair"),
                         title=f"Trial {self.trial_no} of {f.total_trials} · {sc.name}{hold}")

    def round_scenario(self, round_index: int) -> world.Scenario3D:
        """Both sides of a round use the same scenario so their scores compare."""
        key = self.test_sc.currentData()
        if key == "rotate":
            key = ROTATION[round_index % len(ROTATION)]
        return world.SCENARIOS[key]

    def _trial_done(self, session):
        if not self.finder:
            return
        self.finder.record(session.result()["score"])
        self._save_progress()
        self._next_trial()

    def _round_screen(self):
        f = self.finder
        sugg = f.suggested_winner()
        lo, hi = f.means()
        self.awaiting_decision = True
        self.arena.message = (f"Round {len(f.history) + 1} complete · {self.round_scenario(len(f.history)).name}\n\n"
                              f"Lower sensitivity scored {lo:.1f}   ·   higher scored {hi:.1f}\n"
                              f"Keeping the {'lower' if sugg == 'low' else 'higher'} half.\n\n"
                              "Space: continue   ·   L: I preferred lower   ·   H: I preferred higher")
        self.arena.update()
        self._status()

    def _key(self, action: str):
        if action == "abort":
            return self.abort()
        if action == "exit_fullscreen":
            if self.finder and not self.finder.done:
                self.abort()
            return self.fs.exit()
        if self.awaiting_decision and action in ("continue", "low", "high"):
            self.awaiting_decision = False
            res = self.finder.decide(None if action == "continue" else action)
            self._add_row(res)
            self._save_progress()
            self.arena.message = ""
            self._next_trial()

    def _add_row(self, res):
        r = self.table.rowCount()
        self.table.insertRow(r)
        avg = lambda xs: sum(xs) / len(xs)
        vals = [str(r + 1), f"{res.low:.3f}", f"{res.high:.3f}",
                ("low" if res.winner == "low" else "high") + (" ✎" if res.overridden else "")]
        tip = (f"Lower {res.low:.3f} scored {avg(res.low_scores):.1f} · higher {res.high:.3f} scored "
               f"{avg(res.high_scores):.1f}" + (" · chosen by feel" if res.overridden else ""))
        for j, v in enumerate(vals):
            it = QTableWidgetItem(v)
            it.setToolTip(tip)
            self.table.setItem(r, j, it)

    def _finish(self):
        f = self.finder
        game, dpi = self.game.currentText(), self.dpi.value()
        cm = sens.cm_per_360(dpi, f.estimate, sens.GAME_YAW[game])
        pct = f.precision / f.estimate * 100
        self.result.setText(
            f"<span style='font-size:22px;color:{T['accent_hi']}'><b>{f.estimate:.{f.decimals}f}</b></span>"
            f" ±{pct:.2f}%<br>{cm:.2f} cm/360 · eDPI {sens.edpi(dpi, f.estimate):.0f} ({game}, {dpi} DPI)")
        self.arena.message = (f"Your sensitivity: {f.estimate:.{f.decimals}f}  (±{pct:.2f}%)\n"
                              f"{cm:.2f} cm/360\n\nEsc: leave full screen")
        self.arena.update()
        self.apply_btn.setEnabled(True)
        self._set_running(False)
        self.status.setText(f"Finished {f.rounds} rounds, {f.total_trials} trials.")
        hist = list(self.ctx.config.get("sens_finder", "history", []) or [])
        hist.append({"at": datetime.now().isoformat(timespec="seconds"), "game": game, "dpi": dpi,
                     "sensitivity": f.estimate, "precision_pct": round(pct, 3), "cm360": round(cm, 3),
                     "rounds": [{"low": r.low, "high": r.high, "winner": r.winner,
                                 "overridden": r.overridden} for r in f.history]})
        self.ctx.config.data.setdefault("sens_finder", {})["history"] = hist[-20:]
        self.ctx.config.data["sens_finder"].pop("in_progress", None)  # finished: nothing to resume
        self.ctx.config.save()
        self.notify(f"Sens Finder result: {f.estimate} ({cm:.1f} cm/360)")

    def abort(self):
        self.arena.stop(emit=False)
        self.finder = None
        self.awaiting_decision = False
        stopped = "Stopped — progress saved, resume any time." if self._saved() else "Finder aborted."
        self.arena.message = f"{stopped} Esc: leave full screen" if self.fs.active else stopped
        self.arena.update()
        self._set_running(False)
        saved = self._saved()
        self.status.setText("Stopped. Your progress is saved — resume it any time." if saved else "Aborted.")
        self._show_resume()

    def apply(self):
        f = self.finder
        if not f or not f.done:
            return
        m = self.ctx.config.data["mouse"]
        m.update(sensitivity=f.estimate, dpi=self.dpi.value(), game_yaw=self.game.currentText(),
                 fov=self.fov.value())
        self.ctx.config.save()
        self.base.setValue(f.estimate)
        self._show_last()
        self.notify(f"Saved {f.estimate} as your sensitivity — the Aim Lab now trains with it. "
                    "Set it in game yourself.")
        if self.on_applied:
            self.on_applied()

    def showEvent(self, ev):
        self._show_resume()
        super().showEvent(ev)

    def shutdown(self):
        if self.arena.session or self.finder:
            self.abort()
        self.fs.exit()

    def hideEvent(self, ev):
        if self.arena.session:
            self.abort()
        super().hideEvent(ev)
