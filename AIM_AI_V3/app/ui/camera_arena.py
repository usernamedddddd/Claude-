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
from .rawinput import raw_mouse
from .theme import T


class CameraArena(QWidget):
    finished = Signal(object)   # CameraSession
    key_action = Signal(str)    # continue | low | high | abort | exit_fullscreen

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 280)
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
        self.sounds = None      # optional app.ui.sound.Sounds
        self.use_raw = True     # try Windows raw mouse input when starting
        self.raw_active = False
        self.marker = None      # (hit, at_ms) of the last shot, for the hit marker
        self._kills_seen = 0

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
        self.raw_active = False
        if self.use_raw:
            rm = raw_mouse()
            if rm.available and rm.register(int(self.window().winId())):
                rm.listener = self._raw_move
                self.raw_active = True
        self.timer.start(4)

    def _raw_move(self, dx: int, dy: int) -> None:
        """Raw mouse counts from Windows (already device units: no scaling needed)."""
        s = self.session
        if s and self.clock.elapsed() >= self.countdown_ms:
            s.look(dx, dy)

    def stop(self, emit: bool = False):
        self.timer.stop()
        if self.raw_active:
            raw_mouse().unregister()
            self.raw_active = False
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
        kills = getattr(s, "kills", 0)
        if s.__class__.__name__ == "WorldSession" and s.scenario.kind == "tracking" and kills > self._kills_seen:
            if self.sounds:
                self.sounds.play("kill")
            self.marker = (True, self.clock.elapsed())
        self._kills_seen = kills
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
        if not self.raw_active and self.clock.elapsed() >= self.countdown_ms:
            # Qt reports logical pixels; scale back to device pixels = mouse counts.
            dpr = self.devicePixelRatioF()
            s.look(delta.x() * dpr, delta.y() * dpr)
        QCursor.setPos(centre)

    def mousePressEvent(self, ev):
        s = self.session
        if s and ev.button() == Qt.LeftButton and self.clock.elapsed() >= self.countdown_ms:
            shot = s.click()
            if hasattr(s, "fire"):
                s.fire(True)
            if shot is not None:
                self.marker = (shot.hit, self.clock.elapsed())
                if self.sounds:
                    self.sounds.play("hit" if shot.hit else "miss")
            self.update()

    def mouseReleaseEvent(self, ev):
        if self.session and ev.button() == Qt.LeftButton and hasattr(self.session, "fire"):
            self.session.fire(False)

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

        scenario = getattr(s, "scenario", None)
        if scenario is not None:  # the wall the targets live on
            yr, pr = scenario.yaw_range + scenario.radius * 2, scenario.pitch_range + scenario.radius * 2
            corners = [s.project(y, pc, w, h) for y, pc in ((-yr, pr), (yr, pr), (yr, -pr), (-yr, -pr))]
            if all(corners):
                p.setPen(QPen(QColor(255, 255, 255, 30), 1))
                p.setBrush(QColor(255, 255, 255, 10))
                p.drawPolygon(QPolygonF([QPointF(*c) for c in corners]))
            if scenario.fixed_pitch is not None:  # the head line to keep your crosshair on
                a_ = s.project(-yr, scenario.fixed_pitch, w, h)
                b_ = s.project(yr, scenario.fixed_pitch, w, h)
                if a_ and b_:
                    p.setPen(QPen(QColor(T["info"]), 1, Qt.DashLine))
                    p.drawLine(QPointF(*a_), QPointF(*b_))

        el = self.clock.elapsed() - self.countdown_ms
        p.setFont(small)
        p.setPen(QColor(T["text"]))
        if hasattr(s, "hud"):
            status = s.hud()
        else:
            left = max(0.0, (s.duration_ms - s.now_ms) / 1000)
            status = f"hits {sum(e.hit for e in s.events)}   ·   {left:4.1f}s"
        p.drawText(QRectF(16, 12, w - 32, 24), Qt.AlignLeft, f"{self.title}   ·   {status}   ·   Esc: stop")
        if el < 0:
            p.setFont(big)
            p.drawText(self.rect(), Qt.AlignCenter, f"{self.title}\n{math.ceil(-el / 1000)}")
        else:
            targets = s.visible() if hasattr(s, "visible") else ([s.target] if s.target else [])
            f = (w / 2) / math.tan(math.radians(s.hfov) / 2)
            on_screen = False
            for t in targets:
                pos = s.project(t.yaw, t.pitch, w, h)
                r = f * math.tan(math.radians(t.radius))
                if not (pos and -r <= pos[0] <= w + r and -r <= pos[1] <= h + r):
                    continue
                on_screen = True
                if scenario is not None and scenario.kind == "flash":  # bright orb + fuse ring
                    g = QRadialGradient(QPointF(*pos), r * 1.6)
                    g.setColorAt(0, QColor("#ffffff"))
                    g.setColorAt(0.5, QColor("#fff3a0"))
                    g.setColorAt(1, QColor(255, 240, 160, 0))
                    p.setPen(Qt.NoPen)
                    p.setBrush(g)
                    p.drawEllipse(QPointF(*pos), r * 1.6, r * 1.6)
                    if t.expires_ms:
                        left = max(0.0, (t.expires_ms - s.now_ms) / scenario.lifetime_ms)
                        p.setPen(QPen(QColor("#fff3a0"), 2))
                        p.setBrush(Qt.NoBrush)
                        rr = r * 2.2
                        p.drawArc(QRectF(pos[0] - rr, pos[1] - rr, 2 * rr, 2 * rr), 90 * 16, int(360 * 16 * left))
                    continue
                g = QRadialGradient(QPointF(pos[0] - r * 0.3, pos[1] - r * 0.3), r * 1.3)
                g.setColorAt(0, QColor(T["accent_hi"]))
                g.setColorAt(0.7, QColor(T["accent"]))
                g.setColorAt(1, QColor(T["accent_dim"]))
                p.setPen(QPen(QColor(255, 255, 255, 110), 1))
                p.setBrush(g)
                p.drawEllipse(QPointF(*pos), r, r)
                if scenario is not None and scenario.hp_ms:  # health bar
                    frac = max(0.0, getattr(t, "hp_left", 0) / scenario.hp_ms)
                    bw = max(24.0, r * 2.2)
                    bar = QRectF(pos[0] - bw / 2, pos[1] - r - 10, bw, 4)
                    p.setPen(Qt.NoPen)
                    p.setBrush(QColor(0, 0, 0, 160))
                    p.drawRect(bar)
                    p.setBrush(QColor(T["good"]))
                    p.drawRect(QRectF(bar.left(), bar.top(), bw * frac, 4))
            if targets and not on_screen and not (scenario is not None and scenario.kind == "flash"):  # arrow at the edge pointing toward the nearest target
                t = min(targets, key=lambda t: abs((t.yaw - s.view_yaw + 180) % 360 - 180))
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
        if getattr(s, "flashed_until", 0) > s.now_ms:  # flashed: white-out that fades
            alpha = int(255 * min(1.0, (s.flashed_until - s.now_ms) / 500))
            p.fillRect(self.rect(), QColor(255, 255, 255, alpha))
        c = QPointF(w / 2, h / 2)
        tracking_hit = scenario is not None and scenario.kind == "tracking" and s.firing and s._aimed()[0]
        if self.marker or tracking_hit:  # hit marker: an X around the crosshair
            hit, at = self.marker or (True, self.clock.elapsed())
            age = self.clock.elapsed() - at
            if tracking_hit or age < 160:
                col = QColor(T["good"] if hit else T["bad"])
                p.setPen(QPen(col, 2))
                for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    p.drawLine(c + QPointF(dx * 7, dy * 7), c + QPointF(dx * 13, dy * 13))
        draw_crosshair(p, c, self.crosshair)
