"""Worker threads consuming TQueues — delegates to pipeline module."""

from __future__ import annotations

import logging
import threading

logger = logging.getLogger(__name__)

_stop = threading.Event()


def start_workers() -> None:
    """Start ingest/fanout/index/trending workers."""
    from src.server.workers.pipeline import start_workers as _start

    _stop.clear()
    from src.server.state import state

    state._stop = False
    _start()


def stop_workers() -> None:
    from src.server.workers.pipeline import stop_workers as _stop_pipeline

    _stop.set()
    from src.server.state import state

    state.stop_workers()
    _stop_pipeline()


def stop_event() -> threading.Event:
    return _stop
