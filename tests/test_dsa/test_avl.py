"""TC-DSA-A tests — AVLTree."""

from __future__ import annotations

import math

from src.core_dsa import AVLTree, TraceEmitter


def _a() -> tuple[AVLTree, TraceEmitter]:
    em = TraceEmitter()
    return AVLTree("avl", em), em


def _height_ok(tree: AVLTree) -> bool:
    """Height ≤ 1.44·log2(n+2) bound for AVL."""
    n = len(tree)
    if n == 0:
        return True
    bound = 1.44 * math.log2(n + 2)
    return tree.height() <= bound + 1e-9


def test_upsert_new_key() -> None:
    """TC-DSA-A-001."""
    t, _ = _a()
    t.upsert("python", 10)
    assert t.get("python") == 10


def test_upsert_existing_no_dup() -> None:
    """TC-DSA-A-002."""
    t, _ = _a()
    t.upsert("python", 10)
    t.upsert("python", 25)
    assert t.get("python") == 25
    assert len(t) == 1


def test_sequential_insert_stays_balanced() -> None:
    """TC-DSA-A-003."""
    t, _ = _a()
    for i in range(31):
        t.upsert(f"k{i:02d}", float(i))
    assert len(t) == 31
    assert _height_ok(t)


def test_forced_ll_rotation() -> None:
    """TC-DSA-A-004: left-left case."""
    t, em = _a()
    t.upsert("m", 2)
    t.upsert("l", 1)
    em.clear()
    t.upsert("k", 0)  # triggers RR on m (left-left → rotate right)
    rots = [e for e in em.ring() if e.to_dict()["dsa"]["op"] == "rotate"]
    assert rots, "expected rotate event"
    assert _height_ok(t)
    # root should now be l
    assert t.snapshot()["root"]["key"] == "l"


def test_forced_rr_rotation() -> None:
    """TC-DSA-A-005."""
    t, em = _a()
    t.upsert("k", 0)
    t.upsert("l", 1)
    em.clear()
    t.upsert("m", 2)  # right-right → rotate left
    rots = [e for e in em.ring() if e.to_dict()["dsa"]["op"] == "rotate"]
    assert rots
    assert t.snapshot()["root"]["key"] == "l"
    assert _height_ok(t)


def test_forced_lr_rotation() -> None:
    """TC-DSA-A-006."""
    t, em = _a()
    t.upsert("m", 2)
    t.upsert("k", 0)
    em.clear()
    t.upsert("l", 1)  # left-right
    rots = [e.to_dict()["dsa"] for e in em.ring() if e.to_dict()["dsa"]["op"] == "rotate"]
    assert rots
    assert t.snapshot()["root"]["key"] == "l"
    assert _height_ok(t)


def test_forced_rl_rotation() -> None:
    """TC-DSA-A-007."""
    t, em = _a()
    t.upsert("k", 0)
    t.upsert("m", 2)
    em.clear()
    t.upsert("l", 1)  # right-left
    rots = [e.to_dict()["dsa"] for e in em.ring() if e.to_dict()["dsa"]["op"] == "rotate"]
    assert rots
    assert t.snapshot()["root"]["key"] == "l"
    assert _height_ok(t)


def test_top_k_sorted_desc() -> None:
    """TC-DSA-A-008."""
    t, _ = _a()
    t.upsert("a", 1)
    t.upsert("b", 5)
    t.upsert("c", 3)
    pairs = t.top_k(3)
    assert pairs == [("b", 5), ("c", 3), ("a", 1)]


def test_top_k_k_greater_than_n() -> None:
    """TC-DSA-A-009."""
    t, _ = _a()
    t.upsert("a", 1)
    t.upsert("b", 2)
    assert len(t.top_k(10)) == 2


def test_rotation_emits_trace() -> None:
    """TC-DSA-A-010: dsa.type=AVL op=rotate."""
    t, em = _a()
    t.upsert("m", 2)
    t.upsert("l", 1)
    em.clear()
    t.upsert("k", 0)
    rotates = [e.to_dict() for e in em.ring() if e.to_dict()["dsa"]["op"] == "rotate"]
    assert rotates
    assert rotates[0]["dsa"]["type"] == "AVL"
    assert "rotation" in rotates[0]["state"]


def test_upsert_emits_event() -> None:
    t, em = _a()
    em.clear()
    t.upsert("x", 1)
    d = em.ring()[0].to_dict()
    assert d["dsa"]["op"] == "upsert"
    assert d["dsa"]["best"] == "O(log n)"
