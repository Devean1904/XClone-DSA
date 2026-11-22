"""TC-TL tests — timeline fan-out and merge."""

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


def test_fanout_to_followers(client) -> None:
    """TC-TL-001: each follower queue contains id."""
    from src.server.state import state

    a = _user(client, "alice")
    b = _user(client, "bob")
    c = _user(client, "carol")
    # b and c follow a
    client.post(f"/users/{a['user']['id']}/follow", headers=_auth(b))
    client.post(f"/users/{a['user']['id']}/follow", headers=_auth(c))

    r = client.post("/tweets", json={"text": "fanout hello"}, headers=_auth(a))
    tid = r.json()["tweet_id"]
    drain_sync()

    qb = state.timeline_for(b["user"]["id"])
    qc = state.timeline_for(c["user"]["id"])
    assert tid in list(qb._items)
    assert tid in list(qc._items)


def test_cap_800_eviction(client) -> None:
    """TC-TL-002: len ≤ 800; oldest removed."""
    from src.server.state import state

    a = _user(client, "alice")
    b = _user(client, "bob")
    client.post(f"/users/{a['user']['id']}/follow", headers=_auth(b))
    q = state.timeline_for(b["user"]["id"])
    for i in range(805):
        q.enqueue(10_000 + i, evict_if_full=800)
    assert len(q) == 800
    assert list(q._items)[0] == 10_005


def test_celebrity_no_push(client, temp_db) -> None:
    """TC-TL-003: follower queues unchanged for celebrity; visible via merge."""
    from src.server import config
    from src.server.db import connection as db
    from src.server.state import state

    a = _user(client, "star")
    b = _user(client, "fan")
    client.post(f"/users/{a['user']['id']}/follow", headers=_auth(b))

    # Make author a celebrity
    db.execute("UPDATE users SET celebrity=1 WHERE id=?", (a["user"]["id"],))
    # also mark in graph snapshot path — celebrity checked from DB row in fanout

    r = client.post("/tweets", json={"text": "celebrity post"}, headers=_auth(a))
    tid = r.json()["tweet_id"]
    drain_sync()

    qb = state.timeline_for(b["user"]["id"])
    assert tid not in list(qb._items)  # no push

    # Read time merge should include it
    tl = client.get("/timeline", headers=_auth(b)).json()
    ids = [t["id"] for t in tl["tweets"]]
    assert tid in ids


def test_get_order_newest_first(client) -> None:
    """TC-TL-004."""
    a = _user(client, "alice")
    b = _user(client, "bob")
    client.post(f"/users/{a['user']['id']}/follow", headers=_auth(b))
    ids = []
    for i in range(3):
        r = client.post("/tweets", json={"text": f"tweet {i}"}, headers=_auth(a))
        ids.append(r.json()["tweet_id"])
        drain_sync()
    tl = client.get("/timeline", headers=_auth(b)).json()
    got = [t["id"] for t in tl["tweets"]]
    assert got == sorted(ids, reverse=True)


def test_merge_celebrity_and_pushed_no_dups(client) -> None:
    """TC-TL-005."""
    from src.server.db import connection as db
    from src.server.state import state
    from src.server.workers.pipeline import drain_sync

    a = _user(client, "alice")
    b = _user(client, "bob")
    client.post(f"/users/{a['user']['id']}/follow", headers=_auth(b))

    r = client.post("/tweets", json={"text": "merge me"}, headers=_auth(a))
    tid = r.json()["tweet_id"]
    drain_sync()

    # Also manually put id in queue again (simulate double push) — merge must dedupe
    state.timeline_for(b["user"]["id"]).enqueue(tid, evict_if_full=800)

    tl = client.get("/timeline", headers=_auth(b)).json()
    ids = [t["id"] for t in tl["tweets"]]
    assert ids.count(tid) == 1
