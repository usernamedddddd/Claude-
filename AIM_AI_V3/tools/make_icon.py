"""Draw the AIM.AI icon (crimson crosshair ring on a graphite tile) and write
assets/aimai.png and assets/aimai.ico (16–256 px). Needs Pillow for the .ico step.

Usage: python tools/make_icon.py
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPen, QRadialGradient  # noqa: E402


def draw(size: int = 256) -> QImage:
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    s = size
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#11141A"))
    p.drawRoundedRect(QRectF(s * 0.04, s * 0.04, s * 0.92, s * 0.92), s * 0.2, s * 0.2)
    c = QPointF(s / 2, s / 2)
    glow = QRadialGradient(c, s * 0.42)
    glow.setColorAt(0, QColor(224, 25, 58, 90))
    glow.setColorAt(1, QColor(224, 25, 58, 0))
    p.setBrush(glow)
    p.drawEllipse(c, s * 0.42, s * 0.42)
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor("#E0193A"), s * 0.075))
    p.drawEllipse(c, s * 0.27, s * 0.27)
    pen = QPen(QColor("#F1F3F6"), s * 0.06, Qt.SolidLine, Qt.RoundCap)
    p.setPen(pen)
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        p.drawLine(c + QPointF(dx * s * 0.12, dy * s * 0.12), c + QPointF(dx * s * 0.36, dy * s * 0.36))
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#FF3355"))
    p.drawEllipse(c, s * 0.045, s * 0.045)
    p.end()
    return img


def main() -> None:
    QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    assets = ROOT / "assets"
    png = assets / "aimai.png"
    draw(256).save(str(png))
    try:
        from PIL import Image
    except ImportError:
        print("Pillow not installed: wrote", png, "only")
        return
    Image.open(png).save(assets / "aimai.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                                                      (64, 64), (128, 128), (256, 256)])
    print("wrote", png, "and", assets / "aimai.ico")


if __name__ == "__main__":
    main()
