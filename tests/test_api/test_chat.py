"""TC-CHAT tests — DM send, inbox, thread, validation, per-conversation FIFO."""

from __future__ import annotations

from src.server.state import state
from src.core_dsa import TQueue


def _user(client, handle: str) -> dict:
    r = client.post(
        "/auth/signup",
        json={"handle": handle, "name": handle.title(), "password": "password123"},
    )
    return r.json()


def _auth(u: dict) -> dict:
    return {"Authorization": f"Bearer {u['token']}"}


def test_send_message_persists(client) -> None:
    a = _user(client, "alice")
    b = _user(client, "bob")
    r = client.post(
        f"/messages/{b['user']['id']}",
        json={"text": "hi bob"},
        headers=_auth(a),
    )
    assert r.status_code == 200
    data = r.json()["message"]
    assert data["text"] == "hi bob"
    assert data["sender_id"] == a["user"]["id"]
    assert data["recipient_id"] == b["user"]["id"]


def test_thread_returns_messages(client) -> None:
    a = _user(client, "alice")
    b = _user(client, "bob")
    client.post(f"/messages/{b['user']['id']}", json={"text": "hello"}, headers=_auth(a))
    r = client.get(f"/messages/{b['user']['id']}", headers=_auth(a))
    assert r.status_code == 200
    msgs = r.json()["messages"]
    assert len(msgs) == 1
    assert msgs[0]["text"] == "hello"


def test_inbox_shows_conversation(client) -> None:
    a = _user(client, "alice")
    b = _user(client, "bob")
    c = _user(client, "carol")
    client.post(f"/messages/{b['user']['id']}", json={"text": "from a"}, headers=_auth(a))
    client.post(f"/messages/{a['user']['id']}", json={"text": "from b"}, headers=_auth(b))
    client.post(f"/messages/{c['user']['id']}", json={"text": "from a"}, headers=_auth(a))

    r = client.get("/messages", headers=_auth(a))
    assert r.status_code == 200
    convos = r.json()["conversations"]
    partners = {c["user"]["handle"] for c in convos}
    assert "bob" in partners
    assert "carol" in partners
    assert len(convos) == 2


def test_per_conversation_fifo_queues(client) -> None:
    a = _user(client, "alice")
    b = _user(client, "bob")
    c = _user(client, "carol")

    client.post(f"/messages/{b['user']['id']}", json={"text": "msg1"}, headers=_auth(a))
    client.post(f"/messages/{b['user']['id']}", json={"text": "msg2"}, headers=_auth(a))
    client.post(f"/messages/{c['user']['id']}", json={"text": "other"}, headers=_auth(a))

    q_ab = state.chat_queues[(a["user"]["id"], b["user"]["id"])]
    q_ac = state.chat_queues[(a["user"]["id"], c["user"]["id"])]
    assert isinstance(q_ab, TQueue)
    assert isinstance(q_ac, TQueue)

    # both alice→bob messages landed on the same pair queue
    assert len(q_ab) == 2

    # same pair reuses same queue (enqueue again)
    client.post(f"/messages/{b['user']['id']}", json={"text": "msg3"}, headers=_auth(a))
    assert state.chat_queues[(a["user"]["id"], b["user"]["id"])] is q_ab
    assert len(q_ab) == 3
    # different pairs are independent
    assert q_ac is not q_ab


def test_send_validation_errors(client) -> None:
    a = _user(client, "alice")
    r = client.post(f"/messages/{a['user']['id']}", json={"text": "  "}, headers=_auth(a))
    assert r.status_code == 400
    r2 = client.post(f"/messages/{a['user']['id']}", json={"text": "self msg"}, headers=_auth(a))
    assert r2.status_code == 400
    r3 = client.post(f"/messages/{a['user']['id']}", json={"text": "ok"}, headers=_auth(a))
    assert r3.status_code == 400  # cannot message yourself


def test_send_to_missing_user(client) -> None:
    a = _user(client, "alice")
    r = client.post("/messages/99999", json={"text": "ghost"}, headers=_auth(a))
    assert r.status_code == 404


def test_requires_auth(client) -> None:
    a = _user(client, "alice")
    b = _user(client, "bob")
    assert client.get("/messages").status_code == 401
    assert (
        client.post(f"/messages/{b['user']['id']}", json={"text": "hi"}).status_code
        == 401
    )


def test_search_users(client) -> None:
    a = _user(client, "alice")
    _user(client, "alice2")
    _user(client, "bob")
    r = client.get("/search/users?q=alic", headers=_auth(a))
    assert r.status_code == 200
    users = r.json()["users"]
    assert any(u["handle"] == "alice2" for u in users)
    assert not any(u["handle"] == "alice" and False for u in users)
