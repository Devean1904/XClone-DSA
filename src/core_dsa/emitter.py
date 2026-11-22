"""TraceEvent and TraceEmitter — single funnel for all DSA trace events."""

from __future__ import annotations

import contextvars
import json
import logging
import threading
import time
import uuid
from dataclasses import dataclass, field, asdict
from typing import Any, Callable

logger = logging.getLogger(__name__)

RING_CAP = 1000

_current_trace: contextvars.ContextVar[str] = contextvars.ContextVar(
    "xclone_trace_id", default=""
)


def get_trace_id() -> str:
    """Return the active request/interaction trace id (may be empty)."""
    return _current_trace.get()


def set_trace_id(trace_id: str) -> contextvars.Token:
    """Bind a trace id to the current context; returns a reset token."""
    return _current_trace.set(trace_id)


def reset_trace_id(token: contextvars.Token) -> None:
    """Restore the previous trace id binding."""
    _current_trace.reset(token)


def new_trace_id() -> str:
    """Generate a fresh uuid4 trace id."""
    return str(uuid.uuid4())


@dataclass
class TraceEvent:
    """Schema-v1 trace event pushed to the Tracer over WebSocket."""

    trace_id: str = ""
    ts: float = 0.0
    interaction: str = ""
    endpoint: str = ""
    block_id: str = ""
    code_snippet: str = ""
    dsa: dict[str, Any] = field(default_factory=dict)
    state: dict[str, Any] = field(default_factory=dict)
    schema: int = 1

    def to_dict(self) -> dict[str, Any]:
        """JSON-serializable dict matching API_DOCUMENTATION TraceEvent schema."""
        return asdict(self)

    def to_json(self) -> str:
        """Serialize to JSON string."""
        return json.dumps(self.to_dict(), default=str)


class TraceEmitter:
    """Thread-safe ring buffer + optional WebSocket fan-out. Never raises to caller."""

    def __init__(self, ring_cap: int = RING_CAP) -> None:
        self._ring: list[TraceEvent] = []
        self._cap = ring_cap
        self._lock = threading.Lock()
        self._sender: Callable[[dict[str, Any]], None] | None = None

    def set_websocket_sender(self, fn: Callable[[dict[str, Any]], None] | None) -> None:
        """Register a callable that receives event dicts (server wires WS here)."""
        with self._lock:
            self._sender = fn

    def emit(self, event: TraceEvent) -> None:
        """Append to ring and fan out. Never raises to caller."""
        try:
            if not event.ts:
                event.ts = time.time()
            if not event.trace_id:
                event.trace_id = get_trace_id() or new_trace_id()
            with self._lock:
                self._ring.append(event)
                if len(self._ring) > self._cap:
                    overflow = len(self._ring) - self._cap
                    del self._ring[:overflow]
                sender = self._sender
            if sender is not None:
                sender(event.to_dict())
        except Exception:
            logger.exception("TraceEmitter.emit failed")

    def ring(self) -> list[TraceEvent]:
        """Return a snapshot copy of the current ring buffer."""
        with self._lock:
            return list(self._ring)

    def clear(self) -> None:
        """Drop all buffered events (tests / restarts)."""
        with self._lock:
            self._ring.clear()

    def __len__(self) -> int:
        with self._lock:
            return len(self._ring)
