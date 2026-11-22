"""TC-TWEET tests — async tweet pipeline."""

from __future__ import annotations

from src.server.workers.pipeline import drain_sync


def _signup(client, handle: str) -> dict:
    r = client.post(
        "/auth/signup",
        json={"handle": handle, "name": handle.title(), "password": "password123"},
    )
    assert r.status_code == 201
    return r.json()


def test_post_returns_202(client) -> None:
    """TC-TWEET-001."""
    auth = _signup(client, "alice")
    headers = {"Authorization": f"Bearer {auth['token']}"}
    r = client.post("/tweets", json={"text": "hello world"}, headers=headers)
    assert r.status_code == 202
    body = r.json()
    assert body["status"] == "accepted"
    assert body["tweet_id"]
    assert body["trace_id"]


def test_pipeline_completes(client) -> None:
    """TC-TWEET-002: row exists after workers drain."""
    from src.server.db import connection as db

    auth = _signup(client, "bob")
    headers = {"Authorization": f"Bearer {auth['token']}"}
    r = client.post("/tweets", json={"text": "pipeline test tweet"}, headers=headers)
    tid = r.json()["tweet_id"]
    drain_sync()
    row = db.query_one("SELECT * FROM tweets WHERE id=?", (tid,))
    assert row is not None
    assert row["text"] == "pipeline test tweet"
    assert row["author_id"] == auth["user"]["id"]


def test_id_monotonic_ish() -> None:
    """TC-TWEET-003."""
    from src.server.ids import next_snowflake

    a = next_snowflake()
    b = next_snowflake()
    assert b >= a


def test_empty_text_400(client) -> None:
    """TC-TWEET-004: empty text rejected (pydantic min_length → 400)."""
    auth = _signup(client, "carol")
    headers = {"Authorization": f"Bearer {auth['token']}"}
    r = client.post("/tweets", json={"text": ""}, headers=headers)
    assert r.status_code == 400


def test_unauthenticated_tweet_401(client) -> None:
    r = client.post("/tweets", json={"text": "no auth"})
    assert r.status_code == 401
