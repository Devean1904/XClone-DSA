"""Worker threads consuming TQueues (Phases 3–5). Runtime hooks for lifespan."""

from __future__ import annotations

import logging
import threading

logger = logging.getLogger(__name__)

_threads: list[threading.Thread] = []
_stop = threading.Event()


def start_workers() -> None:
    """Start ingest/fanout/index/trending workers (no-op until Phase 3 fills handlers)."""
    from src.server.state import state

    _stop.clear()
    state._stop = False
    # Workers are started by pipeline module when jobs exist; placeholder keeps API stable.
    logger.info("worker runtime ready")


def stop_workers() -> None:
    _stop.set()
    from src.server.state import state

    state.stop_workers()
    for t in _threads:
        t.join(timeout=1.0)
    _threads.clear()


def stop_event() -> threading.Event:
    return _stop
