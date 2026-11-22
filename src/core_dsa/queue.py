"""TQueue — instrumented FIFO queue for jobs and timeline storage."""

from __future__ import annotations

from collections import deque
from typing import Any, Generic, TypeVar

from .base import TracedStructure
from .emitter import TraceEmitter
from .errors import EmptyQueue

T = TypeVar("T")


class TQueue(TracedStructure, Generic[T]):
    """FIFO queue. Time O(1) enqueue/dequeue/peek. Space O(n)."""

    dsa_type = "Queue"

    def __init__(self, name: str, emitter: TraceEmitter) -> None:
        super().__init__(name, emitter)
        self._items: deque[T] = deque()

    def enqueue(self, item: T, *, evict_if_full: int | None = None) -> None:
        """Append to tail; optionally evict oldest to keep size <= cap. Time O(1)."""
        with self.lock:
            self._items.append(item)
            evicted = 0
            if evict_if_full is not None and evict_if_full >= 0:
                while len(self._items) > evict_if_full:
                    self._items.popleft()
                    evicted += 1
            self._op(
                "enqueue",
                "O(1)",
                "O(1)",
                "O(1)",
                "Append to tail of deque — constant time.",
                {"size": len(self._items), "evicted": evicted, "tail_preview": self._preview()},
            )

    def dequeue(self) -> T:
        """Remove and return head. Raises EmptyQueue. Time O(1)."""
        with self.lock:
            if not self._items:
                raise EmptyQueue(f"{self.name} is empty")
            item = self._items.popleft()
            self._op(
                "dequeue",
                "O(1)",
                "O(1)",
                "O(1)",
                "Remove from head of deque — constant time.",
                {"size": len(self._items), "head": _safe_repr(item)},
            )
            return item

    def peek(self) -> T:
        """Return head without removing. Raises EmptyQueue. Time O(1)."""
        with self.lock:
            if not self._items:
                raise EmptyQueue(f"{self.name} is empty")
            item = self._items[0]
            self._op(
                "peek",
                "O(1)",
                "O(1)",
                "O(1)",
                "Read head without removal.",
                {"size": len(self._items), "head": _safe_repr(item)},
            )
            return item

    def __len__(self) -> int:
        return len(self._items)

    def _preview(self, n: int = 10) -> list[Any]:
        return [_safe_repr(x) for x in list(self._items)[-n:]]

    def snapshot(self) -> dict[str, Any]:
        """Read-only state: size + tail preview (≤10)."""
        with self.lock:
            return {
                "type": self.dsa_type,
                "name": self.name,
                "size": len(self._items),
                "tail_preview": self._preview(10),
            }


def _safe_repr(value: Any) -> Any:
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, dict):
        return {str(k): _safe_repr(v) for k, v in list(value.items())[:10]}
    return repr(value)
