"""Ring buffer + ≤20 FPS throttle scheduler for Tracer redraws (FR-065)."""

from __future__ import annotations

import threading
import time
from collections import deque
from typing import Any, Callable

RING_CAP = 1000
MIN_FRAME_MS = 50  # 20 FPS


class RingBuffer:
    """Bounded FIFO of trace events (cap 1000). Thread-safe."""

    def __init__(self, cap: int = RING_CAP) -> None:
        self._items: deque[dict[str, Any]] = deque(maxlen=cap)
        self._lock = threading.Lock()

    def push(self, event: dict[str, Any]) -> None:
        with self._lock:
            self._items.append(event)

    def snapshot(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._items)

    def clear(self) -> None:
        with self._lock:
            self._items.clear()

    def __len__(self) -> int:
        with self._lock:
            return len(self._items)


class ThrottleScheduler:
    """Coalesce redraw requests so UI paints at most once per MIN_FRAME_MS (TC-TRACE-005)."""

    def __init__(self, now: Callable[[], float] = time.monotonic) -> None:
        self._now = now
        self._lock = threading.Lock()
        self._pending: Callable[[], None] | None = None
        self._last_run = 0.0
        self._timer: threading.Timer | None = None

    def submit(self, fn: Callable[[], None]) -> None:
        """Schedule fn; if a frame was recent, coalesce into one later call."""
        with self._lock:
            self._pending = fn
            elapsed_ms = (self._now() - self._last_run) * 1000.0
            delay_s = max(0.0, (MIN_FRAME_MS - elapsed_ms) / 1000.0)
            if self._timer is not None:
                self._timer.cancel()
            self._timer = threading.Timer(delay_s, self._fire)
            self._timer.daemon = True
            self._timer.start()

    def _fire(self) -> None:
        with self._lock:
            fn = self._pending
            self._pending = None
            self._last_run = self._now()
            self._timer = None
        if fn is not None:
            try:
                fn()
            except Exception:
                pass

    def cancel(self) -> None:
        with self._lock:
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None
            self._pending = None
