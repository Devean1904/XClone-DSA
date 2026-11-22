"""TStack — instrumented LIFO stack for history and request frames."""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from .base import TracedStructure
from .emitter import TraceEmitter
from .errors import EmptyStack

T = TypeVar("T")


class TStack(TracedStructure, Generic[T]):
    """LIFO stack. Time O(1) push/pop/peek. Space O(n)."""

    dsa_type = "Stack"

    def __init__(self, name: str, emitter: TraceEmitter) -> None:
        super().__init__(name, emitter)
        self._items: list[T] = []

    def push(self, item: T) -> None:
        """Push onto top. Time O(1)."""
        with self.lock:
            self._items.append(item)
            self._op(
                "push",
                "O(1)",
                "O(1)",
                "O(1)",
                "Append to top of list — constant time.",
                {"size": len(self._items), "top_preview": _safe_repr(item)},
            )

    def pop(self) -> T:
        """Remove and return top. Raises EmptyStack. Time O(1)."""
        with self.lock:
            if not self._items:
                raise EmptyStack(f"{self.name} is empty")
            item = self._items.pop()
            self._op(
                "pop",
                "O(1)",
                "O(1)",
                "O(1)",
                "Remove from top of list — constant time.",
                {"size": len(self._items), "top_preview": _safe_repr(self._items[-1]) if self._items else None},
            )
            return item

    def peek(self) -> T:
        """Return top without removing. Raises EmptyStack. Time O(1)."""
        with self.lock:
            if not self._items:
                raise EmptyStack(f"{self.name} is empty")
            item = self._items[-1]
            self._op(
                "peek",
                "O(1)",
                "O(1)",
                "O(1)",
                "Read top without removal.",
                {"size": len(self._items), "top_preview": _safe_repr(item)},
            )
            return item

    def __len__(self) -> int:
        return len(self._items)

    def snapshot(self) -> dict[str, Any]:
        """Read-only state: size + top preview."""
        with self.lock:
            return {
                "type": self.dsa_type,
                "name": self.name,
                "size": len(self._items),
                "top_preview": _safe_repr(self._items[-1]) if self._items else None,
            }


def _safe_repr(value: Any) -> Any:
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return repr(value)
