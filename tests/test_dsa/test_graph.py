"""TC-DSA-G tests — Graph."""

from __future__ import annotations

import pytest

from src.core_dsa import Graph, TraceEmitter


def _g() -> tuple[Graph, TraceEmitter]:
    em = TraceEmitter()
    return Graph("graph", em), em


def test_add_edge_both_directions() -> None:
    """TC-DSA-G-001: out[u] has v AND in[v] has u."""
    g, _ = _g()
    g.add_edge(1, 2)
    assert 2 in g.neighbors(1)
    assert 1 in g.in_neighbors(2)


def test_remove_edge() -> None:
    """TC-DSA-G-002."""
    g, _ = _g()
    g.add_edge(1, 2)
    g.remove_edge(1, 2)
    assert 2 not in g.neighbors(1)
    assert 1 not in g.in_neighbors(2)


def test_add_edge_idempotent() -> None:
    """TC-DSA-G-003."""
    g, _ = _g()
    g.add_edge(1, 2)
    g.add_edge(1, 2)
    assert g.neighbors(1) == [2]
    assert len(g.in_neighbors(2)) == 1


def test_degree_counts() -> None:
    """TC-DSA-G-004."""
    g, _ = _g()
    g.add_edge(1, 2)
    g.add_edge(1, 3)
    g.add_edge(1, 4)
    assert g.degree(1) == 3
    assert g.degree(2) == 0


def test_neighbors_empty_vertex() -> None:
    """TC-DSA-G-005: auto-vertex policy → []."""
    g, _ = _g()
    assert g.neighbors(999) == []
    assert g.in_neighbors(999) == []
    assert g.degree(999) == 0


def test_bfs_depth_two() -> None:
    """TC-DSA-G-006: only ≤2 hops from source (excludes source)."""
    g, _ = _g()
    # 1 → 2 → 3 → 4, and 1 → 5
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    g.add_edge(3, 4)
    g.add_edge(1, 5)
    found = g.bfs_depth(1, max_depth=2)
    assert set(found) == {2, 3, 5}
    assert 4 not in found
    assert 1 not in found


def test_common_neighbors() -> None:
    """TC-DSA-G-007."""
    g, _ = _g()
    g.add_edge(1, 10)
    g.add_edge(1, 11)
    g.add_edge(2, 10)
    g.add_edge(2, 12)
    assert g.common_neighbors(1, 2) == [10]


def test_self_loop_rejected() -> None:
    """TC-DSA-G-008."""
    g, _ = _g()
    with pytest.raises(ValueError):
        g.add_edge(1, 1)


def test_snapshot_subgraph_cap() -> None:
    """TC-DSA-G-009: ≤30 nodes in state."""
    g, _ = _g()
    for i in range(50):
        g.add_vertex(i)
        if i > 0:
            g.add_edge(i - 1, i)
    snap = g.snapshot()
    assert len(snap["nodes"]) <= 30
    assert snap["truncated"] is True


def test_trace_on_add_edge() -> None:
    """TC-DSA-G-010."""
    g, em = _g()
    em.clear()
    g.add_edge(1, 2)
    d = em.ring()[0].to_dict()
    assert d["dsa"]["type"] == "Graph"
    assert d["dsa"]["op"] == "add_edge"
    assert d["dsa"]["best"] == "O(1)"
    assert d["state"]["from"] == 1
    assert d["state"]["to"] == 2


def test_snapshot_json_safe() -> None:
    import json

    g, _ = _g()
    g.add_edge(1, 2)
    json.dumps(g.snapshot())
