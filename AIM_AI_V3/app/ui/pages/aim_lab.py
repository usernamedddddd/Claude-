"""Aim Lab: exercise picker, arena, results and custom scenarios."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout,
                               QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QPushButton,
                               QSlider, QSpinBox, QVBoxLayout, QWidget)

from app.aim_engine import metrics
from app.aim_engine.exercises import EXERCISES, ExerciseSpec, scaled

from ..aim_arena import AimArena
from ..widgets import Card, Fullscreen, Heatmap, hbox, label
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

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        body = QWidget()
        body.setObjectName("root")
        h = QHBoxLayout(body)
        h.setContentsMargins(20, 20, 20, 20)
        h.setSpacing(16)
        self.root.addWidget(body)

        side = QVBoxLayout()
        side.setSpacing(12)
        h.addLayout(side, 0)
        pick = Card("Exercises")
        pick.setFixedWidth(260)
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
                                 value=int(ctx.config.get("aim", "duration_s", 45)))
        pick.add(hbox(label("Duration"), self.duration))
        self.start_btn = QPushButton("Start  ▶")
        self.start_btn.setObjectName("primary")
        self.start_btn.clicked.connect(self.start)
        self.stop_btn = QPushButton("Stop (Esc)")
        self.stop_btn.clicked.connect(lambda: self.arena.stop(emit=True))
        pick.add(hbox(self.start_btn, self.stop_btn))
        self.fs_btn = QPushButton("⛶  Full screen (F11)")
        self.fs_btn.clicked.connect(self.toggle_fullscreen)
        pick.add(self.fs_btn)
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
        QShortcut(QKeySequence(Qt.Key_F11), self, activated=self.toggle_fullscreen,
                  context=Qt.WidgetWithChildrenShortcut)
        mid.addWidget(label("Training runs only inside this window. Your cursor is used as-is; "
                            "set your desktop pointer speed in Settings for a cm/360 reference.",
                            "muted", wrap=True))

        res = Card("Last session")
        res.setFixedWidth(260)
        self.res_lbl = label("No session yet.", wrap=True)
        res.add(self.res_lbl)
        res.add(label("Click heatmap (target radii; ring = target edge)", "muted", wrap=True))
        self.heat = Heatmap()
        res.add(self.heat)
        res.lay.addStretch(1)
        h.addWidget(res, 0)

        self.custom: dict[str, ExerciseSpec] = {}
        self._fill()

    def _fill(self):
        cur = self.list.currentItem().data(Qt.UserRole) if self.list.currentItem() else "flick"
        self.list.clear()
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
            self.list.setCurrentRow(0)

    def _spec(self, key: str | None = None) -> ExerciseSpec:
        key = key or self.list.currentItem().data(Qt.UserRole)
        return EXERCISES.get(key) or self.custom[key]

    def _on_pick(self, cur, _prev):
        if cur:
            spec = self._spec(cur.data(Qt.UserRole))
            self.desc.setText(spec.description)
            self.del_btn.setEnabled(spec.key not in EXERCISES)

    def select(self, key: str):
        for i in range(self.list.count()):
            if self.list.item(i).data(Qt.UserRole) == key:
                self.list.setCurrentRow(i)

    def toggle_fullscreen(self):
        if self.arena.session:  # resizing mid-run would end the session
            return
        self.fs.toggle()
        self.fs_btn.setText("Exit full screen (Esc)" if self.fs.active else "⛶  Full screen (F11)")

    def _arena_key(self, action: str):
        if action == "start":
            self.start()
        elif action == "toggle_fullscreen":
            self.toggle_fullscreen()
        elif action == "exit_fullscreen" and self.fs.active:
            self.toggle_fullscreen()

    def start(self):
        spec = scaled(self._spec(), self.diff.value())
        self.ctx.config.set("aim", "difficulty", self.diff.value())
        self.ctx.config.set("aim", "duration_s", self.duration.value())
        self.arena.start(spec, self.duration.value(), self.ctx.config.get("crosshair"))

    def on_finished(self, session):
        self.live.setText("")  # the arena shows the result; drop the frozen live counter
        if not session.events:
            return
        res = session.result()  # exercise = built-in key or "custom:<name>"
        settings = {"spec": session.spec.to_dict(), "arena": [session.width, session.height],
                    "crosshair": self.ctx.config.get("crosshair")}
        self.ctx.analytics.record_session(res, session.events, self.diff.value(), settings)
        out = self.ctx.progression.on_session(res)
        lines = [f"<b>{session.spec.name}</b> · difficulty {self.diff.value()}",
                 f"Score: <b>{res['score']:.0f}</b>",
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
        self.res_lbl.setText("<br>".join(lines))
        if session.spec.kind != "reaction":
            self.heat.set_data(metrics.heatmap([(e.dx, e.dy) for e in session.events]))
        self.arena.message = (f"{session.spec.name}: score {res['score']:.0f} · "
                              f"accuracy {res['accuracy']:.1f}%")
        self.arena.update()
        self.notify(f"Session saved: {session.spec.name} – score {res['score']:.0f}")

    def new_scenario(self):
        dlg = ScenarioDialog(self, self._spec())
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
        if spec.key in EXERCISES:
            return
        if self.confirm(f"Delete custom scenario '{spec.name}'?"):
            self.ctx.playbook.delete_scenario(spec.name)
            self._fill()

    def refresh(self):
        pass
