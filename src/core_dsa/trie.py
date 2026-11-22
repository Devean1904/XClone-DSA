"""Trie — instrumented prefix tree for search and autocomplete."""

from __future__ import annotations

from typing import Any

from .base import TracedStructure
from .emitter import TraceEmitter

POSTING_CAP = 1000


class _Node:
    __slots__ = ("children", "posting", "is_end")

    def __init__(self) -> None:
        self.children: dict[str, _Node] = {}
        self.posting: list[int] = []
        self.is_end: bool = False


class Trie(TracedStructure):
    """Prefix tree with tweet-id posting lists. Time O(len) insert/search/prefix."""

    dsa_type = "Trie"

    def __init__(self, name: str, emitter: TraceEmitter, posting_cap: int = POSTING_CAP) -> None:
        super().__init__(name, emitter)
        self._root = _Node()
        self._posting_cap = posting_cap
        self._word_count = 0

    @staticmethod
    def _fold(word: str) -> str:
        return word.casefold()

    def insert(self, word: str, payload_id: int) -> None:
        """Insert word and append payload_id to its posting list (deduped, capped). Time O(len)."""
        key = self._fold(word)
        if not key:
            return
        with self.lock:
            node = self._root
            for ch in key:
                if ch not in node.children:
                    node.children[ch] = _Node()
                node = node.children[ch]
            was_end = node.is_end
            node.is_end = True
            if payload_id not in node.posting:
                node.posting.append(payload_id)
                if len(node.posting) > self._posting_cap:
                    del node.posting[0 : len(node.posting) - self._posting_cap]
            if not was_end:
                self._word_count += 1
            self._op(
                "insert",
                "O(len)",
                "O(len)",
                "O(len)",
                "Walk/create path of length len(word); append posting.",
                {"word": key, "payload_id": payload_id, "word_count": self._word_count},
            )

    def search(self, word: str) -> bool:
        """True if exact word present. Time O(len)."""
        key = self._fold(word)
        with self.lock:
            node = self._walk(key)
            found = bool(node and node.is_end)
            self._op(
                "search",
                "O(len)",
                "O(len)",
                "O(len)",
                "Walk path of length len(word); check is_end.",
                {"word": key, "found": found},
            )
            return found

    def prefix_search(self, prefix: str, limit: int = 10) -> list[str]:
        """Return up to `limit` words starting with prefix (DFS, sorted). Time O(len + results)."""
        key = self._fold(prefix)
        with self.lock:
            node = self._walk(key)
            results: list[str] = []
            if node is not None:
                self._collect(node, key, results, limit)
            results.sort()
            self._op(
                "prefix_search",
                "O(len)",
                "O(len + out)",
                "O(N)",
                "Walk to prefix node then DFS collect completions.",
                {"prefix": key, "count": len(results), "limit": limit},
            )
            return results

    def postings(self, prefix: str) -> list[int]:
        """Return posting list for exact word `prefix`. Time O(len)."""
        key = self._fold(prefix)
        with self.lock:
            node = self._walk(key)
            ids = list(node.posting) if node is not None and node.is_end else []
            self._op(
                "postings",
                "O(1)",
                "O(1)",
                "O(1)",
                "Return stored posting list at node.",
                {"prefix": key, "count": len(ids)},
            )
            return ids

    def snapshot(self, max_depth: int = 6) -> dict[str, Any]:
        """Read-only tree view truncated to max_depth for GUI safety."""
        with self.lock:
            return {
                "type": self.dsa_type,
                "name": self.name,
                "word_count": self._word_count,
                "tree": self._node_state(self._root, "", 0, max_depth),
            }

    def _walk(self, key: str) -> _Node | None:
        node = self._root
        for ch in key:
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def _collect(self, node: _Node, prefix: str, out: list[str], limit: int) -> None:
        if len(out) >= limit:
            return
        if node.is_end:
            out.append(prefix)
            if len(out) >= limit:
                return
        for ch in sorted(node.children):
            if len(out) >= limit:
                return
            self._collect(node.children[ch], prefix + ch, out, limit)

    def _node_state(self, node: _Node, prefix: str, depth: int, max_depth: int) -> dict[str, Any]:
        state: dict[str, Any] = {
            "c": prefix[-1:] if prefix else "",
            "end": node.is_end,
            "n": len(node.posting),
        }
        if depth < max_depth and node.children:
            state["kids"] = [
                self._node_state(node.children[ch], prefix + ch, depth + 1, max_depth)
                for ch in sorted(node.children)[:20]
            ]
        elif node.children:
            state["kids_truncated"] = True
        return state
