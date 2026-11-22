"""Graph — instrumented directed follow graph with BFS helpers."""

from __future__ import annotations

from collections import deque
from typing import Any, Iterable

from .base import TracedStructure
from .emitter import TraceEmitter

SNAPSHOT_NODE_CAP = 30


class Graph(TracedStructure):
    """Directed graph (out = following, in = followers). Edge ops O(1)."""

    dsa_type = "Graph"

    def __init__(self, name: str, emitter: TraceEmitter) -> None:
        super().__init__(name, emitter)
        self._out: dict[int, set[int]] = {}
        self._in: dict[int, set[int]] = {}

    def add_vertex(self, u: int) -> None:
        """Ensure vertex u exists. Time O(1)."""
        with self.lock:
            created = u not in self._out
            if created:
                self._out[u] = set()
                self._in[u] = set()
            self._op(
                "add_vertex",
                "O(1)",
                "O(1)",
                "O(1)",
                "Allocate adjacency sets if missing.",
                {"vertex": u, "created": created},
            )

    def add_edge(self, u: int, v: int) -> None:
        """Add directed edge u→v in both adjacency maps. Raises ValueError on self-loop. Time O(1)."""
        if u == v:
            raise ValueError("self-loop not allowed")
        with self.lock:
            self._ensure(u)
            self._ensure(v)
            existed = v in self._out[u]
            self._out[u].add(v)
            self._in[v].add(u)
            self._op(
                "add_edge",
                "O(1)",
                "O(1)",
                "O(1)",
                "Set insert into out[u] and in[v].",
                {"from": u, "to": v, "existed": existed},
            )

    def remove_edge(self, u: int, v: int) -> None:
        """Remove directed edge u→v from both maps. Time O(1)."""
        with self.lock:
            removed = False
            if u in self._out and v in self._out[u]:
                self._out[u].discard(v)
                if v in self._in:
                    self._in[v].discard(u)
                removed = True
            self._op(
                "remove_edge",
                "O(1)",
                "O(1)",
                "O(1)",
                "Set discard from out[u] and in[v].",
                {"from": u, "to": v, "removed": removed},
            )

    def neighbors(self, u: int) -> list[int]:
        """Vertices u follows (out-neighbors), stable sorted for tests. Time O(deg)."""
        with self.lock:
            self._ensure(u)
            result = sorted(self._out[u])
            self._op(
                "neighbors",
                "O(deg)",
                "O(deg)",
                "O(deg)",
                "Copy out-adjacency set of u.",
                {"vertex": u, "degree": len(result)},
            )
            return result

    def in_neighbors(self, u: int) -> list[int]:
        """Followers of u (in-neighbors), stable sorted. Time O(deg)."""
        with self.lock:
            self._ensure(u)
            result = sorted(self._in[u])
            self._op(
                "in_neighbors",
                "O(deg)",
                "O(deg)",
                "O(deg)",
                "Copy in-adjacency set of u.",
                {"vertex": u, "in_degree": len(result)},
            )
            return result

    def degree(self, u: int) -> int:
        """Out-degree of u (number u follows). Time O(1)."""
        with self.lock:
            self._ensure(u)
            deg = len(self._out[u])
            self._op(
                "degree",
                "O(1)",
                "O(1)",
                "O(1)",
                "len(out[u]).",
                {"vertex": u, "degree": deg},
            )
            return deg

    def bfs_depth(self, u: int, max_depth: int = 2) -> list[int]:
        """Vertices reachable within max_depth hops via out-edges (excludes u). Time O(V+E)."""
        with self.lock:
            self._ensure(u)
            seen: set[int] = {u}
            order: list[int] = []
            frontier: deque[tuple[int, int]] = deque([(u, 0)])
            while frontier:
                node, depth = frontier.popleft()
                if depth >= max_depth:
                    continue
                for nxt in sorted(self._out.get(node, ())):
                    if nxt not in seen:
                        seen.add(nxt)
                        order.append(nxt)
                        frontier.append((nxt, depth + 1))
            self._op(
                "bfs_depth",
                "O(V+E)",
                "O(V+E)",
                "O(V+E)",
                f"Layer-by-layer BFS limited to depth {max_depth}.",
                {"vertex": u, "max_depth": max_depth, "found": len(order)},
            )
            return order

    def common_neighbors(self, u: int, v: int) -> list[int]:
        """Intersection of out-neighbors of u and v. Time O(min(deg))."""
        with self.lock:
            self._ensure(u)
            self._ensure(v)
            common = sorted(self._out[u] & self._out[v])
            self._op(
                "common_neighbors",
                "O(min(deg))",
                "O(min(deg))",
                "O(min(deg))",
                "Set intersection of out-adjacency sets.",
                {"a": u, "b": v, "count": len(common)},
            )
            return common

    def snapshot(self, vertex_ids: Iterable[int] | None = None) -> dict[str, Any]:
        """Read-only subgraph view; caps at 30 nodes for GUI safety."""
        with self.lock:
            if vertex_ids is None:
                ids = sorted(self._out.keys())[:SNAPSHOT_NODE_CAP]
            else:
                ids = sorted(set(vertex_ids))[:SNAPSHOT_NODE_CAP]
            nodes = []
            edges: list[list[int]] = []
            id_set = set(ids)
            for u in ids:
                nodes.append(u)
                for v in sorted(self._out.get(u, ())):
                    if v in id_set:
                        edges.append([u, v])
            return {
                "type": self.dsa_type,
                "name": self.name,
                "node_count": len(self._out),
                "nodes": nodes,
                "edges": edges,
                "truncated": len(self._out) > SNAPSHOT_NODE_CAP,
            }

    def _ensure(self, u: int) -> None:
        if u not in self._out:
            self._out[u] = set()
            self._in[u] = set()
