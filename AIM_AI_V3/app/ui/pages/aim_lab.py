"""Aim Lab: 3D first-person scenarios at your game sensitivity, classic 2D drills,
results with personal bests and score history, playlists and custom scenarios."""
from __future__ import annotations

import random

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout,
                               QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QPushButton,
                               QSlider, QSpinBox, QTabWidget, QVBoxLayout, QWidget)

from app.aim_engine import metrics
from app.aim_engine import sensitivity as sens
from app.aim_engine import world
from app.aim_engine.exercises import EXERCISES, ExerciseSpec, scaled
from app.core import paths

from ..aim_arena import AimArena
from ..camera_arena import CameraArena
from ..sound import Sounds
from ..widgets import Card, Fullscreen, vscroll, Heatmap, hbox, label, line_chart, plot_series
from .sens_finder import DEFAULT_HFOV, SensFinderPage

# 2D drill -> closest 3D scenario, used to turn the coach's daily plan into a 3D playlist
PLAN_3D = {"flick": "w_wide", "microflick": "w_micro", "tracking": "w_smooth", "reaction": "w_reflex",
           "switching": "w_grid", "precision": "w_precise", "moving": "w_strafe_click"}
PLAYLISTS = ["Single scenario", "Today's coach plan (3D)", "All 3D scenarios"]
BREAK_MS = 3000
from .base import Page


class ScenarioDialog(QDialog):
    def __init__(self, parent=None, base: ExerciseSpec | None = None):
        super().__init__(parent)
        self.setWindowTitle("Custom scenario")
        base = base or EXERCISES["flick"]
        f = QFormLayout(self)
        self.name = QLineEdit("" if base.key in EXERCISES else base.name)
        self.kind = QComboBox()
        self.kind.addItems(["click", "tracking"])
        self.kind.setCurrentText(base.kind if base.kind != "reaction" else "click")
        self.radius = QDoubleSpinBox(decimals=3, minimum=0.005, maximum=0.2, singleStep=0.005,
                                     value=base.radius or 0.03)
        self.targets = QSpinBox(minimum=1, maximum=8, value=base.targets)
        self.speed = QDoubleSpinBox(decimals=2, minimum=0, maximum=3, singleStep=0.05, value=base.speed)
        self.lifetime = QSpinBox(minimum=0, maximum=10000, singleStep=100, value=base.lifetime_ms)
        self.spread = QDoubleSpinBox(decimals=2, minimum=0.05, maximum=1, singleStep=0.05,
                                     value=base.spawn_spread)
        self.desc = QLineEdit(base.description)
        for text, w in (("Name", self.name), ("Type", self.kind),
                        ("Target radius (fraction of arena)", self.radius),
                        ("Targets at once", self.targets), ("Speed (arena/s)", self.speed),
                        ("Lifetime ms (0 = until hit)", self.lifetime),
                        ("Spawn spread (0-1)", self.spread), ("Description", self.desc)):
            f.addRow(text, w)
        bb = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        f.addRow(bb)

    def spec(self) -> ExerciseSpec:
        name = self.name.text().strip()
        if not name:
            raise ValueError("name is required")
        return ExerciseSpec.from_dict({
            "key": "custom:" + name, "name": name, "kind": self.kind.currentText(),
            "description": self.desc.text().strip() or "Custom scenario",
            "radius": self.radius.value(), "targets": self.targets.value(),
            "speed": self.speed.value(), "lifetime_ms": self.lifetime.value(),
            "spawn_spread": self.spread.value()})


class AimLabPage(Page):
    title = "Aim Lab"
    subtitle = "3D scenarios at your game sensitivity, classic 2D drills, and the blind sensitivity finder."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        body = QWidget()
        body.setObjectName("root")
        h = QHBoxLayout(body)
        h.setContentsMargins(12, 12, 12, 12)
        h.setSpacing(14)
        # two modes: training, and the sensitivity finder (which trains on the same 3D scenarios)
        self.mode_tabs = QTabWidget()
        self.mode_tabs.addTab(body, "Train")
        self.finder = SensFinderPage(ctx, window)
        self.finder.on_applied = self._finder_applied
        self.mode_tabs.addTab(self.finder, "Find my sensitivity")
        self.mode_tabs.currentChanged.connect(self._mode_changed)
        self.root.addWidget(self.mode_tabs)

        side_w = QWidget()
        side = QVBoxLayout(side_w)
        side.setContentsMargins(0, 0, 0, 0)
        side.setSpacing(12)
        left_col = QVBoxLayout()  # scrolling options on top, actions pinned below (always visible)
        left_col.setSpacing(10)
        left_col.addWidget(vscroll(side_w, 224), 1)
        h.addLayout(left_col, 0)
        pick = Card("Scenarios")
        pick.setFixedWidth(224)
        self.list = QListWidget()
        self.list.setMinimumHeight(240)
        self.list.currentItemChanged.connect(self._on_pick)
        pick.add(self.list)
        self.desc = label("", "muted", wrap=True)
        pick.add(self.desc)
        self.diff = QSlider(Qt.Horizontal, minimum=1, maximum=10,
                            value=int(ctx.config.get("aim", "difficulty", 5)))
        self.diff_lbl = label()
        self.diff.valueChanged.connect(lambda v: self.diff_lbl.setText(f"Difficulty {v}/10"))
        self.diff_lbl.setText(f"Difficulty {self.diff.value()}/10")
        pick.add(self.diff_lbl)
        pick.add(self.diff)
        self.duration = QSpinBox(minimum=15, maximum=300, singleStep=15, suffix=" s",
                                 value=int(ctx.config.get("aim", "duration_s", 60)))
        pick.add(hbox(label("Duration"), self.duration))
        self.playlist = QComboBox()
        self.playlist.addItems(PLAYLISTS)
        pick.add(hbox(label("Run"), self.playlist))
        self.sound_on = QCheckBox("Hit sounds")
        self.sound_on.setChecked(bool(ctx.config.get("aim", "sound", True)))
        self.sound_on.toggled.connect(lambda v: ctx.config.set("aim", "sound", v))
        pick.add(self.sound_on)
        self.sens_lbl = label("", "muted", wrap=True)
        pick.add(self.sens_lbl)
        self.start_btn = QPushButton("Start  ▶")
        self.start_btn.setObjectName("primary")
        self.start_btn.clicked.connect(self.start)
        self.stop_btn = QPushButton("Stop (Esc)")
        self.stop_btn.clicked.connect(self.stop)
        actions = Card()
        actions.setFixedWidth(236)
        actions.add(hbox(self.start_btn, self.stop_btn))
        self.fs_btn = QPushButton("⛶  Full screen (F11)")
        self.fs_btn.clicked.connect(self.toggle_fullscreen)
        actions.add(self.fs_btn)
        left_col.addWidget(actions, 0)
        new_btn = QPushButton("Custom…")
        new_btn.clicked.connect(self.new_scenario)
        self.del_btn = QPushButton("Delete")
        self.del_btn.setObjectName("danger")
        self.del_btn.clicked.connect(self.delete_scenario)
        pick.add(hbox(new_btn, self.del_btn))
        side.addWidget(pick)
        side.addStretch(1)

        mid = QVBoxLayout()
        h.addLayout(mid, 1)
        self.live = label("", "muted")
        mid.addWidget(self.live)
        self.arena = AimArena()
        self.arena.finished.connect(self.on_finished)
        self.arena.stats.connect(self.live.setText)
        mid.addWidget(self.arena, 1)
        self.fs = Fullscreen(self.arena)
        self.arena.key_action.connect(self._arena_key)
        self.arena3d = CameraArena()
        self.arena3d.message = "Pick a scenario and press Start (Space)"
        self.arena3d.finished.connect(self.on_finished)
        self.arena3d.key_action.connect(self._arena_key)
        mid.addWidget(self.arena3d, 1)
        self.fs3d = Fullscreen(self.arena3d)
        self.queue: list[str] = []
        self._break = QTimer(self, singleShot=True, interval=BREAK_MS)
        self._break.timeout.connect(self.start)
        self._sounds: Sounds | None = None
        QShortcut(QKeySequence(Qt.Key_F11), self, activated=self.toggle_fullscreen,
                  context=Qt.WidgetWithChildrenShortcut)
        self.hint = label("", "muted", wrap=True)
        mid.addWidget(self.hint)

        res = Card("Last session")
        res.setFixedWidth(220)
        self.res_lbl = label("No session yet.", wrap=True)
        res.add(self.res_lbl)
        self.hist_chart = line_chart()
        self.hist_chart.setMinimumHeight(120)
        self.hist_chart.setMaximumHeight(140)
        res.add(label("Score history (this scenario & difficulty)", "muted", wrap=True))
        res.add(self.hist_chart)
        res.add(label("Click heatmap (target radii; ring = target edge)", "muted", wrap=True))
        self.heat = Heatmap()
        res.add(self.heat)
        res.lay.addStretch(1)
        h.addWidget(vscroll(res, 220), 0)

        self.custom: dict[str, ExerciseSpec] = {}
        self._fill()

    def _header(self, text: str):
        it = QListWidgetItem(text)
        it.setFlags(Qt.NoItemFlags)
        it.setForeground(Qt.gray)
        self.list.addItem(it)

    def _fill(self):
        cur = self.list.currentItem().data(Qt.UserRole) if self.list.currentItem() else "w_grid"
        self.list.clear()
        self._header("3D · your game sensitivity")
        for sc in world.SCENARIOS.values():
            it = QListWidgetItem(sc.name)
            it.setData(Qt.UserRole, sc.key)
            self.list.addItem(it)
        self._header("2D · classic desktop drills")
        for spec in EXERCISES.values():
            it = QListWidgetItem(spec.name)
            it.setData(Qt.UserRole, spec.key)
            self.list.addItem(it)
        self.custom = {s.key: s for s in self.ctx.playbook.scenarios()}
        for spec in self.custom.values():
            it = QListWidgetItem("★ " + spec.name)
            it.setData(Qt.UserRole, spec.key)
            self.list.addItem(it)
        for i in range(self.list.count()):
            if self.list.item(i).data(Qt.UserRole) == cur:
                self.list.setCurrentRow(i)
                break
        else:
            self.list.setCurrentRow(1)

    def _key(self) -> str:
        it = self.list.currentItem()
        return it.data(Qt.UserRole) if it and it.data(Qt.UserRole) else "w_grid"

    def _is3d(self, key: str | None = None) -> bool:
        return (key or self._key()) in world.SCENARIOS

    def _spec(self, key: str | None = None):
        key = key or self._key()
        return world.SCENARIOS.get(key) or EXERCISES.get(key) or self.custom[key]

    def _active(self):
        return self.arena3d if self._is3d() else self.arena

    def _active_fs(self) -> Fullscreen:
        return self.fs3d if self._is3d() else self.fs

    def _on_pick(self, cur, _prev):
        if not cur or not cur.data(Qt.UserRole):
            return
        if self.arena.session or self.arena3d.session:
            return
        spec = self._spec(cur.data(Qt.UserRole))
        self.desc.setText(spec.description)
        self.del_btn.setEnabled(spec.key not in EXERCISES and spec.key not in world.SCENARIOS)
        is3d = self._is3d(spec.key)
        if self.fs.active or self.fs3d.active:  # never switch arenas while one is full screen
            return
        self.arena3d.setVisible(is3d)
        self.arena.setVisible(not is3d)
        self._update_hint()
        self._show_history(spec.key)

    def _mouse(self) -> tuple[float, float, float, float]:
        m = self.ctx.config.get("mouse")
        game = m.get("game_yaw", "valorant")
        fov = float(m.get("fov") or DEFAULT_HFOV.get(game, 103.0))
        return float(m.get("sensitivity", 0.35)), sens.GAME_YAW.get(game, 0.07), fov, float(m.get("dpi", 800))

    def _update_hint(self):
        s, yaw, fov, dpi = self._mouse()
        game = self.ctx.config.get("mouse", "game_yaw", "valorant")
        if self._is3d():
            cm = sens.cm_per_360(dpi, s, yaw)
            self.sens_lbl.setText(f"3D uses your Settings sensitivity: {s} ({game}) at {dpi:.0f} DPI = "
                                  f"{cm:.1f} cm/360, FOV {fov:g}°.")
            self.hint.setText("Mouse look like a shooter: hold fire on tracking scenarios. For an exact "
                              "match set Windows pointer speed 6/11 with Enhance pointer precision off. "
                              "Space starts · F11 full screen · Esc stops.")
        else:
            self.sens_lbl.setText("")
            self.hint.setText("Classic 2D drill: your desktop cursor moves freely in the window. "
                              "Space starts · F11 full screen · Esc stops.")

    def select(self, key: str):
        for i in range(self.list.count()):
            if self.list.item(i).data(Qt.UserRole) == key:
                self.list.setCurrentRow(i)

    def _show_history(self, key: str):
        hist = self.ctx.analytics.score_history(key, self.diff.value())
        plot_series(self.hist_chart, [str(i + 1) for i in range(len(hist))], hist)

    def toggle_fullscreen(self):
        if self.arena.session or self.arena3d.session:  # resizing mid-run would end the session
            return
        fs = self._active_fs()
        fs.toggle()
        self.fs_btn.setText("Exit full screen (Esc)" if fs.active else "⛶  Full screen (F11)")

    def _arena_key(self, action: str):
        if action in ("start", "continue"):
            if not (self.arena.session or self.arena3d.session):
                self._break.stop()
                self.start()
        elif action == "toggle_fullscreen":
            self.toggle_fullscreen()
        elif action == "abort":  # Esc during a 3D run
            self.stop()
        elif action == "exit_fullscreen":
            if self.queue or self._break.isActive():  # first Esc cancels the playlist
                self._cancel_playlist()
            elif self.fs.active or self.fs3d.active:
                self.toggle_fullscreen()

    def _cancel_playlist(self):
        self.queue.clear()
        self._break.stop()
        for a in (self.arena, self.arena3d):
            a.message = "Playlist stopped."
            a.update()

    def stop(self):
        self.queue.clear()
        self._break.stop()
        if self.arena3d.session:
            self.arena3d.stop(emit=True)
        if self.arena.session:
            self.arena.stop(emit=True)

    def start(self):
        if self.arena.session or self.arena3d.session:
            return
        if not self.queue and self.playlist.currentIndex() > 0 and not self._break.isActive():
            self.queue = self._playlist_keys()
        if self.queue:
            self.select(self.queue.pop(0))
        self.ctx.config.set("aim", "difficulty", self.diff.value())
        self.ctx.config.set("aim", "duration_s", self.duration.value())
        crosshair = self.ctx.config.get("crosshair")
        if self._is3d():
            sc = world.scaled(self._spec(), self.diff.value())
            s, yaw, fov, _dpi = self._mouse()
            session = world.WorldSession(sc, s, yaw, hfov=fov, duration_ms=self.duration.value() * 1000,
                                         seed=random.randrange(1 << 30))
            if self._sounds is None:
                self._sounds = Sounds(paths.user_dir() / "sounds")
            self._sounds.enabled = self.sound_on.isChecked()
            self.arena3d.sounds = self._sounds
            self.arena3d._kills_seen = 0
            left = f"  ·  {len(self.queue)} more in playlist" if self.queue else ""
            self.arena3d.start(session, crosshair, title=f"{sc.name}{left}", countdown_ms=2000)
        else:
            spec = scaled(self._spec(), self.diff.value())
            self.arena.start(spec, self.duration.value(), crosshair)

    def _playlist_keys(self) -> list[str]:
        if self.playlist.currentIndex() == 1:
            keys = [PLAN_3D[p["exercise"]] for p in self.ctx.coach.daily_plan() if p["exercise"] in PLAN_3D]
            return list(dict.fromkeys(keys))  # keep order, drop repeats
        return list(world.SCENARIOS)

    def on_finished(self, session):
        self.live.setText("")  # the arena shows the result; drop the frozen live counter
        is3d = isinstance(session, world.WorldSession)
        spec = session.scenario if is3d else session.spec
        arena = self.arena3d if is3d else self.arena
        if not session.events:
            arena.message = f"{spec.name}: no shots recorded, nothing saved."
            arena.update()
            self.queue.clear()
            return
        res = session.result()  # exercise = scenario key, built-in key or "custom:<name>"
        if is3d:
            s, yaw, fov, dpi = self._mouse()
            settings = {"scenario": spec.to_dict(), "sensitivity": s, "yaw": yaw, "fov": fov, "dpi": dpi,
                        "crosshair": self.ctx.config.get("crosshair")}
        else:
            settings = {"spec": spec.to_dict(), "arena": [session.width, session.height],
                        "crosshair": self.ctx.config.get("crosshair")}
        prev_best = self.ctx.analytics.best_score(res["exercise"], self.diff.value())
        self.ctx.analytics.record_session(res, session.events, self.diff.value(), settings)
        out = self.ctx.progression.on_session(res)
        new_pb = prev_best is not None and res["score"] > prev_best
        lines = [f"<b>{spec.name}</b> · difficulty {self.diff.value()}",
                 f"Score: <b>{res['score']:.0f}</b>"
                 + (" · <span style='color:#2bd47d'><b>NEW PERSONAL BEST</b></span>" if new_pb else
                    f" · best {prev_best:.0f}" if prev_best is not None else " · first run"),
                 f"Accuracy: {res['accuracy']:.1f}%  ({res['hits']}/{res['shots']})"]
        if res["tracking_pct"] is not None:
            lines.append(f"Time on target: {res['tracking_pct']:.1f}%")
        if res["avg_reaction_ms"]:
            lines.append(f"Avg reaction: {res['avg_reaction_ms']:.0f} ms")
        if res["overshoot_pct"] is not None:
            lines.append(f"Overshoot: {res['overshoot_pct']:.1f}% · Undershoot: {res['undershoot_pct']:.1f}%")
        if res["consistency"] is not None:
            lines.append(f"Consistency: {res['consistency']:.0f}/100")
        if res.get("expired"):
            lines.append(f"Expired targets: {res['expired']}")
        for m in out["missions_completed"]:
            lines.append(f"✔ Mission complete: {m}")
        for a in out["achievements"]:
            lines.append(f"🏆 Achievement: {a}")
        if is3d and spec.kind == "flash":
            lines[2] = f"Dodged: {res['hits']}/{res['shots']} ({res['accuracy']:.0f}%)"
            if res["avg_reaction_ms"]:
                lines.append(f"Avg time to turn away: {res['avg_reaction_ms']:.0f} ms")
        elif is3d and res.get("kills") is not None:
            lines.insert(3, f"Kills: {res['kills']}")
        if res.get("placement_err_deg") is not None:
            lines.insert(3, f"Crosshair placement error: {res['placement_err_deg']:.1f}° from the head line")
        self.res_lbl.setText("<br>".join(lines))
        if spec.kind != "reaction":
            self.heat.set_data(metrics.heatmap([(e.dx, e.dy) for e in session.events]))
        self._show_history(res["exercise"])
        pb_txt = "  ·  NEW PERSONAL BEST" if new_pb else ""
        arena.message = f"{spec.name}: score {res['score']:.0f} · accuracy {res['accuracy']:.1f}%{pb_txt}"
        if self.queue:
            arena.message += (f"\n\nNext: {world.exercise_name(self.queue[0])} in {BREAK_MS // 1000} s"
                              "   ·   Space: start now   ·   Esc: stop playlist")
            self._break.start()
        arena.update()
        self.notify(f"Session saved: {spec.name} – score {res['score']:.0f}")

    def new_scenario(self):
        base = self._spec()
        dlg = ScenarioDialog(self, base if isinstance(base, ExerciseSpec) else None)
        if dlg.exec():
            try:
                spec = dlg.spec()
            except ValueError as exc:
                return self.error(str(exc))
            self.ctx.playbook.save_scenario(spec)
            self._fill()
            self.select(spec.key)

    def delete_scenario(self):
        spec = self._spec()
        if spec.key in EXERCISES or spec.key in world.SCENARIOS:
            return
        if self.confirm(f"Delete custom scenario '{spec.name}'?"):
            self.ctx.playbook.delete_scenario(spec.name)
            self._fill()

    def refresh(self):
        self._update_hint()

    def _mode_changed(self, index: int):
        # never leave a run going (and the mouse grabbed) in the tab you just left
        if index == 1:
            self.stop()
        elif self.finder.arena.session or (self.finder.finder and not self.finder.finder.done):
            self.finder.abort()  # only a run in progress; a finished result stays on screen
        self._update_hint()

    def _finder_applied(self):
        self.mode_tabs.setCurrentIndex(0)
        self.select(self._key() if self._is3d() else "w_grid")
        self._update_hint()

    def show_finder(self):
        self.mode_tabs.setCurrentIndex(1)

    def shutdown(self):
        self.finder.shutdown()
        self.stop()
        self.fs.exit()
        self.fs3d.exit()

    def hideEvent(self, ev):
        # leaving the page mid-run must release the mouse and stop the playlist
        if self.arena3d.session and not self.fs3d.active:
            self.stop()
        super().hideEvent(ev)
