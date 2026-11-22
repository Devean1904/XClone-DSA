"""TC-DSA-T tests — Trie."""

from __future__ import annotations

import json

from src.core_dsa import TraceEmitter, Trie


def _t() -> tuple[Trie, TraceEmitter]:
    em = TraceEmitter()
    return Trie("trie", em), em


def test_insert_search_hit() -> None:
    """TC-DSA-T-001."""
    t, _ = _t()
    t.insert("hello", 1)
    assert t.search("hello") is True


def test_search_miss() -> None:
    """TC-DSA-T-002."""
    t, _ = _t()
    t.insert("hello", 1)
    assert t.search("hell") is False
    assert t.search("world") is False


def test_prefix_search_shares_path() -> None:
    """TC-DSA-T-003."""
    t, _ = _t()
    t.insert("apple", 1)
    t.insert("app", 2)
    t.insert("apply", 3)
    t.insert("banana", 4)
    results = t.prefix_search("app")
    assert results == ["app", "apple", "apply"]


def test_prefix_empty_root_all_words() -> None:
    """TC-DSA-T-004."""
    t, _ = _t()
    for w in ["a", "b", "c", "d"]:
        t.insert(w, 1)
    assert len(t.prefix_search("", limit=10)) == 4
    assert len(t.prefix_search("", limit=2)) == 2


def test_case_fold() -> None:
    """TC-DSA-T-005."""
    t, _ = _t()
    t.insert("AI", 1)
    assert t.search("ai") is True
    assert t.search("Ai") is True
    assert t.prefix_search("aI") == ["ai"]


def test_posting_accumulates() -> None:
    """TC-DSA-T-006."""
    t, _ = _t()
    t.insert("tag", 10)
    t.insert("tag", 20)
    t.insert("tag", 10)  # dedup
    assert t.postings("tag") == [10, 20]


def test_posting_cap_trim_fifo() -> None:
    """TC-DSA-T-007: cap 1000, FIFO drop."""
    t = Trie("trie", TraceEmitter(), posting_cap=5)
    for i in range(8):
        t.insert("word", i)
    ids = t.postings("word")
    assert len(ids) == 5
    assert ids == [3, 4, 5, 6, 7]  # oldest dropped


def test_snapshot_depth_cap_json_safe() -> None:
    """TC-DSA-T-008."""
    t, _ = _t()
    for i in range(30):
        t.insert(f"word{i}", i)
    snap = t.snapshot(max_depth=3)
    json.dumps(snap)  # must not raise
    assert snap["type"] == "Trie"
    assert snap["word_count"] == 30


def test_insert_emits_event() -> None:
    t, em = _t()
    em.clear()
    t.insert("x", 1)
    d = em.ring()[0].to_dict()
    assert d["dsa"]["type"] == "Trie"
    assert d["dsa"]["op"] == "insert"
    assert d["dsa"]["best"] == "O(len)"
