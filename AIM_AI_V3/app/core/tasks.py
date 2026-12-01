"""Run slow work (model calls, analytics, hardware probes) off the UI thread."""
from __future__ import annotations

import logging
import traceback
from typing import Any, Callable

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal

log = logging.getLogger(__name__)


EXPECTED = (ValueError, OSError, RuntimeError)  # LLMError and VisionUnavailable are RuntimeErrors


class _Signals(QObject):
    done = Signal(object)
    failed = Signal(str)


class _Job(QRunnable):
    def __init__(self, fn: Callable[[], Any]):
        super().__init__()
        self.fn = fn
        self.signals = _Signals()

    def run(self) -> None:
        try:
            result = self.fn()
        except EXPECTED as exc:  # user-facing problems (missing model, bad file): message only
            log.warning("background task: %s", exc)
            self.signals.failed.emit(str(exc))
        except Exception as exc:  # report every other failure to the UI, never crash it
            log.error("background task failed: %s", traceback.format_exc())
            self.signals.failed.emit(f"{type(exc).__name__}: {exc}")
        else:
            self.signals.done.emit(result)


_live: set[_Job] = set()


def run_async(fn: Callable[[], Any], on_done: Callable[[Any], None] | None = None,
              on_error: Callable[[str], None] | None = None) -> None:
    job = _Job(fn)
    job.setAutoDelete(False)
    _live.add(job)

    def finish(*_):
        _live.discard(job)

    if on_done:
        job.signals.done.connect(on_done)
    if on_error:
        job.signals.failed.connect(on_error)
    job.signals.done.connect(finish)
    job.signals.failed.connect(finish)
    QThreadPool.globalInstance().start(job)
