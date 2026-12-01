"""Dark charcoal / crimson theme tokens and the application stylesheet."""
from __future__ import annotations

T = {
    "bg": "#0e0f12",
    "panel": "#060607",
    "surface": "#16181c",
    "surface2": "#1d2025",
    "border": "#262930",
    "accent": "#e0193a",
    "accent_hi": "#ff3355",
    "accent_dim": "#5a0d1a",
    "text": "#eceef2",
    "muted": "#8b9099",
    "good": "#2bd47d",
    "warn": "#f5a524",
    "bad": "#ff4d4d",
    "info": "#4da3ff",
}

ROLE_COLORS = {"Duelist": "#ff4d6d", "Controller": "#9b7bff", "Initiator": "#33c3ff",
               "Sentinel": "#2bd47d"}

QSS = f"""
* {{ font-family: "Segoe UI", "Inter", "Noto Sans", sans-serif; font-size: 13px; color: {T['text']}; }}
QMainWindow, QWidget#root {{ background: {T['bg']}; }}
QWidget#sidebar {{ background: {T['panel']}; border-right: 1px solid {T['border']}; }}
QLabel#brand {{ font-size: 22px; font-weight: 800; letter-spacing: 3px; color: {T['text']}; padding: 18px 16px 2px 18px; }}
QLabel#brandSub {{ color: {T['accent']}; font-size: 10px; letter-spacing: 4px; padding: 0 18px 16px 18px; }}
QPushButton#nav {{ text-align: left; padding: 10px 18px; border: none; border-left: 3px solid transparent;
    background: transparent; color: {T['muted']}; font-size: 13px; }}
QPushButton#nav:hover {{ color: {T['text']}; background: {T['surface']}; }}
QPushButton#nav:checked {{ color: {T['text']}; background: {T['surface']}; border-left: 3px solid {T['accent']}; font-weight: 600; }}
QLabel#h1 {{ font-size: 24px; font-weight: 700; }}
QLabel#h2 {{ font-size: 15px; font-weight: 600; }}
QLabel#muted {{ color: {T['muted']}; }}
QLabel#kpiValue {{ font-size: 26px; font-weight: 700; }}
QLabel#kpiLabel {{ color: {T['muted']}; font-size: 11px; letter-spacing: 1px; }}
QLabel#badge {{ background: {T['accent_dim']}; color: {T['accent_hi']}; border-radius: 8px; padding: 2px 8px; font-size: 11px; font-weight: 600; }}
QLabel#badgeOk {{ background: #0f3324; color: {T['good']}; border-radius: 8px; padding: 2px 8px; font-size: 11px; font-weight: 600; }}
QLabel#badgeWarn {{ background: #3a2a06; color: {T['warn']}; border-radius: 8px; padding: 2px 8px; font-size: 11px; font-weight: 600; }}
QFrame#card {{ background: {T['surface']}; border: 1px solid {T['border']}; border-radius: 10px; }}
QFrame#card:hover {{ border: 1px solid #343842; }}
QPushButton {{ background: {T['surface2']}; border: 1px solid {T['border']}; border-radius: 6px; padding: 7px 14px; }}
QPushButton:hover {{ border-color: {T['accent']}; }}
QPushButton:pressed {{ background: {T['accent_dim']}; }}
QPushButton:disabled {{ color: {T['muted']}; border-color: {T['border']}; }}
QPushButton#primary {{ background: {T['accent']}; border: 1px solid {T['accent']}; font-weight: 600; color: white; }}
QPushButton#primary:hover {{ background: {T['accent_hi']}; }}
QPushButton#primary:disabled {{ background: {T['accent_dim']}; border-color: {T['accent_dim']}; color: {T['muted']}; }}
QPushButton#danger {{ color: {T['bad']}; }}
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
    background: {T['panel']}; border: 1px solid {T['border']}; border-radius: 6px; padding: 6px 8px;
    selection-background-color: {T['accent']}; }}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QComboBox:focus {{ border-color: {T['accent']}; }}
QComboBox QAbstractItemView {{ background: {T['surface']}; border: 1px solid {T['border']}; selection-background-color: {T['accent_dim']}; }}
QComboBox::drop-down {{ border: none; width: 20px; }}
QListWidget, QTableWidget, QTreeWidget {{ background: {T['panel']}; border: 1px solid {T['border']}; border-radius: 8px;
    alternate-background-color: {T['surface']}; gridline-color: {T['border']}; outline: none; }}
QListWidget::item {{ padding: 8px; border-radius: 4px; }}
QListWidget::item:selected, QTableWidget::item:selected {{ background: {T['accent_dim']}; color: white; }}
QListWidget::item:hover {{ background: {T['surface2']}; }}
QHeaderView::section {{ background: {T['surface']}; color: {T['muted']}; border: none; border-bottom: 1px solid {T['border']};
    padding: 6px; font-size: 11px; font-weight: 600; }}
QTabWidget::pane {{ border: 1px solid {T['border']}; border-radius: 8px; top: -1px; background: {T['surface']}; }}
QTabBar::tab {{ background: transparent; color: {T['muted']}; padding: 8px 16px; border-bottom: 2px solid transparent; }}
QTabBar::tab:selected {{ color: {T['text']}; border-bottom: 2px solid {T['accent']}; }}
QTabBar::tab:hover {{ color: {T['text']}; }}
QScrollArea {{ border: none; background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 0; }}
QScrollBar::handle:vertical {{ background: #2c3038; border-radius: 5px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {T['accent_dim']}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; }}
QScrollBar::handle:horizontal {{ background: #2c3038; border-radius: 5px; min-width: 30px; }}
QProgressBar {{ background: {T['panel']}; border: 1px solid {T['border']}; border-radius: 5px; height: 10px; text-align: center; font-size: 10px; }}
QProgressBar::chunk {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {T['accent_dim']}, stop:1 {T['accent']}); border-radius: 4px; }}
QCheckBox::indicator, QRadioButton::indicator {{ width: 16px; height: 16px; border: 1px solid {T['border']}; background: {T['panel']}; border-radius: 4px; }}
QCheckBox::indicator:checked {{ background: {T['accent']}; border-color: {T['accent']}; }}
QSlider::groove:horizontal {{ height: 4px; background: {T['border']}; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: {T['accent']}; width: 14px; margin: -6px 0; border-radius: 7px; }}
QSlider::sub-page:horizontal {{ background: {T['accent']}; border-radius: 2px; }}
QToolTip {{ background: {T['surface2']}; border: 1px solid {T['border']}; padding: 4px; }}
QStatusBar {{ background: {T['panel']}; color: {T['muted']}; border-top: 1px solid {T['border']}; }}
QSplitter::handle {{ background: {T['border']}; }}
QMessageBox, QDialog {{ background: {T['surface']}; }}
"""
