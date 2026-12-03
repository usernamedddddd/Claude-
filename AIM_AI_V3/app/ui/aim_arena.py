"""The in-app training arena. Draws targets and a custom crosshair and feeds
mouse input to the Qt-free AimSession. Input stays inside this window."""
from __future__ import annotations

import math

from PySide6.QtCore import QElapsedTimer, QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPixmap, QRadialGradient
from PySide6.QtWidgets import QWidget

from app.aim_engine.exercises import ExerciseSpec
from app.aim_engine.session import REACTION_TRIALS, AimSession

from .theme import T


def draw_crosshair(p: QPainter, c: QPointF, cfg: dict) -> None:
    color = QColor(cfg.get("color", "#00ffaa"))
    length, thick, gap = cfg.get("length", 6), cfg.get("thickness", 2), cfg.get("gap", 3)
    segs = [(gap, 0, gap + length, 0), (-gap, 0, -gap - length, 0),
            (0, gap, 0, gap + length), (0, -gap, 0, -gap - length)] if length else []
    for pen_w, col in ([(thick + 2, QColor(0, 0, 0, 200))] if cfg.get("outline") else []) + \
                      [(thick, color)]:
        p.setPen(QPen(col, pen_w, Qt.SolidLine, Qt.FlatCap))
        for x1, y1, x2, y2 in segs:
            p.drawLine(QPointF(c.x() + x1, c.y() + y1), QPointF(c.x() + x2, c.y() + y2))
        if cfg.get("dot"):
            p.setBrush(col)
            p.drawEllipse(c, max(1.0, pen_w / 2), max(1.0, pen_w / 2))


class AimArena(QWidget):
    finished = Signal(object)  # AimSession
    stats = Signal(str)
    key_action = Signal(str)   # start | toggle_fullscreen | exit_fullscreen

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self.setMinimumSize(320, 280)
        self.setFocusPolicy(Qt.StrongFocus)
        self.session: AimSession | None = None
        self.crosshair: dict = {}
        self.countdown_ms = 0
        self.clock = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self._frame)
        self.flash: list[tuple[QPointF, bool, float]] = []
        self.message = "Choose an exercise and press Start"

    # ---- control ----------------------------------------------------------
    def start(self, spec: ExerciseSpec, duration_s: int, crosshair: dict, seed: int | None = None):
        self.crosshair = crosshair
        self.session = AimSession(spec, self.width(), self.height(),
                                  duration_ms=duration_s * 1000, seed=seed)
        self.countdown_ms = 3000 if spec.kind != "reaction" else 0
        self.flash.clear()
        self.clock.start()
        self.setCursor(Qt.BlankCursor)
        self.setFocus()
        self.timer.start(8)

    def stop(self, emit: bool = True):
        self.timer.stop()
        self.unsetCursor()
        s, self.session = self.session, None
        if s and emit and s.events:
            s.finished = True
            self.finished.emit(s)
        self.message = "Session ended" if s else self.message
        self.update()

    def _elapsed(self) -> float:
        return self.clock.elapsed() - self.countdown_ms

    def _frame(self):
        s = self.session
        if not s:
            return
        t = self._elapsed()
        if t >= 0:
            s.tick(t)
            self.stats.emit(self._status())
        if s.finished:
            self.timer.stop()
            self.unsetCursor()
            self.session = None
            self.message = "Session complete"
            self.finished.emit(s)
        now = self.clock.elapsed()
        self.flash = [f for f in self.flash if now - f[2] < 250]
        self.update()

    def _status(self) -> str:
        s = self.session
        if not s:
            return ""
        hits = sum(e.hit for e in s.events)
        if s.spec.kind == "tracking":
            pct = 100 * s.on_target_ms / s.tracked_ms if s.tracked_ms else 0
            return f"On target {pct:4.1f}%   ·   {max(0, (s.duration_ms - s.now_ms) / 1000):4.1f}s"
        if s.spec.kind == "reaction":
            return f"Trial {s.trials}/{REACTION_TRIALS}"
        acc = 100 * hits / len(s.events) if s.events else 0
        return (f"Hits {hits}   ·   Accuracy {acc:4.1f}%   ·   "
                f"{max(0, (s.duration_ms - s.now_ms) / 1000):4.1f}s")

    # ---- input ------------------------------------------------------------
    def mouseMoveEvent(self, ev):
        if self.session:
            self.session.move(ev.position().x(), ev.position().y())
        self.update()

    def mousePressEvent(self, ev):
        s = self.session
        if not s or ev.button() != Qt.LeftButton or self._elapsed() < 0:
            return
        ev_ = s.click(ev.position().x(), ev.position().y())
        if ev_ is not None:
            self.flash.append((ev.position(), ev_.hit, self.clock.elapsed()))
        self.update()

    def keyPressEvent(self, ev):
        key = ev.key()
        if key == Qt.Key_Escape:
            if self.session:
                self.stop(emit=True)
            elif self.isWindow():
                self.key_action.emit("exit_fullscreen")
        elif key == Qt.Key_F11:
            if not self.session:
                self.key_action.emit("toggle_fullscreen")
        elif key in (Qt.Key_Space, Qt.Key_Return, Qt.Key_Enter) and not self.session:
            self.key_action.emit("start")
        else:
            super().keyPressEvent(ev)

    def resizeEvent(self, ev):
        s = self.session
        if s and self._elapsed() < 0 and not s.events:
            # still counting down: re-fit the run to the new size instead of ending it
            s.refit(self.width(), self.height())
        elif s:  # geometry changed mid-run: end cleanly instead of mis-scoring
            self.stop(emit=True)
        super().resizeEvent(ev)

    # ---- drawing ----------------------------------------------------------
    def _background(self, colour: str) -> QPixmap:
        """Static backdrop (fill, grid, frame), cached per size and colour: redrawing the
        grid every frame cost ~5 ms at 1080p."""
        key = (self.width(), self.height(), colour, self.devicePixelRatioF())
        if getattr(self, "_bg_key", None) != key:
            dpr = self.devicePixelRatioF()
            pix = QPixmap(int(self.width() * dpr), int(self.height() * dpr))
            pix.setDevicePixelRatio(dpr)
            pix.fill(QColor(colour))
            q = QPainter(pix)
            q.setPen(QPen(QColor(255, 255, 255, 10), 1))
            for x in range(0, self.width(), 40):
                q.drawLine(x, 0, x, self.height())
            for y in range(0, self.height(), 40):
                q.drawLine(0, y, self.width(), y)
            q.setRenderHint(QPainter.Antialiasing)
            q.setPen(QPen(QColor(T["accent_dim"]), 2))
            q.drawRect(QRectF(self.rect()).adjusted(1, 1, -1, -1))
            q.end()
            self._bg_pix, self._bg_key = pix, key
        return self._bg_pix

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s = self.session
        bg = "#08090b"
        if s and s.spec.kind == "reaction" and self._elapsed() >= 0:
            bg = "#0f5132" if s.reaction_state == "go" else "#3a0a12"
        p.drawPixmap(0, 0, self._background(bg))

        big = QFont(self.font())
        big.setPointSize(20)
        big.setBold(True)
        small = QFont(self.font())
        small.setPointSize(11)
        if not s:
            p.setPen(QColor(T["muted"]))
            p.setFont(big)
            p.drawText(self.rect().adjusted(20, 0, -20, 0), Qt.AlignCenter | Qt.TextWordWrap, self.message)
            p.setFont(small)
            hint = "Space: start   ·   Esc: leave full screen" if self.isWindow() else \
                "Space: start   ·   F11: full screen"
            p.drawText(self.rect().adjusted(0, 0, 0, -24), Qt.AlignHCenter | Qt.AlignBottom, hint)
            return
        p.setFont(small)
        p.setPen(QColor(T["text"]))
        p.drawText(self.rect().adjusted(16, 12, -16, 0), Qt.AlignLeft | Qt.AlignTop,
                   f"{s.spec.name}   ·   {self._status()}   ·   Esc: stop")
        el = self._elapsed()
        if el < 0:
            p.setPen(QColor(T["text"]))
            p.setFont(big)
            p.drawText(self.rect(), Qt.AlignCenter, str(math.ceil(-el / 1000)))
        elif s.spec.kind == "reaction":
            p.setPen(QColor(T["text"]))
            p.setFont(big)
            p.drawText(self.rect(), Qt.AlignCenter,
                       "CLICK!" if s.reaction_state == "go" else "Wait for green…")
        else:
            for t in s.targets:
                g = QRadialGradient(QPointF(t.x, t.y), t.r)
                g.setColorAt(0, QColor(T["accent_hi"]))
                g.setColorAt(0.75, QColor(T["accent"]))
                g.setColorAt(1, QColor(T["accent_dim"]))
                p.setPen(QPen(QColor(255, 255, 255, 90), 1))
                p.setBrush(g)
                p.drawEllipse(QPointF(t.x, t.y), t.r, t.r)
                if t.expires_ms:
                    left = max(0.0, (t.expires_ms - s.now_ms) / s.spec.lifetime_ms)
                    p.setPen(QPen(QColor(T["text"]), 2))
                    p.setBrush(Qt.NoBrush)
                    rr = t.r + 4
                    p.drawArc(QRectF(t.x - rr, t.y - rr, 2 * rr, 2 * rr), 90 * 16, int(360 * 16 * left))
        now = self.clock.elapsed()
        for pos, hit, at in self.flash:
            a = max(0, 255 - int((now - at)))
            col = QColor(T["good"] if hit else T["bad"])
            col.setAlpha(a)
            p.setPen(QPen(col, 2))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(pos, 6 + (now - at) / 20, 6 + (now - at) / 20)
        draw_crosshair(p, QPointF(*s.cursor), self.crosshair)
