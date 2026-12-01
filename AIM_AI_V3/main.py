"""AIM.AI V3 entry point."""
from __future__ import annotations

import logging
import sys
import traceback
from logging.handlers import RotatingFileHandler


def _setup_logging() -> None:
    from app.core import paths

    handler = RotatingFileHandler(paths.user_dir() / "logs" / "aimai.log", maxBytes=1_000_000,
                                  backupCount=3, encoding="utf-8")
    logging.basicConfig(level=logging.INFO, handlers=[handler, logging.StreamHandler()],
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def main() -> int:
    _setup_logging()
    from PySide6.QtWidgets import QApplication, QMessageBox

    from app.core.context import AppContext
    from app.ui.main_window import MainWindow
    from app.ui.theme import QSS

    app = QApplication(sys.argv)
    app.setApplicationName("AIM.AI V3")
    app.setOrganizationName("AIM.AI")
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)

    def excepthook(etype, value, tb):
        logging.error("unhandled: %s", "".join(traceback.format_exception(etype, value, tb)))
        QMessageBox.critical(None, "AIM.AI", f"Unexpected error: {value}\nDetails are in the log file.")

    sys.excepthook = excepthook
    try:
        ctx = AppContext.create()
    except Exception as exc:
        logging.exception("startup failed")
        QMessageBox.critical(None, "AIM.AI", f"AIM.AI could not start:\n{exc}")
        return 1
    win = MainWindow(ctx)
    win.show()
    if ctx.db.recovered_from:
        QMessageBox.warning(win, "AIM.AI", "Your database could not be read, so AIM.AI started with a "
                            f"fresh one.\n\nThe damaged file was kept here:\n{ctx.db.recovered_from}\n\n"
                            f"Backups (if any) are in:\n{ctx.db.path.parent / 'backups'}\n"
                            "To restore a backup, close AIM.AI and copy it over aimai.sqlite3. A JSON "
                            "export can be loaded with Settings → Import.")
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
