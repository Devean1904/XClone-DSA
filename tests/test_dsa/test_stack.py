"""TC-DSA-S tests — TStack."""

from __future__ import annotations

import pytest

from src.core_dsa import EmptyStack, TStack, TraceEmitter


def _s() -> tuple[TStack, TraceEmitter]:
    em = TraceEmitter()
    return TStack("ts", em), em


def test_lifo_order() -> None:
    """TC-DSA-S-001."""
    st, _ = _s()
    st.push(1)
    st.push(2)
    st.push(3)
    assert st.pop() == 3
    assert st.pop() == 2
    assert st.pop() == 1


def test_peek_stable() -> None:
    """TC-DSA-S-002."""
    st, _ = _s()
    st.push("top")
    assert st.peek() == "top"
    assert len(st) == 1


def test_pop_empty_raises() -> None:
    """TC-DSA-S-003."""
    st, _ = _s()
    with pytest.raises(EmptyStack):
        st.pop()
    with pytest.raises(EmptyStack):
        st.peek()


def test_frame_push_pop_pair_depth_zero() -> None:
    """TC-DSA-S-004: depth 0 after balanced push/pop."""
    st, _ = _s()
    st.push({"frame": "enter"})
    st.push({"frame": "exit"})
    st.pop()
    st.pop()
    assert len(st) == 0
    assert st.snapshot()["size"] == 0


def test_push_emits_event() -> None:
    st, em = _s()
    em.clear()
    st.push(1)
    d = em.ring()[0].to_dict()
    assert d["dsa"]["type"] == "Stack"
    assert d["dsa"]["op"] == "push"
    assert d["dsa"]["best"] == "O(1)"


def test_pop_emits_event() -> None:
    st, em = _s()
    st.push(1)
    em.clear()
    st.pop()
    assert em.ring()[0].to_dict()["dsa"]["op"] == "pop"
