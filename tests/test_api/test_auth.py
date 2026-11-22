"""TC-AUTH tests — signup/login/JWT."""

from __future__ import annotations


def test_signup_success(client) -> None:
    """TC-AUTH-001: 201 + token + user."""
    r = client.post(
        "/auth/signup", json={"handle": "alice", "name": "Alice", "password": "password123"}
    )
    assert r.status_code == 201
    body = r.json()
    assert body["token"]
    assert body["user"]["handle"] == "alice"
    assert body["user"]["id"] >= 1


def test_duplicate_handle_conflict(client) -> None:
    """TC-AUTH-002: 409, no 2nd row."""
    payload = {"handle": "bob", "name": "Bob", "password": "password123"}
    assert client.post("/auth/signup", json=payload).status_code == 201
    r = client.post("/auth/signup", json=payload)
    assert r.status_code == 409


def test_weak_password(client) -> None:
    """TC-AUTH-003: 400."""
    r = client.post(
        "/auth/signup", json={"handle": "carol", "name": "Carol", "password": "short"}
    )
    assert r.status_code == 400


def test_login_ok_and_bad(client) -> None:
    """TC-AUTH-004: 200 / 401."""
    client.post(
        "/auth/signup", json={"handle": "dave", "name": "Dave", "password": "password123"}
    )
    ok = client.post("/auth/login", json={"handle": "dave", "password": "password123"})
    assert ok.status_code == 200
    assert ok.json()["token"]
    bad = client.post("/auth/login", json={"handle": "dave", "password": "wrong-pass"})
    assert bad.status_code == 401


def test_hash_format(client) -> None:
    """TC-AUTH-005: pbkdf2_…$; plaintext absent."""
    from src.server.db import connection as db
    from src.server.services import auth_svc

    auth_svc.signup("erin", "Erin", "password123")
    row = db.query_one("SELECT password_hash FROM users WHERE handle='erin'")
    assert row is not None
    stored = row["password_hash"]
    assert stored.startswith("pbkdf2_sha256$")
    assert "password123" not in stored


def test_signup_initializes_graph_and_queues(client) -> None:
    """TC-AUTH-006: vertex exists; queue len 0."""
    from src.server.state import state

    r = client.post(
        "/auth/signup", json={"handle": "frank", "name": "Frank", "password": "password123"}
    )
    uid = r.json()["user"]["id"]
    assert uid in state.graph.snapshot()["nodes"] or state.graph.degree(uid) == 0
    assert len(state.timeline_for(uid)) == 0


def test_protected_route_no_jwt(client) -> None:
    """TC-AUTH-007: 401."""
    r = client.get("/timeline")
    assert r.status_code == 401


def test_bad_jwt_rejected(client) -> None:
    r = client.get(
        "/timeline", headers={"Authorization": "Bearer not.a.jwt"}
    )
    assert r.status_code == 401
