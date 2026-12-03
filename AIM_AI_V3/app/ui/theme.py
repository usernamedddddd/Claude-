"""Futuristic command-center theme: near-black graphite surfaces, crimson accents.

Palette from the AIM.AI V3 UI handoff. Older token names (bg, panel, surface2,
accent…) are kept as aliases so every existing widget keeps working.
"""
from __future__ import annotations

from app.core import paths

T = {
    # handoff palette
    "app_bg": "#0B0D11",
    "sidebar_bg": "#08090C",
    "card": "#11141A",          # handoff "panel": main cards
    "surface": "#171B22",       # raised cards and inputs
    "surface_hover": "#202630",
    "border": "#292F39",
    "crimson": "#E0193A",
    "crimson_bright": "#FF3355",
    "crimson_dim": "#50101D",
    "text": "#F1F3F6",
    "muted": "#929AA6",
    "success": "#2BD47D",
    "warning": "#F5A524",
    "danger": "#FF4D4D",
    "info": "#4DA3FF",
    # wells: lists, tables, editors and drawing areas sit slightly below the card
    "well": "#0D1015",
}
T.update(  # aliases used across the code base
    bg=T["app_bg"], panel=T["well"], surface2=T["surface_hover"], accent=T["crimson"],
    accent_hi=T["crimson_bright"], accent_dim=T["crimson_dim"], good=T["success"],
    warn=T["warning"], bad=T["danger"],
)

ROLE_COLORS = {"Duelist": "#FF4D6D", "Controller": "#9B7BFF", "Initiator": "#33C3FF",
               "Sentinel": "#2BD47D"}

RADIUS = 12          # cards
RADIUS_SM = 7        # inputs, buttons
SPACE = 16           # grid gap


def _icon(name: str) -> str:
    return (paths.assets_dir() / "icons" / name).as_posix()


QSS = f"""
* {{ font-family: "Segoe UI", "Inter", "Noto Sans", sans-serif; font-size: 13px; color: {T['text']}; }}
QMainWindow, QWidget#root {{ background: {T['app_bg']}; }}

/* ---- shell ------------------------------------------------------------ */
QWidget#sidebar {{ background: {T['sidebar_bg']}; border-right: 1px solid {T['border']}; }}
QLabel#brand {{ font-size: 22px; font-weight: 800; letter-spacing: 3px; color: {T['text']}; padding: 20px 18px 0 20px; }}
QLabel#brandSub {{ color: {T['crimson']}; font-size: 10px; font-weight: 700; letter-spacing: 4px; padding: 2px 20px 14px 20px; }}
QLabel#navGroup {{ color: #5d6570; font-size: 10px; font-weight: 700; letter-spacing: 2px; padding: 14px 20px 4px 20px; }}
QPushButton#nav {{ text-align: left; padding: 9px 18px 9px 17px; margin: 1px 10px; border: none;
    border-left: 3px solid transparent; border-radius: 6px; background: transparent; color: {T['muted']}; }}
QPushButton#nav:hover {{ color: {T['text']}; background: {T['card']}; }}
QPushButton#nav:checked {{ color: #ffffff; font-weight: 600; border-left: 3px solid {T['crimson']};
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2a0d14, stop:1 {T['card']}); }}
QLabel#sideFooter {{ color: #5d6570; font-size: 10px; font-weight: 700; letter-spacing: 1px; padding: 0 18px; }}
QLabel#sideFooterSub {{ color: {T['muted']}; font-size: 11px; padding: 2px 18px 0 18px; }}
QWidget#header {{ background: {T['app_bg']}; border-bottom: 1px solid {T['border']}; }}
QLabel#headerTitle {{ font-size: 24px; font-weight: 700; }}
QLabel#headerSub {{ color: {T['muted']}; }}
QLabel#chip {{ background: {T['card']}; border: 1px solid {T['border']}; color: {T['muted']};
    border-radius: 10px; padding: 3px 10px; font-size: 11px; font-weight: 600; }}
QLabel#chipOk {{ background: #0c2219; border: 1px solid #154a31; color: {T['success']};
    border-radius: 10px; padding: 3px 10px; font-size: 11px; font-weight: 600; }}
QStatusBar {{ background: {T['sidebar_bg']}; color: {T['muted']}; border-top: 1px solid {T['border']}; min-height: 26px; }}
QStatusBar::item {{ border: none; }}
QLabel#toast {{ border-radius: 9px; padding: 2px 10px; font-weight: 600; font-size: 12px; }}

/* ---- text --------------------------------------------------------------- */
QLabel#h1 {{ font-size: 24px; font-weight: 700; }}
QLabel#h2 {{ font-size: 15px; font-weight: 600; }}
QLabel#muted {{ color: {T['muted']}; }}
QLabel#kpiValue {{ font-size: 26px; font-weight: 700; }}
QLabel#kpiLabel {{ color: {T['muted']}; font-size: 11px; font-weight: 600; letter-spacing: 1.5px; }}
QLabel#badge {{ background: {T['crimson_dim']}; color: {T['crimson_bright']}; border-radius: 9px; padding: 3px 10px; font-size: 11px; font-weight: 700; }}
QLabel#badgeOk {{ background: #0c2219; color: {T['success']}; border-radius: 9px; padding: 3px 10px; font-size: 11px; font-weight: 700; }}
QLabel#badgeWarn {{ background: #33240a; color: {T['warning']}; border-radius: 9px; padding: 3px 10px; font-size: 11px; font-weight: 700; }}
QLabel#empty {{ color: {T['muted']}; background: transparent; padding: 24px; }}

/* ---- cards -------------------------------------------------------------- */
QFrame#card {{ background: {T['card']}; border: 1px solid {T['border']}; border-radius: {RADIUS}px; }}
QFrame#card:hover {{ border: 1px solid #353c48; }}
QFrame#kpi {{ background: {T['card']}; border: 1px solid {T['border']}; border-top: 2px solid {T['crimson']};
    border-radius: {RADIUS}px; }}

/* ---- buttons ------------------------------------------------------------ */
QPushButton {{ background: {T['surface']}; border: 1px solid {T['border']}; border-radius: {RADIUS_SM}px; padding: 7px 14px; }}
QPushButton:hover {{ background: {T['surface_hover']}; border-color: #3a4250; }}
QPushButton:pressed {{ background: {T['crimson_dim']}; border-color: {T['crimson']}; }}
QPushButton:focus {{ border-color: {T['crimson_bright']}; }}
QPushButton:disabled {{ color: #5d6570; background: {T['card']}; border-color: {T['border']}; }}
QPushButton:checked {{ background: {T['crimson_dim']}; border-color: {T['crimson']}; color: #ffffff; }}
QPushButton#primary {{ background: {T['crimson']}; border: 1px solid {T['crimson']}; font-weight: 600; color: white; }}
QPushButton#primary:hover {{ background: {T['crimson_bright']}; border-color: {T['crimson_bright']}; }}
QPushButton#primary:pressed {{ background: #b3122d; }}
QPushButton#primary:disabled {{ background: {T['crimson_dim']}; border-color: {T['crimson_dim']}; color: #9a6b74; }}
QPushButton#danger {{ color: {T['danger']}; }}
QPushButton#danger:hover {{ background: #2a1013; border-color: {T['danger']}; }}

/* ---- inputs ------------------------------------------------------------- */
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox, QComboBox, QTextBrowser {{
    background: {T['surface']}; border: 1px solid {T['border']}; border-radius: {RADIUS_SM}px; padding: 6px 8px;
    selection-background-color: {T['crimson']}; selection-color: white; }}
QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QComboBox:hover {{ border-color: #3a4250; }}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
    border: 1px solid {T['crimson_bright']}; }}
QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled, QComboBox:disabled {{ color: #5d6570; background: {T['card']}; }}
QTextBrowser {{ background: {T['well']}; }}
QComboBox {{ padding-right: 26px; }}
QComboBox::drop-down {{ border: none; width: 24px; subcontrol-position: center right; }}
QComboBox::down-arrow {{ image: url({_icon('chevron-down.svg')}); width: 12px; height: 12px; }}
QComboBox QAbstractItemView {{ background: {T['surface']}; border: 1px solid {T['border']}; padding: 4px;
    selection-background-color: {T['crimson_dim']}; outline: none; }}
QSpinBox, QDoubleSpinBox {{ padding-right: 22px; }}
QSpinBox::up-button, QDoubleSpinBox::up-button {{ subcontrol-position: top right; width: 20px; border: none; background: transparent; }}
QSpinBox::down-button, QDoubleSpinBox::down-button {{ subcontrol-position: bottom right; width: 20px; border: none; background: transparent; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url({_icon('chevron-up.svg')}); width: 10px; height: 10px; }}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url({_icon('chevron-down.svg')}); width: 10px; height: 10px; }}
QCheckBox {{ spacing: 8px; }}
QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid #3a4250; background: {T['surface']}; border-radius: 4px; }}
QCheckBox::indicator:hover {{ border-color: {T['crimson_bright']}; }}
QCheckBox::indicator:checked {{ background: {T['crimson']}; border-color: {T['crimson']}; image: url({_icon('check.svg')}); }}
QSlider::groove:horizontal {{ height: 4px; background: {T['border']}; border-radius: 2px; }}
QSlider::sub-page:horizontal {{ background: {T['crimson']}; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: {T['text']}; border: 3px solid {T['crimson']}; width: 10px; height: 10px; margin: -6px 0; border-radius: 8px; }}
QSlider::handle:horizontal:hover {{ border-color: {T['crimson_bright']}; }}

/* ---- lists, tables, tabs ------------------------------------------------ */
QListWidget, QTableWidget, QTreeWidget {{ background: {T['well']}; border: 1px solid {T['border']}; border-radius: 9px;
    alternate-background-color: #12151b; gridline-color: {T['border']}; outline: none; }}
QListWidget::item {{ padding: 8px 10px; border-radius: 6px; margin: 1px 4px; }}
QListWidget::item:hover {{ background: {T['surface_hover']}; }}
QListWidget::item:selected, QTableWidget::item:selected {{ background: {T['crimson_dim']}; color: #ffffff; }}
QTableWidget::item {{ padding: 4px; }}
QHeaderView::section {{ background: {T['card']}; color: {T['muted']}; border: none; border-bottom: 1px solid {T['border']};
    padding: 7px 6px; font-size: 11px; font-weight: 700; letter-spacing: 0.5px; }}
QTableCornerButton::section {{ background: {T['card']}; border: none; }}
QTabWidget::pane {{ border: 1px solid {T['border']}; border-radius: 10px; top: -1px; background: {T['card']}; }}
QTabBar::tab {{ background: transparent; color: {T['muted']}; padding: 9px 13px; border-bottom: 2px solid transparent; font-weight: 600; }}
QTabBar::tab:selected {{ color: {T['text']}; border-bottom: 2px solid {T['crimson']}; }}
QTabBar QToolButton {{ background: {T['surface']}; border: 1px solid {T['border']}; border-radius: 5px; margin: 2px 1px; }}
QTabBar QToolButton:hover {{ border-color: {T['crimson_bright']}; }}
QTabBar::scroller {{ width: 44px; }}
QTabBar::tab:hover:!selected {{ color: {T['text']}; border-bottom: 2px solid #3a4250; }}

/* ---- misc --------------------------------------------------------------- */
QScrollArea {{ border: none; background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #2a303a; border-radius: 4px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {T['crimson_dim']}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: #2a303a; border-radius: 4px; min-width: 30px; }}
QProgressBar {{ background: {T['well']}; border: 1px solid {T['border']}; border-radius: 5px; height: 12px;
    text-align: center; font-size: 10px; font-weight: 600; }}
QProgressBar::chunk {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7a1022, stop:1 {T['crimson']}); border-radius: 4px; }}
QToolTip {{ background: {T['surface_hover']}; color: {T['text']}; border: 1px solid {T['border']}; padding: 5px; }}
QSplitter::handle {{ background: transparent; width: 8px; }}
QMessageBox, QDialog, QInputDialog {{ background: {T['card']}; }}
QMenu {{ background: {T['surface']}; border: 1px solid {T['border']}; padding: 4px; }}
QMenu::item:selected {{ background: {T['crimson_dim']}; }}
"""
