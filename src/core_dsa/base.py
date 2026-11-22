"""TracedStructure — base class for every instrumented DSA structure."""

from __future__ import annotations

import threading
from abc import ABC, abstractmethod
from typing import Any

from .emitter import TraceEmitter, TraceEvent, get_trace_id, new_trace_id

# Tiny per-op code hints shown in the Tracer code pane.
_CODE_SNIPPETS: dict[str, str] = {
    "enqueue": "self._items.append(item)          # tail",
    "dequeue": "item = self._items.popleft()      # head",
    "peek": "return self._items[0]",
    "push": "self._items.append(item)          # top",
    "pop": "item = self._items.pop()           # top",
    "insert": "node.children[ch] = Node()",
    "search": "return node.is_end",
    "prefix_search": "walk(prefix); collect(limit)",
    "postings": "return node.posting",
    "upsert": "insert_or_update(key, score); rebalance()",
    "top_k": "inorder_desc(limit=k)",
    "get": "walk(key)",
    "height": "return node.height",
    "add_vertex": "self._out[u] = set()",
    "add_edge": "self._out[u].add(v); self._in[v].add(u)",
    "remove_edge": "self._out[u].discard(v); self._in[v].discard(u)",
    "neighbors": "return list(self._out[u])",
    "in_neighbors": "return list(self._in[u])",
    "degree": "return len(self._out[u])",
    "bfs_depth": "layer-by-layer walk up to max_depth",
    "common_neighbors": "return out[a] & out[b]",
    "rotate": "rotate subtree; fix heights",
    "snapshot": "return copy of state",
}


class TracedStructure(ABC):
    """Base for instrumented structures. Every public op calls `_op` once after success."""

    dsa_type: str = "Unknown"

    def __init__(self, name: str, emitter: TraceEmitter) -> None:
        self.name = name
        self.emitter = emitter
        self.lock = threading.RLock()

    def _op(
        self,
        op: str,
        best: str,
        avg: str,
        worst: str,
        why: str,
        state: dict[str, Any],
        *,
        interaction: str = "",
        endpoint: str = "",
        block_id: str = "",
    ) -> None:
        """Emit one trace event for a completed public operation."""
        event = TraceEvent(
            trace_id=get_trace_id() or new_trace_id(),
            interaction=interaction or f"{self.dsa_type}.{op}",
            endpoint=endpoint,
            block_id=block_id or f"{self.name}.{op}",
            code_snippet=_CODE_SNIPPETS.get(op, f"# {self.dsa_type}.{op}"),
            dsa={
                "type": self.dsa_type,
                "op": op,
                "best": best,
                "avg": avg,
                "worst": worst,
                "why": why,
            },
            state=state,
        )
        self.emitter.emit(event)

    @abstractmethod
    def snapshot(self) -> dict[str, Any]:
        """Read-only, JSON-serializable view of current state."""
        raise NotImplementedError
