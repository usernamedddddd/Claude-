"""Settings: sensitivity calculator, crosshair, local AI, data management, safety policy."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QPointF
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (QCheckBox, QColorDialog, QComboBox, QDoubleSpinBox, QFileDialog,
                               QFormLayout, QGridLayout, QLineEdit, QPushButton, QSpinBox, QWidget)

from app.ai_coach.llm import LLMError, OllamaClient
from app.aim_engine import sensitivity as sens
from app.core import paths
from app.core.safety import POLICY
from app.core.tasks import run_async

from ..aim_arena import draw_crosshair
from ..widgets import Card, hbox, label, page
from .base import Page


class CrosshairPreview(QWidget):
    def __init__(self, cfg: dict):
        super().__init__()
        self.cfg = cfg
        self.setFixedSize(140, 140)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor("#3b4048"))
        p.fillRect(0, 0, self.width(), self.height() // 2, QColor("#6d7680"))
        draw_crosshair(p, QPointF(self.width() / 2, self.height() / 2), self.cfg)


class SettingsPage(Page):
    title = "Settings"
    subtitle = "Sensitivity, crosshair, local AI and your data."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        cfg = ctx.config
        scroll, lay = page("Settings", f"User data folder: {paths.user_dir()}")
        self.root.addWidget(scroll)
        g = QGridLayout()
        g.setSpacing(16)
        lay.addLayout(g)

        # sensitivity
        sc = Card("Sensitivity calculator")
        f = QFormLayout()
        self.dpi = QSpinBox(minimum=50, maximum=32000, singleStep=50, value=int(cfg.get("mouse", "dpi", 800)))
        self.sens = QDoubleSpinBox(decimals=3, minimum=0.001, maximum=100, singleStep=0.01,
                                   value=float(cfg.get("mouse", "sensitivity", 0.35)))
        self.game = QComboBox()
        self.game.addItems(list(sens.GAME_YAW))
        self.game.setCurrentText(cfg.get("mouse", "game_yaw", "valorant"))
        self.to_game = QComboBox()
        self.to_game.addItems(list(sens.GAME_YAW))
        self.to_game.setCurrentText("cs2")
        self.target_cm = QDoubleSpinBox(decimals=1, minimum=5, maximum=200, value=40)
        f.addRow("Mouse DPI", self.dpi)
        f.addRow("In-game sensitivity", self.sens)
        f.addRow("Sensitivity scale", self.game)
        f.addRow("Convert to", self.to_game)
        f.addRow("Find sensitivity for cm/360", self.target_cm)
        sc.add(f)
        self.raw = QCheckBox("Raw mouse input in 3D modes (Windows)")
        self.raw.setChecked(bool(cfg.get("mouse", "raw_input", True)))
        self.raw.setToolTip("Reads mouse counts sent to AIM.AI's own window. Pointer speed and "
                            "acceleration then don't matter. Nothing else is read.")
        self.raw.toggled.connect(lambda v: self.ctx.config.set("mouse", "raw_input", v))
        sc.add(self.raw)
        again = QPushButton("Run first-time setup again")
        again.clicked.connect(self._rerun_setup)
        sc.add(again)
        self.calc = label("", wrap=True)
        sc.add(self.calc)
        sc.add(label("These are plain calculations from numbers you type. AIM.AI never reads "
                     "game settings.", "muted", wrap=True))
        for w in (self.dpi, self.sens, self.target_cm):
            w.valueChanged.connect(self._calc)
        for w in (self.game, self.to_game):
            w.currentTextChanged.connect(self._calc)
        sc.lay.addStretch(1)  # keep content top-aligned when the row is taller
        g.addWidget(sc, 0, 0)

        # crosshair
        cc = Card("Crosshair (Aim Lab)")
        ch = cfg.get("crosshair")
        self.ch_cfg = dict(ch)
        self.preview = CrosshairPreview(self.ch_cfg)
        f2 = QFormLayout()
        self.ch_color = QPushButton(ch["color"])
        self.ch_color.clicked.connect(self._pick_color)
        self.ch_len = QSpinBox(minimum=0, maximum=30, value=ch["length"])
        self.ch_th = QSpinBox(minimum=1, maximum=10, value=ch["thickness"])
        self.ch_gap = QSpinBox(minimum=0, maximum=20, value=ch["gap"])
        self.ch_dot = QCheckBox("Centre dot")
        self.ch_dot.setChecked(ch["dot"])
        self.ch_out = QCheckBox("Outline")
        self.ch_out.setChecked(ch["outline"])
        for t, w in (("Colour", self.ch_color), ("Line length", self.ch_len), ("Thickness", self.ch_th),
                     ("Gap", self.ch_gap), ("", self.ch_dot), ("", self.ch_out)):
            f2.addRow(t, w)
        for w in (self.ch_len, self.ch_th, self.ch_gap):
            w.valueChanged.connect(self._crosshair_changed)
        for w in (self.ch_dot, self.ch_out):
            w.toggled.connect(self._crosshair_changed)
        cc.add(hbox(f2, self.preview))
        cc.lay.addStretch(1)  # keep content top-aligned when the row is taller
        g.addWidget(cc, 0, 1)

        # AI
        ac = Card("Local AI coach")
        ai = cfg.get("ai")
        f3 = QFormLayout()
        self.ai_on = QCheckBox("Use a local language model (Ollama-compatible)")
        self.ai_on.setChecked(ai["llm_enabled"])
        self.ai_url = QLineEdit(ai["endpoint"])
        self.ai_model = QComboBox()
        self.ai_model.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.ai_model.setMinimumContentsLength(14)
        self.ai_model.setEditable(True)
        self.ai_model.addItem(ai["model"])
        self.ai_gpu = QSpinBox(minimum=-1, maximum=200, value=int(ai["num_gpu"]))
        self.ai_gpu.setSpecialValueText("auto")
        self.ai_ctx = QSpinBox(minimum=512, maximum=32768, singleStep=512, value=int(ai["num_ctx"]))
        self.ai_remote = QCheckBox("Allow a model server on another computer")
        self.ai_remote.setChecked(ai["allow_remote"])
        f3.addRow(self.ai_on)
        f3.addRow("Endpoint", self.ai_url)
        f3.addRow("Model", self.ai_model)
        f3.addRow("GPU layers (0 = CPU only)", self.ai_gpu)
        f3.addRow("Context size", self.ai_ctx)
        f3.addRow(self.ai_remote)
        ac.add(f3)
        ac.add(label("For an RTX 3080 12 GB, an 8B model at Q4_K_M (≈5 GB) runs fully on the GPU. "
                     "Install Ollama yourself, then e.g. `ollama pull llama3.1:8b-instruct-q4_K_M`. "
                     "If the model is missing or slow, the offline coach answers instead.",
                     "muted", wrap=True))
        test = QPushButton("Test connection")
        test.clicked.connect(self._test_ai)
        self.test_btn = test
        save_ai = QPushButton("Save AI settings")
        save_ai.setObjectName("primary")
        save_ai.clicked.connect(self._save_ai)
        self.ai_status = label("", "muted", wrap=True)
        ac.add(hbox(test, save_ai, None))
        ac.add(self.ai_status)
        ac.lay.addStretch(1)  # keep content top-aligned when the row is taller
        g.addWidget(ac, 1, 0)

        # data
        dc = Card("Your data")
        dc.add(label("Personal data (sessions, lineups, strategies, notes) is stored in SQLite in "
                     "your user folder, separate from the bundled game knowledge, so knowledge "
                     "updates never erase it.", "muted", wrap=True))
        dc.add(label(f"Folder: {paths.user_dir()}", "muted", wrap=True))
        b1 = QPushButton("Back up database")
        b1.clicked.connect(self._backup)
        b2 = QPushButton("Export to JSON…")
        b2.clicked.connect(self._export)
        b3 = QPushButton("Import (merge)…")
        b3.clicked.connect(lambda: self._import(False))
        b4 = QPushButton("Import (replace)…")
        b4.setObjectName("danger")
        b4.clicked.connect(lambda: self._import(True))
        dc.add(hbox(b1, b2, None))
        dc.add(hbox(b3, b4, None))
        k = ctx.knowledge
        dc.add(label(f"Bundled knowledge: maps v{k.maps_data['knowledge_version']}, agents "
                     f"v{k.agents_data['knowledge_version']}, patch {k.patch}, snapshot "
                     f"{k.agents_data['snapshot_date']}. Schema version {ctx.db.version}.", "muted", wrap=True))
        dc.lay.addStretch(1)  # keep content top-aligned when the row is taller
        g.addWidget(dc, 1, 1)

        pc = Card("Game independence")
        pc.add(label(POLICY, wrap=True))
        g.addWidget(pc, 2, 0, 1, 2)
        lay.addStretch(1)
        self._calc()

    # ---- sensitivity ------------------------------------------------------
    def _calc(self, *_):
        try:
            yaw = sens.GAME_YAW[self.game.currentText()]
            cm = sens.cm_per_360(self.dpi.value(), self.sens.value(), yaw)
            conv = sens.convert(self.sens.value(), self.game.currentText(), self.to_game.currentText())
            need = sens.sens_for_cm(self.target_cm.value(), self.dpi.value(), yaw)
        except ValueError as exc:
            self.calc.setText(str(exc))
            return
        self.calc.setText(
            f"<b>{cm:.1f} cm/360</b> ({cm / 2.54:.1f} in) · eDPI {sens.edpi(self.dpi.value(), self.sens.value()):.0f}<br>"
            f"Equivalent {self.to_game.currentText()} sensitivity: <b>{conv:.3f}</b><br>"
            f"Sensitivity for {self.target_cm.value():.1f} cm/360: <b>{need:.3f}</b>")
        c = self.ctx.config
        c.data["mouse"].update(dpi=self.dpi.value(), sensitivity=self.sens.value(),
                               game_yaw=self.game.currentText())
        c.save()

    def _rerun_setup(self):
        from ..setup_wizard import run_first_time
        run_first_time(self.window_)
        m = self.ctx.config.get("mouse")  # reflect what the wizard saved
        self.dpi.setValue(int(m.get("dpi", 800)))
        self.sens.setValue(float(m.get("sensitivity", 0.35)))
        self.game.setCurrentText(m.get("game_yaw", "valorant"))
        self.raw.setChecked(bool(m.get("raw_input", True)))

    # ---- crosshair --------------------------------------------------------
    def _pick_color(self):
        col = QColorDialog.getColor(QColor(self.ch_cfg["color"]), self, "Crosshair colour")
        if col.isValid():
            self.ch_cfg["color"] = col.name()
            self.ch_color.setText(col.name())
            self._crosshair_changed()

    def _crosshair_changed(self, *_):
        self.ch_cfg.update(length=self.ch_len.value(), thickness=self.ch_th.value(),
                           gap=self.ch_gap.value(), dot=self.ch_dot.isChecked(),
                           outline=self.ch_out.isChecked())
        self.ctx.config.data["crosshair"] = dict(self.ch_cfg)
        self.ctx.config.save()
        self.preview.update()

    # ---- AI ---------------------------------------------------------------
    def _ai_values(self) -> dict:
        return {"llm_enabled": self.ai_on.isChecked(), "endpoint": self.ai_url.text().strip(),
                "model": self.ai_model.currentText().strip(), "num_gpu": self.ai_gpu.value(),
                "num_ctx": self.ai_ctx.value(), "allow_remote": self.ai_remote.isChecked(),
                "timeout_s": self.ctx.config.get("ai", "timeout_s", 60)}

    def _save_ai(self):
        vals = self._ai_values()
        try:
            OllamaClient.from_config(vals)
        except LLMError as exc:
            return self.error(str(exc))
        self.ctx.config.data["ai"].update(vals)
        self.ctx.config.save()
        self.ctx.coach.ai_config = self.ctx.config.data["ai"]
        self.notify("AI settings saved")

    def _test_ai(self):
        vals = self._ai_values()
        self.test_btn.setEnabled(False)
        self.test_btn.setText("Testing…")
        self.ai_status.setText("Contacting local model server…")

        def reset():
            self.test_btn.setEnabled(True)
            self.test_btn.setText("Test connection")

        def probe():
            client = OllamaClient.from_config(vals)
            return client.models()

        def done(models):
            reset()
            cur = self.ai_model.currentText()
            self.ai_model.clear()
            self.ai_model.addItems(models or [cur])
            self.ai_model.setCurrentText(cur)
            ok = cur in models
            self.ai_status.setText(f"Connected. {len(models)} model(s) installed. "
                                   + ("Selected model found." if ok else
                                      f"'{cur}' is not installed — pick one above or pull it."))

        run_async(probe, done, lambda e: (reset(), self.ai_status.setText(f"Not reachable: {e}")))

    # ---- data -------------------------------------------------------------
    def _backup(self):
        p = self.ctx.db.backup()
        self.notify(f"Backup written: {p}")

    def _export(self):
        default = paths.user_dir() / "exports" / f"aimai-export-{datetime.now():%Y%m%d-%H%M}.json"
        path, _ = QFileDialog.getSaveFileName(self, "Export", str(default), "JSON (*.json)")
        if path:
            self.ctx.db.export_json(Path(path))
            self.notify(f"Exported to {path}")

    def _import(self, replace: bool):
        path, _ = QFileDialog.getOpenFileName(self, "Import", str(paths.user_dir() / "exports"), "JSON (*.json)")
        if not path:
            return
        if replace and not self.confirm("Replace ALL personal data with this file? "
                                        "A backup is made first."):
            return
        try:
            counts = self.ctx.db.import_json(Path(path), replace=replace)
        except (ValueError, OSError) as exc:
            return self.error(f"Import failed: {exc}")
        self.notify("Imported: " + ", ".join(f"{k} {v}" for k, v in counts.items() if v))
