"""AuthService — signup/login (FR-001…004)."""

from __future__ import annotations

import re
import sqlite3
from datetime import datetime, timezone
from typing import Any

from src.core_dsa.emitter import TraceEvent
from src.server import config
from src.server.errors import Conflict, Unauthorized, Validation
from src.server.db import connection as db
from src.server.security import create_token, hash_password, verify_password
from src.server.state import state

_HANDLE_RE = re.compile(r"^[a-zA-Z0-9_]{3,15}$")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + (
        f"{datetime.now(timezone.utc).microsecond // 1000:03d}Z"
    )


def _profile(row: sqlite3.Row) -> dict[str, Any]:
    follower_count = db.scalar(
        "SELECT COUNT(*) FROM follows WHERE followee_id=?", (row["id"],)
    )
    following_count = db.scalar(
        "SELECT COUNT(*) FROM follows WHERE follower_id=?", (row["id"],)
    )
    return {
        "id": row["id"],
        "handle": row["handle"],
        "name": row["name"],
        "bio": row["bio"],
        "avatar_url": f"/uploads/{row['avatar_path']}" if row["avatar_path"] else None,
        "followers": int(follower_count or 0),
        "following": int(following_count or 0),
        "celebrity": bool(row["celebrity"]),
    }


def get_user_row(user_id: int) -> sqlite3.Row | None:
    return db.query_one("SELECT * FROM users WHERE id=?", (user_id,))


def get_user_by_handle(handle: str) -> sqlite3.Row | None:
    return db.query_one("SELECT * FROM users WHERE handle=?", (handle.lower(),))


def profile_of(row: sqlite3.Row) -> dict[str, Any]:
    return _profile(row)


def signup(handle: str, name: str, password: str) -> dict[str, Any]:
    """Create account; init graph vertex + empty timeline queue; return token+user."""
    handle = (handle or "").strip()
    name = (name or "").strip()
    if not _HANDLE_RE.match(handle):
        raise Validation("handle must be 3-15 chars: letters, digits, underscore")
    if not name or len(name) > 50:
        raise Validation("name must be 1-50 characters")
    if not password or not (8 <= len(password) <= 128):
        raise Validation("password must be 8-128 characters")

    handle_l = handle.lower()
    if get_user_by_handle(handle_l) is not None:
        raise Conflict("handle already taken")

    password_hash = hash_password(password)
    created = _now()
    try:
        cur = db.execute(
            "INSERT INTO users(handle, name, bio, password_hash, celebrity, created_at) "
            "VALUES(?, ?, '', ?, 0, ?)",
            (handle_l, name, password_hash, created),
        )
    except sqlite3.IntegrityError as exc:
        raise Conflict("handle already taken") from exc
    user_id = int(cur.lastrowid)

    # FR-004: empty Graph vertex + empty timeline queue
    state.graph.add_vertex(user_id)
    state.timeline_for(user_id)

    state.emitter.emit(
        TraceEvent(
            interaction="auth.signup",
            endpoint="POST /auth/signup",
            block_id="auth.init_structures",
            code_snippet=(
                "def signup(handle, name, password):\n"
                "    ...  # validate, hash password, INSERT INTO users ...\n"
                "    user_id = int(cur.lastrowid)\n"
                "    # FR-004: initialize per-user DSA structures\n"
                "    state.graph.add_vertex(user_id)    # graph vertex — O(1)\n"
                "    state.timeline_for(user_id)       # get-or-create FIFO queue\n"
                "    # state.timeline_for does:\n"
                "    #   q = state.timelines.get(user_id)\n"
                "    #   if q is None:\n"
                "    #       q = TQueue(f'timeline:{user_id}', emitter)  # O(1)\n"
                "    #       state.timelines[user_id] = q\n"
                "    #   return q\n"
                "    token = create_token(user_id, handle_l, secret)\n"
                "    return {'token': token, 'user': profile(row)}"
            ),
            dsa={"type": "Frame", "op": "signup", "best": "O(1)", "avg": "O(1)", "worst": "O(1)", "why": "Initialize per-user graph vertex and timeline queue."},
            state={"user_id": user_id, "handle": handle_l},
        )
    )

    token = create_token(user_id, handle_l, state.jwt_secret or config.get_jwt_secret())
    row = get_user_row(user_id)
    assert row is not None
    return {"token": token, "user": _profile(row)}


def login(handle: str, password: str) -> dict[str, Any]:
    """Verify credentials; return token+user. Raises Unauthorized on bad login."""
    handle_l = (handle or "").strip().lower()
    row = get_user_by_handle(handle_l)
    if row is None or not verify_password(password or "", row["password_hash"]):
        raise Unauthorized("invalid handle or password")
    token = create_token(row["id"], row["handle"], state.jwt_secret or config.get_jwt_secret())
    return {"token": token, "user": _profile(row)}


def authenticate(token: str) -> dict[str, Any]:
    """Decode JWT → user row; raises Unauthorized."""
    from src.server.security import decode_token

    payload = decode_token(token, state.jwt_secret or config.get_jwt_secret())
    if payload is None:
        raise Unauthorized("invalid or expired token")
    row = get_user_row(int(payload["sub"]))
    if row is None:
        raise Unauthorized("user not found")
    return {"id": row["id"], "handle": row["handle"], "row": row}
