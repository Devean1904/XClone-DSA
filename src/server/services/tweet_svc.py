"""TweetService — accept POST /tweets → snowflake id → ingest queue (FR-020…022)."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from src.core_dsa.emitter import TraceEvent
from src.server import config
from src.server.db import connection as db
from src.server.errors import NotFound, Validation
from src.server.ids import next_snowflake
from src.server.state import state

_HASHTAG_RE = re.compile(r"#(\w+)")
_MENTION_RE = re.compile(r"@(\w+)")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + (
        f"{datetime.now(timezone.utc).microsecond // 1000:03d}Z"
    )


def extract_tokens(text: str) -> tuple[list[str], list[str]]:
    """Return (words, hashtags) lowercased from tweet text."""
    words = [w.casefold() for w in re.findall(r"[\w']+", text) if len(w) > 1]
    tags = [t.casefold() for t in _HASHTAG_RE.findall(text)]
    return words, tags


def create(author_id: int, text: str, parent_id: int | None = None) -> dict[str, Any]:
    """Validate, allocate snowflake id, enqueue ingest job. Returns 202 payload."""
    text = (text or "").strip()
    if not text:
        raise Validation("tweet text must not be empty")
    if len(text) > config.TWEET_MAX_LEN:
        raise Validation(f"tweet text must be ≤ {config.TWEET_MAX_LEN} characters")
    if parent_id is not None:
        parent = db.query_one("SELECT id FROM tweets WHERE id=?", (parent_id,))
        if parent is None:
            raise NotFound("parent tweet not found")

    tweet_id = next_snowflake()
    job = {
        "tweet_id": tweet_id,
        "author_id": author_id,
        "text": text,
        "parent_id": parent_id,
        "created_at": _now(),
    }
    state.ingest_q.enqueue(job, evict_if_full=None)

    state.emitter.emit(
        TraceEvent(
            interaction="tweet.accept",
            endpoint="POST /tweets",
            block_id="tweet.enqueue_ingest",
            code_snippet=(
                "def create(author_id, text, parent_id=None):\n"
                "    text = text.strip()\n"
                "    if not text:\n"
                "        raise Validation('tweet text must not be empty')\n"
                "    if len(text) > 280:\n"
                "        raise Validation('tweet text must be ≤ 280 characters')\n"
                "    tweet_id = next_snowflake()      # time-ordered id\n"
                "    job = {\n"
                "        'tweet_id': tweet_id,\n"
                "        'author_id': author_id,\n"
                "        'text': text,\n"
                "        'parent_id': parent_id,\n"
                "        'created_at': _now(),\n"
                "    }\n"
                "    state.ingest_q.enqueue(job)      # FIFO ingest queue — O(1)\n"
                "    # worker later: INSERT tweet → fanout → index → trending\n"
                "    return {'status': 'accepted',\n"
                "            'tweet_id': tweet_id,\n"
                "            'trace_id': get_trace_id()}"
            ),
            dsa={"type": "Queue", "op": "enqueue", "best": "O(1)", "avg": "O(1)", "worst": "O(1)", "why": "Accept job onto FIFO ingest queue; worker drains asynchronously."},
            state={"tweet_id": tweet_id, "author_id": author_id},
        )
    )
    from src.core_dsa.emitter import get_trace_id

    return {"status": "accepted", "tweet_id": tweet_id, "trace_id": get_trace_id()}


def hydrate(tweet_rows: list[Any]) -> list[dict[str, Any]]:
    """Attach author profiles to tweet rows; newest-first by id."""
    if not tweet_rows:
        return []
    author_ids = {row["author_id"] for row in tweet_rows}
    placeholders = ",".join("?" * len(author_ids))
    authors = {
        r["id"]: r
        for r in db.query(f"SELECT * FROM users WHERE id IN ({placeholders})", tuple(author_ids))
    }
    out = []
    for row in sorted(tweet_rows, key=lambda r: r["id"], reverse=True):
        author = authors.get(row["author_id"])
        out.append(
            {
                "id": row["id"],
                "author": {
                    "id": author["id"],
                    "handle": author["handle"],
                    "name": author["name"],
                    "bio": author["bio"],
                    "avatar_url": f"/uploads/{author['avatar_path']}" if author["avatar_path"] else None,
                    "followers": 0,
                    "following": 0,
                    "celebrity": bool(author["celebrity"]),
                },
                "text": row["text"],
                "parent_id": row["parent_id"],
                "created_at": row["created_at"],
            }
        )
    return out


def get_tweet(tweet_id: int) -> dict[str, Any] | None:
    row = db.query_one("SELECT * FROM tweets WHERE id=?", (tweet_id,))
    if row is None:
        return None
    return hydrate([row])[0]
