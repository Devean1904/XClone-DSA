"""TC-GRAPH tests — follow/unfollow/suggestions/profile."""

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


def test_follow_creates_edges(client) -> None:
    """TC-GRAPH-001."""
    from src.server.state import state

    a = _user(client, "alice")
    b = _user(client, "bob")
    r = client.post(f"/users/{b['user']['id']}/follow", headers=_auth(a))
    assert r.status_code == 200
    # a follows b → out[a] has b
    assert b["user"]["id"] in state.graph.neighbors(a["user"]["id"])
    assert a["user"]["id"] in state.graph.in_neighbors(b["user"]["id"])


def test_unfollow_removes(client) -> None:
    """TC-GRAPH-002."""
    from src.server.state import state

    a = _user(client, "alice")
    b = _user(client, "bob")
    client.post(f"/users/{b['user']['id']}/follow", headers=_auth(a))
    client.post(f"/users/{b['user']['id']}/unfollow", headers=_auth(a))
    assert b["user"]["id"] not in state.graph.neighbors(a["user"]["id"])
    assert a["user"]["id"] not in state.graph.in_neighbors(b["user"]["id"])


def test_backfill_50(client) -> None:
    """TC-GRAPH-003: queue gains min(50, n) in order."""
    from src.server.state import state

    a = _user(client, "alice")
    b = _user(client, "bob")
    # alice posts 60 tweets first
    ids = []
    for i in range(60):
        r = client.post("/tweets", json={"text": f"post {i}"}, headers=_auth(a))
        ids.append(r.json()["tweet_id"])
    drain_sync()
    # bob follows alice → backfill 50
    client.post(f"/users/{a['user']['id']}/follow", headers=_auth(b))
    q = state.timeline_for(b["user"]["id"])
    items = list(q._items)
    assert len(items) == 50
    # chronological push: oldest of the 50 first, newest of the 50 last
    expected_tail = ids[-50:]
    assert items == expected_tail


def test_profile_counts(client) -> None:
    """TC-GRAPH-004."""
    a = _user(client, "alice")
    b = _user(client, "bob")
    client.post(f"/users/{b['user']['id']}/follow", headers=_auth(a))
    prof = client.get(f"/users/{a['user']['id']}").json()
    assert prof["following"] == 1
    prof_b = client.get(f"/users/{b['user']['id']}").json()
    assert prof_b["followers"] == 1


def test_suggestions_mutuals(client) -> None:
    """TC-GRAPH-005: mutual>0 candidates."""
    a = _user(client, "alice")
    b = _user(client, "bob")
    c = _user(client, "carol")
    d = _user(client, "dave")
    # a follows b; b follows c and d; so c,d are 2-hop from a
    client.post(f"/users/{b['user']['id']}/follow", headers=_auth(a))
    client.post(f"/users/{c['user']['id']}/follow", headers=_auth(b))
    client.post(f"/users/{d['user']['id']}/follow", headers=_auth(b))
    # also b follows c already counted; add another common: a follows c too? then c not a candidate (already following)
    # d is candidate with mutual via b
    r = client.get("/suggestions", headers=_auth(a))
    assert r.status_code == 200
    users = r.json()["users"]
    cand_ids = {u["user"]["id"] for u in users}
    assert d["user"]["id"] in cand_ids
    # mutual count ≥ 1
    for u in users:
        assert u["mutual"] >= 1


def test_no_self_follow(client) -> None:
    """TC-GRAPH-006: 400."""
    a = _user(client, "alice")
    r = client.post(f"/users/{a['user']['id']}/follow", headers=_auth(a))
    assert r.status_code == 400


def test_follow_twice_idempotent(client) -> None:
    """TC-GRAPH-007: 200 second time."""
    a = _user(client, "alice")
    b = _user(client, "bob")
    assert client.post(f"/users/{b['user']['id']}/follow", headers=_auth(a)).status_code == 200
    assert client.post(f"/users/{b['user']['id']}/follow", headers=_auth(a)).status_code == 200


def test_update_own_profile(client) -> None:
    """TC-GRAPH-008: PATCH /users/me changes name+bio."""
    a = _user(client, "alice")
    r = client.patch(
        "/users/me",
        json={"name": "Alice X", "bio": "hello there"},
        headers=_auth(a),
    )
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "Alice X"
    assert body["bio"] == "hello there"
    # persisted on public profile
    prof = client.get(f"/users/{a['user']['id']}").json()
    assert prof["name"] == "Alice X"
    assert prof["bio"] == "hello there"


def test_update_profile_validation(client) -> None:
    """TC-GRAPH-009: empty name / oversized bio → 400."""
    a = _user(client, "alice")
    r = client.patch("/users/me", json={"name": "   "}, headers=_auth(a))
    assert r.status_code == 400
    r = client.patch("/users/me", json={"bio": "x" * 161}, headers=_auth(a))
    assert r.status_code == 400
    r = client.patch("/users/me", json={}, headers=_auth(a))
    assert r.status_code == 400


def test_update_profile_requires_auth(client) -> None:
    """TC-GRAPH-010: 401 without token."""
    r = client.patch("/users/me", json={"name": "X"})
    assert r.status_code == 401
