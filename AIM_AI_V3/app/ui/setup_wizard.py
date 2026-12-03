"""First-run setup: game, DPI, sensitivity, FOV and mouse input, with an optional warm-up."""
from __future__ import annotations

from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFormLayout, QHBoxLayout,
                               QPushButton, QSpinBox, QVBoxLayout)

from app.aim_engine import sensitivity as sens

from .pages.sens_finder import DEFAULT_HFOV
from .rawinput import raw_mouse
from .widgets import Card, label


class SetupWizard(QDialog):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.setWindowTitle("Welcome to AIM.AI")
        self.setMinimumWidth(520)
        m = config.get("mouse")
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 18)
        v.setSpacing(12)
        v.addWidget(label("Set up AIM.AI", "h1"))
        v.addWidget(label("Enter the settings you use in game. The 3D training and the sensitivity finder "
                          "use them so practice matches your real aim. You can change them later in "
                          "Settings.", "muted", wrap=True))
        card = Card()
        f = QFormLayout()
        self.game = QComboBox()
        self.game.addItems(list(sens.GAME_YAW))
        self.game.setCurrentText(m.get("game_yaw", "valorant"))
        self.dpi = QSpinBox(minimum=50, maximum=32000, singleStep=50, value=int(m.get("dpi", 800)))
        self.sens = QDoubleSpinBox(decimals=3, minimum=0.001, maximum=100, singleStep=0.01,
                                   value=float(m.get("sensitivity", 0.35)))
        self.fov = QDoubleSpinBox(decimals=2, minimum=50, maximum=130,
                                  value=float(m.get("fov") or DEFAULT_HFOV.get(self.game.currentText(), 103)))
        self.game.currentTextChanged.connect(lambda g: self.fov.setValue(DEFAULT_HFOV.get(g, 103)))
        f.addRow("Game", self.game)
        f.addRow("Mouse DPI", self.dpi)
        f.addRow("In-game sensitivity", self.sens)
        f.addRow("Horizontal FOV", self.fov)
        card.add(f)
        self.calc = label("", "h2")
        card.add(self.calc)
        v.addWidget(card)

        available = raw_mouse().available
        self.raw = QCheckBox("Use raw mouse input in 3D modes (recommended)")
        self.raw.setChecked(available and bool(m.get("raw_input", True)))
        self.raw.setEnabled(available)
        v.addWidget(self.raw)
        self.pointer = label("", "muted", wrap=True)
        v.addWidget(self.pointer)
        self.raw.toggled.connect(self._update)
        self.warmup = QCheckBox("Start a 30-second Wall Grid warm-up when I finish")
        self.warmup.setChecked(True)
        v.addWidget(self.warmup)

        skip = QPushButton("Skip for now")
        skip.clicked.connect(self._skip)
        done = QPushButton("Save and start")
        done.setObjectName("primary")
        done.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(skip)
        row.addWidget(done)
        v.addLayout(row)
        for w in (self.dpi, self.sens):
            w.valueChanged.connect(self._update)
        self.game.currentTextChanged.connect(self._update)
        self._update()

    def _update(self, *_):
        cm = sens.cm_per_360(self.dpi.value(), self.sens.value(), sens.GAME_YAW[self.game.currentText()])
        self.calc.setText(f"{cm:.1f} cm per 360°  ·  eDPI {sens.edpi(self.dpi.value(), self.sens.value()):.0f}")
        if not raw_mouse().available:
            self.pointer.setText("Raw input is Windows-only. Set your system pointer speed to the default "
                                 "(6/11 on Windows) and turn off pointer acceleration for exact 3D aim.")
        elif self.raw.isChecked():
            self.pointer.setText("AIM.AI will read mouse counts sent to its own window, so Windows pointer "
                                 "speed and \"Enhance pointer precision\" don't affect training.")
        else:
            self.pointer.setText("Without raw input, set Windows pointer speed to 6/11 and turn OFF "
                                 "\"Enhance pointer precision\" for exact 3D aim.")

    def values(self) -> dict:
        return {"game_yaw": self.game.currentText(), "dpi": self.dpi.value(),
                "sensitivity": self.sens.value(), "fov": self.fov.value(),
                "raw_input": self.raw.isChecked() if self.raw.isEnabled() else True}

    def accept(self):
        self.config.data["mouse"].update(self.values())
        self.config.data.setdefault("ui", {})["setup_done"] = True
        self.config.save()
        super().accept()

    def _skip(self):
        self.warmup.setChecked(False)
        self.config.data.setdefault("ui", {})["setup_done"] = True  # don't nag on every start
        self.config.save()
        self.reject()


def run_first_time(window) -> None:
    """Show the wizard once; if asked, open the Aim Lab with a 30-second warm-up."""
    dlg = SetupWizard(window.ctx.config, window)
    ok = dlg.exec()
    if ok and dlg.warmup.isChecked():
        window.navigate("aim", select="w_grid")
        aim = window.pages["aim"]
        aim.playlist.setCurrentIndex(0)
        aim.duration.setValue(30)
        aim.start()
