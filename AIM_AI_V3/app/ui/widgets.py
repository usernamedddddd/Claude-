"""Shared UI building blocks: cards, KPI tiles, charts, heatmaps, annotation canvas."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QEvent, QObject, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QInputDialog, QLabel, QScrollArea,
                               QSizePolicy, QVBoxLayout, QWidget)

from .theme import T

pg.setConfigOptions(antialias=True, background=T["card"], foreground=T["muted"])


def label(text: str = "", obj: str | None = None, wrap: bool = False) -> QLabel:
    lb = QLabel(text)
    if obj:
        lb.setObjectName(obj)
    lb.setWordWrap(wrap)
    if wrap:
        lb.setTextInteractionFlags(Qt.TextSelectableByMouse)
    return lb


class Card(QFrame):
    def __init__(self, title: str | None = None, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(16, 14, 16, 14)
        self.lay.setSpacing(10)
        if title:
            self.lay.addWidget(label(title, "h2"))

    def add(self, w):
        if isinstance(w, QWidget):
            self.lay.addWidget(w)
        else:
            self.lay.addLayout(w)
        return w


class Kpi(Card):
    def __init__(self, caption: str, value: str = "—", sub: str = ""):
        super().__init__()
        self.setObjectName("kpi")  # card with a crimson top edge
        self.lay.setSpacing(2)
        self.cap = label(caption.upper(), "kpiLabel")
        self.val = label(value, "kpiValue")
        self.sub = label(sub, "muted")
        for w in (self.cap, self.val, self.sub):
            self.lay.addWidget(w)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set(self, value: str, sub: str = "", color: str | None = None):
        self.val.setText(value)
        self.sub.setText(sub)
        self.val.setStyleSheet(f"color: {color};" if color else "")


def page(title: str = "", subtitle: str = "") -> tuple[QWidget, QVBoxLayout]:
    """Scrollable page body. The title and context line live in the shell header
    (each Page's `title` and `subtitle`), so they are not repeated here."""
    outer = QScrollArea()
    outer.setWidgetResizable(True)
    inner = QWidget()
    inner.setObjectName("root")
    lay = QVBoxLayout(inner)
    lay.setContentsMargins(24, 20, 24, 24)
    lay.setSpacing(16)
    outer.setWidget(inner)
    return outer, lay


class EmptyHint(QLabel):
    """Centered helper text shown over a list or table while it has no rows."""

    def __init__(self, view, text: str):
        super().__init__(text, view.viewport())
        self.setObjectName("empty")
        self.setAlignment(Qt.AlignCenter)
        self.setWordWrap(True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.view = view
        view.viewport().installEventFilter(self)
        self._fit()

    def _fit(self):
        self.setGeometry(self.view.viewport().rect())

    def eventFilter(self, obj: QObject, ev: QEvent) -> bool:
        if ev.type() == QEvent.Resize:
            self._fit()
        return False

    def sync(self, count: int, text: str | None = None) -> None:
        if text is not None:
            self.setText(text)
        self.setVisible(count == 0)
        self._fit()


def vscroll(widget: QWidget, width: int) -> QScrollArea:
    """Fixed-width column that scrolls vertically when the window is short."""
    sc = QScrollArea()
    sc.setWidget(widget)
    sc.setWidgetResizable(True)
    sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    sc.setFixedWidth(width + 12)
    widget.setFixedWidth(width)
    return sc


def hbox(*widgets, spacing: int = 10) -> QHBoxLayout:
    h = QHBoxLayout()
    h.setSpacing(spacing)
    for w in widgets:
        if w is None:
            h.addStretch(1)
        elif isinstance(w, QWidget):
            h.addWidget(w)
        else:
            h.addLayout(w)
    return h


def line_chart(title: str = "", y_label: str = "") -> pg.PlotWidget:
    pw = pg.PlotWidget()
    pw.setMinimumHeight(220)
    pw.showGrid(x=False, y=True, alpha=0.15)
    pw.setMenuEnabled(False)
    pw.getPlotItem().hideButtons()
    if title:
        pw.setTitle(title, color=T["text"], size="10pt")
    if y_label:
        pw.setLabel("left", y_label)
    for ax in ("left", "bottom"):
        pw.getAxis(ax).setPen(pg.mkPen(T["border"]))
        pw.getAxis(ax).setTextPen(pg.mkPen(T["muted"]))
    return pw


def plot_series(pw: pg.PlotWidget, labels: list[str], values: list[float],
                color: str = T["accent"]) -> None:
    pw.clear()
    for ax in ("left", "bottom"):  # empty charts get no meaningless 0..1 axes
        pw.showAxis(ax, bool(values))
    if not values:
        txt = pg.TextItem("No data yet — train to fill this chart", color=T["muted"], anchor=(0.5, 0.5))
        pw.addItem(txt)
        txt.setPos(0.5, 0.5)
        pw.setXRange(0, 1)
        pw.setYRange(0, 1)
        return
    xs = np.arange(len(values))
    fill = QColor(color)
    fill.setAlpha(40)
    pw.plot(xs, values, pen=pg.mkPen(color, width=2.5), symbol="o", symbolSize=6,
            symbolBrush=color, symbolPen=None, fillLevel=min(values), brush=fill)
    ticks = [(i, l[5:] if len(l) >= 10 else l) for i, l in enumerate(labels)]
    step = max(1, len(ticks) // 8)
    pw.getAxis("bottom").setTicks([ticks[::step]])
    pw.enableAutoRange()


class Heatmap(pg.GraphicsLayoutWidget):
    """Click-offset heatmap: centre = target centre, ring = target edge."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(260, 260)
        self.view = self.addViewBox(lockAspect=True)
        self.view.setMouseEnabled(False, False)
        self.img = pg.ImageItem()
        self.view.addItem(self.img)
        cmap = pg.ColorMap([0, 0.35, 1.0], [QColor(T["surface"]), QColor(T["accent_dim"]),
                                             QColor(T["accent_hi"])])
        self.img.setLookupTable(cmap.getLookupTable(nPts=256))
        self.ring = None

    def set_data(self, hist: np.ndarray, extent: float = 3.0):
        self.img.setImage(hist, autoLevels=False, levels=(0, max(1.0, float(hist.max()))))
        self.img.setRect(QRectF(-extent, -extent, 2 * extent, 2 * extent))
        if self.ring is None:
            self.ring = pg.QtWidgets.QGraphicsEllipseItem(-1, -1, 2, 2)
            self.ring.setPen(QPen(QColor(T["text"]), 0))
            self.view.addItem(self.ring)
        self.view.invertY(True)
        self.view.setRange(QRectF(-extent, -extent, 2 * extent, 2 * extent), padding=0)


KIND_COLORS = {"note": T["text"], "smoke": "#a0a8b8", "flash": "#ffe066", "molly": "#ff8040",
               "recon": T["info"], "player": T["accent"], "trap": T["good"], "danger": T["bad"]}


class AnnotationCanvas(QWidget):
    """Shows a user-supplied minimap image (or a neutral grid) and pins at
    normalised positions. Left-click adds a pin, right-click on a pin removes it.
    No bundled map geometry is used."""

    added = Signal(float, float, str, str)   # x, y, label, kind
    removed = Signal(int)                    # index in pins

    def __init__(self, parent=None):
        super().__init__(parent)
        self.pins: list[dict] = []
        self.pix: QPixmap | None = None
        self.kind = "note"
        self.title = ""
        self.setMinimumSize(300, 300)
        self.setCursor(Qt.CrossCursor)

    def set_image(self, path: str | None):
        self.pix = QPixmap(path) if path and Path(path).is_file() else None
        if self.pix is not None and self.pix.isNull():
            self.pix = None
        self.update()

    def set_pins(self, pins: list[dict]):
        self.pins = list(pins)
        self.update()

    def _area(self) -> QRectF:
        side = min(self.width(), self.height()) - 8
        return QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self._area()
        p.fillRect(self.rect(), QColor(T["panel"]))
        if self.pix:
            p.drawPixmap(r.toRect(), self.pix)
        else:
            p.setPen(QPen(QColor(T["border"]), 1))
            for i in range(11):
                x = r.left() + r.width() * i / 10
                y = r.top() + r.height() * i / 10
                p.drawLine(QPointF(x, r.top()), QPointF(x, r.bottom()))
                p.drawLine(QPointF(r.left(), y), QPointF(r.right(), y))
            p.setPen(QColor(T["muted"]))
            p.drawText(r, Qt.AlignCenter | Qt.TextWordWrap,
                       f"{self.title}\nLoad your own minimap image to annotate on it.\n"
                       "Left-click to add a pin. Right-click a pin to remove it.")
        p.setPen(QPen(QColor(T["accent"]), 1.5))
        p.setBrush(Qt.NoBrush)
        p.drawRect(r)
        f = QFont(p.font())
        f.setPointSize(9)
        f.setBold(True)
        p.setFont(f)
        for pin in self.pins:
            pt = QPointF(r.left() + pin["x"] * r.width(), r.top() + pin["y"] * r.height())
            col = QColor(KIND_COLORS.get(pin.get("kind", "note"), T["text"]))
            p.setPen(QPen(QColor("black"), 1.5))
            p.setBrush(QBrush(col))
            p.drawEllipse(pt, 7, 7)
            p.setPen(QColor("black"))
            p.drawText(pt + QPointF(11, 5), pin["label"])
            p.setPen(col)
            p.drawText(pt + QPointF(10, 4), pin["label"])

    def _pin_at(self, pos) -> int | None:
        r = self._area()
        for i, pin in enumerate(self.pins):
            pt = QPointF(r.left() + pin["x"] * r.width(), r.top() + pin["y"] * r.height())
            if (pt - QPointF(pos)).manhattanLength() < 14:
                return i
        return None

    def mousePressEvent(self, ev):
        r = self._area()
        pos = ev.position()
        if ev.button() == Qt.RightButton:
            idx = self._pin_at(pos)
            if idx is not None:
                self.removed.emit(idx)
            return
        if ev.button() != Qt.LeftButton or not r.contains(pos):
            return
        text, ok = QInputDialog.getText(self, "Add annotation", f"Label ({self.kind}):")
        if ok and text.strip():
            x = (pos.x() - r.left()) / r.width()
            y = (pos.y() - r.top()) / r.height()
            self.added.emit(round(x, 4), round(y, 4), text.strip(), self.kind)


def _find_slot(lay, w):
    """(layout, index) of the layout that directly holds `w`, searching nested layouts."""
    if lay is None:
        return None, -1
    idx = lay.indexOf(w)
    if idx >= 0:
        return lay, idx
    for i in range(lay.count()):
        child = lay.itemAt(i).layout()
        if child is not None:
            found = _find_slot(child, w)
            if found[0] is not None:
                return found
    return None, -1


class Fullscreen:
    """Moves a widget out of its layout into its own full-screen window and back."""

    def __init__(self, widget: QWidget, stretch: int = 1):
        self.w = widget
        self.stretch = stretch
        self._slot = None

    @property
    def active(self) -> bool:
        return self._slot is not None

    def enter(self) -> None:
        if self.active:
            return
        parent = self.w.parentWidget()
        lay, idx = _find_slot(parent.layout(), self.w)
        if lay is None:
            raise RuntimeError("widget is not in a layout")
        screen = self.w.screen().geometry()
        self._slot = (parent, lay, idx)
        lay.removeWidget(self.w)
        self.w.setParent(None)
        self.w.setWindowTitle("AIM.AI")
        self.w.setGeometry(screen)  # explicit, so it also fills the screen without a window manager
        self.w.showFullScreen()
        self.w.activateWindow()
        self.w.setFocus()

    def exit(self) -> None:
        if not self.active:
            return
        parent, lay, idx = self._slot
        self._slot = None
        self.w.showNormal()
        self.w.setParent(parent)
        lay.insertWidget(idx, self.w, self.stretch)
        self.w.show()
        self.w.setFocus()

    def toggle(self) -> None:
        self.exit() if self.active else self.enter()
