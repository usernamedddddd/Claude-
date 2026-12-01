"""First-person test arena for the Sens Finder.

Reads relative mouse motion by re-centring the cursor inside this window after
every move (the same technique browsers use for pointer lock). Only this
window's own mouse events are used; nothing outside AIM.AI is touched. For one
pixel to equal one mouse count, Windows pointer speed must be 6/11 with
"Enhance pointer precision" off.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QElapsedTimer, QPoint, QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QCursor, QFont, QLinearGradient, QPainter, QPen, QPolygonF, QRadialGradient
from PySide6.QtWidgets import QWidget

from app.aim_engine.camera import CameraSession

from .aim_arena import draw_crosshair
from .theme import T


class CameraArena(QWidget):
    finished = Signal(object)   # CameraSession
    key_action = Signal(str)    # continue | low | high | abort | exit_fullscreen

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(480, 320)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.session: CameraSession | None = None
        self.crosshair: dict = {}
        self.countdown_ms = 0
        self.title = ""
        self.message = "Set up the finder and press Start"
        self.clock = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self._frame)

    # ---- control ----------------------------------------------------------
    def start(self, session: CameraSession, crosshair: dict, title: str = "", countdown_ms: int = 1500):
        self.session = session
        self.crosshair = crosshair
        self.title = title
        self.countdown_ms = countdown_ms
        self.clock.start()
        self.setCursor(Qt.BlankCursor)
        self.setFocus()
        self.grabMouse()
        self._recentre()
        self.timer.start(4)

    def stop(self, emit: bool = False):
        self.timer.stop()
        if QWidget.mouseGrabber() is self:
            self.releaseMouse()
        self.unsetCursor()
        s, self.session = self.session, None
        if s and emit:
            s.finished = True
            self.finished.emit(s)
        self.update()

    def _centre_global(self) -> QPoint:
        return self.mapToGlobal(self.rect().center())

    def _recentre(self):
        QCursor.setPos(self._centre_global())

    def _frame(self):
        s = self.session
        if not s:
            return
        t = self.clock.elapsed() - self.countdown_ms
        if t >= 0:
            s.tick(t)
        if s.finished:
            self.stop(emit=False)
            self.finished.emit(s)
            return
        self.update()

    # ---- input ------------------------------------------------------------
    def mouseMoveEvent(self, ev):
        s = self.session
        if not s:
            return
        centre = self._centre_global()
        delta = QCursor.pos() - centre
        if delta.isNull():  # the move event caused by our own re-centring
            return
        if self.clock.elapsed() >= self.countdown_ms:
            # Qt reports logical pixels; scale back to device pixels = mouse counts.
            dpr = self.devicePixelRatioF()
            s.look(delta.x() * dpr, delta.y() * dpr)
        QCursor.setPos(centre)

    def mousePressEvent(self, ev):
        if self.session and ev.button() == Qt.LeftButton and self.clock.elapsed() >= self.countdown_ms:
            self.session.click()
            self.update()

    def keyPressEvent(self, ev):
        key = ev.key()
        if key == Qt.Key_Escape:
            self.key_action.emit("abort" if self.session else "exit_fullscreen")
        elif self.session:
            return
        elif key in (Qt.Key_Space, Qt.Key_Return, Qt.Key_Enter):
            self.key_action.emit("continue")
        elif key == Qt.Key_L:
            self.key_action.emit("low")
        elif key == Qt.Key_H:
            self.key_action.emit("high")
        else:
            super().keyPressEvent(ev)

    def resizeEvent(self, ev):
        if self.session:
            self._recentre()
        super().resizeEvent(ev)

    # ---- drawing ----------------------------------------------------------
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        s = self.session
        big = QFont(self.font())
        big.setPointSize(18)
        big.setBold(True)
        small = QFont(self.font())
        small.setPointSize(11)
        if not s:
            p.fillRect(self.rect(), QColor("#08090b"))
            p.setPen(QPen(QColor(T["accent_dim"]), 2))
            p.drawRect(self.rect().adjusted(1, 1, -1, -1))
            p.setPen(QColor(T["text"]))
            p.setFont(big)
            p.drawText(self.rect().adjusted(40, 0, -40, 0), Qt.AlignCenter | Qt.TextWordWrap, self.message)
            return

        # sky / floor split by the horizon, which moves with pitch
        horizon = s.project(s.view_yaw, 0, w, h)
        hy = horizon[1] if horizon else (h if s.view_pitch > 0 else 0)
        sky = QLinearGradient(0, 0, 0, max(1.0, hy))
        sky.setColorAt(0, QColor("#0b0d12"))
        sky.setColorAt(1, QColor("#1a1d26"))
        p.fillRect(QRectF(0, 0, w, max(0.0, hy)), sky)
        p.fillRect(QRectF(0, hy, w, h - hy), QColor("#121316"))
        # world-fixed poles every 10° of yaw so turning is visible
        p.setPen(QPen(QColor(255, 255, 255, 22), 1))
        first = math.floor((s.view_yaw - s.hfov) / 10) * 10
        for yaw in range(int(first), int(s.view_yaw + s.hfov) + 10, 10):
            top = s.project(yaw, 25, w, h)
            bot = s.project(yaw, -25, w, h)
            if top and bot:
                p.drawLine(QPointF(*top), QPointF(*bot))
        p.setPen(QPen(QColor(T["accent_dim"]), 1))
        p.drawLine(QPointF(0, hy), QPointF(w, hy))

        el = self.clock.elapsed() - self.countdown_ms
        p.setFont(small)
        p.setPen(QColor(T["text"]))
        left = max(0.0, (s.duration_ms - s.now_ms) / 1000)
        hits = sum(e.hit for e in s.events)
        p.drawText(QRectF(16, 12, w - 32, 24), Qt.AlignLeft, f"{self.title}   ·   hits {hits}   ·   {left:4.1f}s   ·   Esc: abort")
        if el < 0:
            p.setFont(big)
            p.drawText(self.rect(), Qt.AlignCenter, f"{self.title}\n{math.ceil(-el / 1000)}")
        elif s.target:
            t = s.target
            pos = s.project(t.yaw, t.pitch, w, h)
            r = s.radius_px(w)
            if pos and 0 <= pos[0] <= w and 0 <= pos[1] <= h:
                g = QRadialGradient(QPointF(*pos), r)
                g.setColorAt(0, QColor(T["accent_hi"]))
                g.setColorAt(0.8, QColor(T["accent"]))
                g.setColorAt(1, QColor(T["accent_dim"]))
                p.setPen(QPen(QColor(255, 255, 255, 110), 1))
                p.setBrush(g)
                p.drawEllipse(QPointF(*pos), r, r)
            else:  # off-screen: arrow at the edge pointing toward it
                dyaw = (t.yaw - s.view_yaw + 180) % 360 - 180
                dpitch = t.pitch - s.view_pitch
                ang = math.atan2(-dpitch, dyaw)
                cx, cy = w / 2, h / 2
                ex = cx + math.cos(ang) * (w / 2 - 40)
                ey = cy + math.sin(ang) * (h / 2 - 40)
                tip = QPointF(ex, ey)
                back = QPointF(ex - 18 * math.cos(ang), ey - 18 * math.sin(ang))
                side = QPointF(-math.sin(ang) * 9, math.cos(ang) * 9)
                p.setBrush(QColor(T["accent"]))
                p.setPen(Qt.NoPen)
                p.drawPolygon(QPolygonF([tip, back + side, back - side]))
        draw_crosshair(p, QPointF(w / 2, h / 2), self.crosshair)
