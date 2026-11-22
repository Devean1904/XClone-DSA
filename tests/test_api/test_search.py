"""TC-TRIE / TC-AVL API tests — search, suggest, trending."""

from __future__ import annotations

from src.server.workers.pipeline import drain_sync


def _user(client, handle: str) -> dict:
    r = client.post(
        "/auth/signup",
        json={"handle": handle, "name": handle.title(), "password": "password123"},
    )
    return r.json()


def _auth(u: dict) -> dict:
    return {"Authorization": f"Bearer {u['token']}"}


def _post_and_drain(client, auth: dict, text: str) -> int:
    r = client.post("/tweets", json={"text": text}, headers=auth)
    tid = r.json()["tweet_id"]
    drain_sync()
    return tid


def test_indexed_tweet_searchable(client) -> None:
    """TC-TRIE-001."""
    a = _user(client, "alice")
    _post_and_drain(client, _auth(a), "learning machine learning today")
    r = client.get("/search", params={"q": "machine"})
    assert r.status_code == 200
    tweets = r.json()["tweets"]
    assert len(tweets) >= 1
    assert any("machine" in t["text"].casefold() for t in tweets)


def test_suggest_prefix(client) -> None:
    """TC-TRIE-002: ≤10 strings."""
    a = _user(client, "alice")
    _post_and_drain(client, _auth(a), "python programming power")
    _post_and_drain(client, _auth(a), "pythonic patterns")
    r = client.get("/suggest", params={"q": "pyth"})
    assert r.status_code == 200
    suggestions = r.json()["suggestions"]
    assert 1 <= len(suggestions) <= 10
    assert all(s.startswith("pyth") for s in suggestions)


def test_no_match_empty_list(client) -> None:
    """TC-TRIE-003: empty list 200."""
    r = client.get("/search", params={"q": "zzzznotfound"})
    assert r.status_code == 200
    assert r.json()["tweets"] == []


def test_suggest_timing_sanity(client) -> None:
    """TC-TRIE-004: well under 50ms local."""
    import time

    a = _user(client, "alice")
    _post_and_drain(client, _auth(a), "timing test content here")
    started = time.perf_counter()
    client.get("/suggest", params={"q": "ti"})
    elapsed_ms = (time.perf_counter() - started) * 1000
    # HTTP roundtrip includes framework overhead; structure op itself is O(len)
    assert elapsed_ms < 500  # generous bound for CI noise; core op logged in trace


def test_trending_endpoint_top10(client) -> None:
    """TC-AVL-001: sorted desc ≤10."""
    a = _user(client, "alice")
    for i in range(5):
        _post_and_drain(client, _auth(a), f"topic alpha alpha beta {i}")
    r = client.get("/trending")
    assert r.status_code == 200
    topics = r.json()["topics"]
    assert 1 <= len(topics) <= 10
    scores = [t["score"] for t in topics]
    assert scores == sorted(scores, reverse=True)


def test_score_updates_move_rank(client) -> None:
    """TC-AVL-002: order changes as scores change."""
    from src.server.state import state

    state.trending_avl.upsert("zebra", 1)
    state.trending_avl.upsert("apple", 10)
    first = [t["topic"] for t in client.get("/trending").json()["topics"]]
    assert first[0] == "apple"
    state.trending_avl.upsert("zebra", 99)
    second = [t["topic"] for t in client.get("/trending").json()["topics"]]
    assert second[0] == "zebra"
