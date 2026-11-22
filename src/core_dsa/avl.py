"""AVLTree — self-balancing BST for scored trending topics."""

from __future__ import annotations

from typing import Any

from .base import TracedStructure
from .emitter import TraceEmitter


class _Node:
    __slots__ = ("key", "score", "height", "left", "right")

    def __init__(self, key: str, score: float) -> None:
        self.key = key
        self.score = score
        self.height = 1
        self.left: _Node | None = None
        self.right: _Node | None = None


class AVLTree(TracedStructure):
    """AVL tree keyed by topic string, valued by numeric score. Time O(log n) upsert."""

    dsa_type = "AVL"

    def __init__(self, name: str, emitter: TraceEmitter) -> None:
        super().__init__(name, emitter)
        self._root: _Node | None = None
        self._size = 0
        self._last_rotations: list[str] = []

    def upsert(self, key: str, score: float) -> None:
        """Insert or update key's score, rebalancing. Time O(log n)."""
        if not key:
            raise ValueError("key must be non-empty")
        with self.lock:
            self._last_rotations = []
            before = self._get_node(key)
            self._root = self._insert(self._root, key, score)
            if before is None:
                self._size += 1
            rotations = list(self._last_rotations)
            self._op(
                "upsert",
                "O(log n)",
                "O(log n)",
                "O(log n)",
                "BST insert/update then rebalance along path.",
                {
                    "key": key,
                    "score": score,
                    "size": self._size,
                    "rotations": rotations,
                },
            )

    def get(self, key: str) -> float | None:
        """Return score for key or None. Time O(log n)."""
        with self.lock:
            node = self._get_node(key)
            score = node.score if node else None
            self._op(
                "get",
                "O(log n)",
                "O(log n)",
                "O(log n)",
                "BST walk comparing keys.",
                {"key": key, "score": score},
            )
            return score

    def top_k(self, k: int) -> list[tuple[str, float]]:
        """Return up to k (key, score) pairs sorted score-desc. Time O(n + n log n)."""
        if k <= 0:
            return []
        with self.lock:
            pairs: list[tuple[str, float]] = []
            self._inorder_collect(self._root, pairs)
            pairs.sort(key=lambda p: p[1], reverse=True)
            pairs = pairs[:k]
            self._op(
                "top_k",
                "O(log n + k)",
                "O(n log n)",
                "O(n log n)",
                "Collect in-order then sort by score descending; take k.",
                {"k": k, "count": len(pairs)},
            )
            return pairs

    def height(self) -> int:
        """Return tree height (0 if empty). Time O(1)."""
        with self.lock:
            h = self._h(self._root)
            self._op(
                "height",
                "O(1)",
                "O(1)",
                "O(1)",
                "Read cached height at root.",
                {"height": h, "size": self._size},
            )
            return h

    def __len__(self) -> int:
        return self._size

    def snapshot(self) -> dict[str, Any]:
        """Read-only structural view (truncated breadth for GUI)."""
        with self.lock:
            return {
                "type": self.dsa_type,
                "name": self.name,
                "size": self._size,
                "height": self._h(self._root),
                "root": self._node_state(self._root, 0),
            }

    # --- internals ---

    def _h(self, node: _Node | None) -> int:
        return node.height if node else 0

    def _bf(self, node: _Node) -> int:
        return self._h(node.left) - self._h(node.right)

    def _update(self, node: _Node) -> None:
        node.height = 1 + max(self._h(node.left), self._h(node.right))

    def _rotate_right(self, y: _Node) -> _Node:
        x = y.left
        assert x is not None
        t2 = x.right
        x.right = y
        y.left = t2
        self._update(y)
        self._update(x)
        self._last_rotations.append("RR")
        self._emit_rotate("RR", y.key)
        return x

    def _rotate_left(self, x: _Node) -> _Node:
        y = x.right
        assert y is not None
        t2 = y.left
        y.left = x
        x.right = t2
        self._update(x)
        self._update(y)
        self._last_rotations.append("LL")
        self._emit_rotate("LL", x.key)
        return y

    def _emit_rotate(self, rotation: str, pivot_key: str) -> None:
        self._op(
            "rotate",
            "O(1)",
            "O(1)",
            "O(1)",
            f"AVL {rotation} rotation to restore balance factor ∈ {{-1,0,1}}.",
            {"rotation": rotation, "pivot": pivot_key},
        )

    def _insert(self, node: _Node | None, key: str, score: float) -> _Node:
        if node is None:
            return _Node(key, score)
        if key < node.key:
            node.left = self._insert(node.left, key, score)
        elif key > node.key:
            node.right = self._insert(node.right, key, score)
        else:
            node.score = score
            return node
        self._update(node)
        balance = self._bf(node)
        if balance > 1:
            assert node.left is not None
            if key < node.left.key:
                return self._rotate_right(node)
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        if balance < -1:
            assert node.right is not None
            if key > node.right.key:
                return self._rotate_left(node)
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)
        return node

    def _get_node(self, key: str) -> _Node | None:
        node = self._root
        while node is not None:
            if key < node.key:
                node = node.left
            elif key > node.key:
                node = node.right
            else:
                return node
        return None

    def _inorder_collect(self, node: _Node | None, out: list[tuple[str, float]]) -> None:
        if node is None:
            return
        self._inorder_collect(node.left, out)
        out.append((node.key, node.score))
        self._inorder_collect(node.right, out)

    def _node_state(self, node: _Node | None, depth: int) -> dict[str, Any] | None:
        if node is None or depth > 8:
            return None
        return {
            "key": node.key,
            "score": node.score,
            "height": node.height,
            "bf": self._bf(node),
            "left": self._node_state(node.left, depth + 1),
            "right": self._node_state(node.right, depth + 1),
        }
