from __future__ import annotations

from PySide6.QtWidgets import QMessageBox, QVBoxLayout, QWidget

from app.core.context import AppContext


class Page(QWidget):
    """Base page: holds the context and a `window` hook for navigation/notify."""

    title = ""

    def __init__(self, ctx: AppContext, window=None):
        super().__init__()
        self.ctx = ctx
        self.window_ = window
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(0, 0, 0, 0)

    def refresh(self) -> None:
        """Called each time the page is shown."""

    def notify(self, msg: str, kind: str | None = None) -> None:
        if self.window_:
            self.window_.notify(msg, kind)

    def go(self, page: str, **kw) -> None:
        if self.window_:
            self.window_.navigate(page, **kw)

    def error(self, msg: str) -> None:
        QMessageBox.warning(self, "AIM.AI", msg)

    def confirm(self, msg: str) -> bool:
        return QMessageBox.question(self, "AIM.AI", msg) == QMessageBox.Yes
