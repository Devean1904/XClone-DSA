"""ChatService — direct messages with per-conversation FIFO queues (FR-081, F-26)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from src.core_dsa.emitter import TraceEvent
from src.server import config
from src.server.db import connection as db
from src.server.errors import NotFound, Validation
from src.server.ids import next_snowflake
from src.server.services import auth_svc
from src.server.state import state

MSG_MAX_LEN = 1000
CHAT_CAP = 500


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + (
        f"{datetime.now(timezone.utc).microsecond // 1000:03d}Z"
    )


def _pair_key(a: int, b: int) -> tuple[int, int]:
    return (a, b) if a < b else (b, a)


def _queue_for(a: int, b: int):
    """Get or create the shared FIFO for conversation (a,b)."""
    key = _pair_key(a, b)
    q = state.chat_queues.get(key)
    if q is None:
        from src.core_dsa import TQueue

        q = TQueue(f"dm:{key[0]}:{key[1]}", state.emitter)
        state.chat_queues[key] = q
    return q


def _msg_dict(row: Any) -> dict[str, Any]:
    return {
        "id": row["id"],
        "sender_id": row["sender_id"],
        "recipient_id": row["recipient_id"],
        "text": row["text"],
        "created_at": row["created_at"],
    }


def send(sender_id: int, recipient_id: int, text: str) -> dict[str, Any]:
    """Persist DM + enqueue on the pair's FIFO queue (FR-081)."""
    text = (text or "").strip()
    if not text:
        raise Validation("message text must not be empty")
    if len(text) > MSG_MAX_LEN:
        raise Validation(f"message text must be ≤ {MSG_MAX_LEN} characters")
    if sender_id == recipient_id:
        raise Validation("cannot message yourself")
    if auth_svc.get_user_row(recipient_id) is None:
        raise NotFound("recipient not found")

    msg_id = next_snowflake()
    created = _now()
    db.execute(
        "INSERT INTO messages(id, sender_id, recipient_id, text, created_at) "
        "VALUES(?, ?, ?, ?, ?)",
        (msg_id, sender_id, recipient_id, text, created),
    )

    q = _queue_for(sender_id, recipient_id)
    payload = {
        "id": msg_id,
        "sender_id": sender_id,
        "recipient_id": recipient_id,
        "text": text,
        "created_at": created,
    }
    q.enqueue(payload, evict_if_full=None)

    state.emitter.emit(
        TraceEvent(
            interaction="chat.send",
            endpoint="POST /messages/{user_id}",
            block_id="queue.enqueue_dm",
            code_snippet=(
                "def send(sender_id, recipient_id, text):\n"
                "    text = text.strip()\n"
                "    if not text:\n"
                "        raise Validation('message text must not be empty')\n"
                "    if len(text) > 1000:\n"
                "        raise Validation('message text must be ≤ 1000 characters')\n"
                "    msg_id = next_snowflake()\n"
                "    db.execute(\n"
                "        'INSERT INTO messages(id, sender_id, recipient_id, '\n"
                "        'text, created_at) VALUES(?, ?, ?, ?, ?)',\n"
                "        (msg_id, sender_id, recipient_id, text, created))\n"
                "    q = _queue_for(sender_id, recipient_id)   # pair FIFO\n"
                "    q.enqueue(payload, evict_if_full=None)     # tail append — O(1)\n"
                "    return {'status': 'sent', 'message': payload}"
            ),
            dsa={
                "type": "Queue",
                "op": "enqueue",
                "best": "O(1)",
                "avg": "O(1)",
                "worst": "O(1)",
                "why": "Per-conversation FIFO appends at the tail (FR-081).",
            },
            state={"from": sender_id, "to": recipient_id, "msg_id": msg_id},
        )
    )
    return {"status": "sent", "message": payload}


def conversations(user_id: int) -> list[dict[str, Any]]:
    """Inbox: distinct partners ordered by latest message, with last preview."""
    rows = db.query(
        """
        SELECT m.* FROM messages m
        JOIN (
          SELECT
            CASE WHEN sender_id = ? THEN recipient_id ELSE sender_id END AS other_id,
            MAX(id) AS last_id
          FROM messages
          WHERE sender_id = ? OR recipient_id = ?
          GROUP BY other_id
        ) t ON m.id = t.last_id
        ORDER BY m.id DESC
        """,
        (user_id, user_id, user_id),
    )
    out = []
    for row in rows:
        other_id = (
            row["recipient_id"] if row["sender_id"] == user_id else row["sender_id"]
        )
        other = auth_svc.get_user_row(other_id)
        if other is None:
            continue
        unread_total = db.scalar(
            "SELECT COUNT(*) FROM messages WHERE sender_id=? AND recipient_id=?",
            (other_id, user_id),
        )
        out.append(
            {
                "user": auth_svc.profile_of(other),
                "last": _msg_dict(row),
                "unread": int(unread_total or 0),
            }
        )
    state.emitter.emit(
        TraceEvent(
            interaction="chat.inbox",
            endpoint="GET /messages",
            block_id="queue.drain_preview",
            code_snippet=(
                "def conversations(user_id):\n"
                "    # one row per partner: MAX(id) = tail message (FR-081)\n"
                "    rows = db.query(\n"
                "        '''SELECT m.* FROM messages m\n"
                "           JOIN (\n"
                "             SELECT CASE WHEN sender_id = ?\n"
                "                     THEN recipient_id ELSE sender_id END AS other_id,\n"
                "                    MAX(id) AS last_id\n"
                "             FROM messages\n"
                "             WHERE sender_id = ? OR recipient_id = ?\n"
                "             GROUP BY other_id\n"
                "           ) t ON m.id = t.last_id\n"
                "           ORDER BY m.id DESC''',\n"
                "        (user_id, user_id, user_id))\n"
                "    for row in rows:                # latest message per conversation\n"
                "        other_id = (row['recipient_id']\n"
                "                    if row['sender_id'] == user_id\n"
                "                    else row['sender_id'])\n"
                "        unread = db.scalar(\n"
                "            'SELECT COUNT(*) FROM messages '\n"
                "            'WHERE sender_id=? AND recipient_id=?',\n"
                "            (other_id, user_id))\n"
                "        out.append({'user': profile_of(other),\n"
                "                    'last': row, 'unread': unread})\n"
                "    return out"
            ),
            dsa={
                "type": "Queue",
                "op": "peek",
                "best": "O(n)",
                "avg": "O(n)",
                "worst": "O(n)",
                "why": "Group by partner and surface each conversation's tail message.",
            },
            state={"conversations": len(out)},
        )
    )
    return out


def thread(user_id: int, other_id: int, limit: int = 100) -> list[dict[str, Any]]:
    """Messages with a partner, chronological order (oldest first)."""
    if user_id == other_id:
        raise Validation("cannot open a thread with yourself")
    if auth_svc.get_user_row(other_id) is None:
        raise NotFound("user not found")
    rows = db.query(
        """
        SELECT * FROM messages
        WHERE (sender_id = ? AND recipient_id = ?)
           OR (sender_id = ? AND recipient_id = ?)
        ORDER BY id ASC
        LIMIT ?
        """,
        (user_id, other_id, other_id, user_id, limit),
    )
    # Keep FIFO queue warm for Tracer demos (replay recent into in-memory queue)
    q = _queue_for(user_id, other_id)
    if len(q) == 0:
        for row in rows:
            q.enqueue(_msg_dict(row), evict_if_full=None)

    state.emitter.emit(
        TraceEvent(
            interaction="chat.thread",
            endpoint=f"GET /messages/{other_id}",
            block_id="queue.drain",
            code_snippet=(
                "def thread(user_id, other_id, limit=100):\n"
                "    rows = db.query(\n"
                "        '''SELECT * FROM messages\n"
                "           WHERE (sender_id = ? AND recipient_id = ?)\n"
                "              OR (sender_id = ? AND recipient_id = ?)\n"
                "           ORDER BY id ASC          # FIFO = send order\n"
                "           LIMIT ?''',\n"
                "        (user_id, other_id, other_id, user_id, limit))\n"
                "    # keep in-memory pair queue warm for Tracer demos\n"
                "    q = _queue_for(user_id, other_id)\n"
                "    if len(q) == 0:\n"
                "        for row in rows:            # replay into FIFO — O(k)\n"
                "            q.enqueue(_msg_dict(row), evict_if_full=None)\n"
                "    return [_msg_dict(r) for r in rows]"
            ),
            dsa={
                "type": "Queue",
                "op": "dequeue",
                "best": "O(k)",
                "avg": "O(k)",
                "worst": "O(k)",
                "why": "FIFO drains messages in send order for the thread view.",
            },
            state={"messages": len(rows)},
        )
    )
    return [_msg_dict(r) for r in rows]


def search_users(user_id: int, q: str, limit: int = 10) -> list[dict[str, Any]]:
    """Find users by handle/name (strips leading @) with is_following status."""
    term = (q or "").strip().lstrip("@").lower()
    if not term:
        return []
    rows = db.query(
        "SELECT * FROM users "
        "WHERE id <> ? AND (LOWER(handle) LIKE ? OR LOWER(name) LIKE ?) "
        "ORDER BY handle LIMIT ?",
        (user_id, f"%{term}%", f"%{term}%", limit),
    )
    following_rows = db.query(
        "SELECT followee_id FROM follows WHERE follower_id=?",
        (user_id,),
    )
    following_ids = {int(r["followee_id"]) for r in following_rows}
    out = []
    for r in rows:
        p = auth_svc.profile_of(r)
        p["is_following"] = int(r["id"]) in following_ids
        out.append(p)
    return out


# Keep config import referenced (MAX sizes live here for now)
_ = config
