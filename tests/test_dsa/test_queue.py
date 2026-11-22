"""TC-DSA-Q tests — TQueue."""

from __future__ import annotations

import pytest

from src.core_dsa import EmptyQueue, TQueue, TraceEmitter


def _q() -> tuple[TQueue, TraceEmitter]:
    em = TraceEmitter()
    return TQueue("tq", em), em


def test_fifo_order() -> None:
    """TC-DSA-Q-001."""
    q, _ = _q()
    q.enqueue(1)
    q.enqueue(2)
    q.enqueue(3)
    assert q.dequeue() == 1
    assert q.dequeue() == 2
    assert q.dequeue() == 3


def test_peek_does_not_remove() -> None:
    """TC-DSA-Q-002."""
    q, _ = _q()
    q.enqueue("a")
    assert q.peek() == "a"
    assert len(q) == 1


def test_dequeue_empty_raises() -> None:
    """TC-DSA-Q-003."""
    q, _ = _q()
    with pytest.raises(EmptyQueue):
        q.dequeue()
    with pytest.raises(EmptyQueue):
        q.peek()


def test_evict_if_full() -> None:
    """TC-DSA-Q-004."""
    q, _ = _q()
    for i in range(805):
        q.enqueue(i, evict_if_full=800)
    assert len(q) == 800
    # oldest (0..4) gone; head is 5
    assert q.dequeue() == 5


def test_enqueue_emits_event() -> None:
    """TC-DSA-Q-005: one event with O(1) enqueue."""
    q, em = _q()
    em.clear()
    q.enqueue(42)
    evs = em.ring()
    assert len(evs) == 1
    d = evs[0].to_dict()
    assert d["dsa"]["type"] == "Queue"
    assert d["dsa"]["op"] == "enqueue"
    assert d["dsa"]["best"] == "O(1)"
    assert d["state"]["size"] == 1


def test_dequeue_emits_event() -> None:
    q, em = _q()
    q.enqueue(1)
    em.clear()
    q.dequeue()
    assert em.ring()[0].to_dict()["dsa"]["op"] == "dequeue"


def test_snapshot_json_safe() -> None:
    q, _ = _q()
    q.enqueue(1)
    q.enqueue("two")
    snap = q.snapshot()
    assert snap["type"] == "Queue"
    assert snap["size"] == 2
    assert snap["tail_preview"][-1] == "two"
