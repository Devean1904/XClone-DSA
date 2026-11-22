"""TimelineService — queue peek + celebrity fan-in merge (FR-023, FR-024, FR-040)."""

from __future__ import annotations

from typing import Any

from src.core_dsa.emitter import TraceEvent
from src.server import config
from src.server.db import connection as db
from src.server.services import tweet_svc
from src.server.state import state


def get_home(user_id: int, limit: int = 40) -> list[dict[str, Any]]:
    """Newest-first home timeline: own queue + celebrity merge, ordered by id desc."""
    limit = max(1, min(limit, 100))
    q = state.timeline_for(user_id)
    # Snapshot queue contents: need actual ids — extend queue peek via internal deque
    queued: list[int] = list(q._items)  # ids pushed by fanout/backfill

    # Celebrity fan-in: recent tweets from followed celebrities (FR-024)
    celebrity_ids = [
        row["id"]
        for row in db.query(
            "SELECT u.id FROM users u JOIN follows f ON f.followee_id=u.id "
            "WHERE f.follower_id=? AND u.celebrity=1",
            (user_id,),
        )
    ]
    celeb_ids: list[int] = []
    if celebrity_ids:
        placeholders = ",".join("?" * len(celebrity_ids))
        celeb_rows = db.query(
            f"SELECT id FROM tweets WHERE author_id IN ({placeholders}) ORDER BY id DESC LIMIT ?",
            (*celebrity_ids, limit * 2),
        )
        celeb_ids = [r["id"] for r in celeb_rows]

    merged = sorted(set(queued) | set(celeb_ids), reverse=True)[: limit * 3]

    state.emitter.emit(
        TraceEvent(
            interaction="timeline.read",
            endpoint="GET /timeline",
            block_id="queue.peek+celebrity.merge",
            code_snippet="ids = timeline.peek(); ids = merge(ids, celebrity_fan_in)",
            dsa={"type": "Queue", "op": "peek", "best": "O(1)", "avg": "O(k)", "worst": "O(k)", "why": "Read pushed ids then merge celebrity tweets at read time (fan-in)."},
            state={"queued": len(queued), "celebrity_authors": len(celebrity_ids), "merged": len(merged)},
        )
    )

    if not merged:
        return []
    rows: list[Any] = []
    chunk = 100
    for i in range(0, len(merged), chunk):
        part = merged[i : i + chunk]
        placeholders = ",".join("?" * len(part))
        rows.extend(db.query(f"SELECT * FROM tweets WHERE id IN ({placeholders})", part))
    return tweet_svc.hydrate(rows)[:limit]
