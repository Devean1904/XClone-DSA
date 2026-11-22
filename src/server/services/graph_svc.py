"""SocialGraphService — follow/unfollow/suggestions/degrees (FR-030…033)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from src.core_dsa.emitter import TraceEvent
from src.server import config
from src.server.db import connection as db
from src.server.errors import NotFound, Validation
from src.server.state import state
from src.server.services import auth_svc, tweet_svc


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + (
        f"{datetime.now(timezone.utc).microsecond // 1000:03d}Z"
    )


def follow(follower_id: int, followee_id: int) -> dict[str, Any]:
    """Add edges both directions + backfill ≤50 tweets (FR-030, FR-032)."""
    if follower_id == followee_id:
        raise Validation("cannot follow yourself")
    target = auth_svc.get_user_row(followee_id)
    if target is None:
        raise NotFound("user not found")

    existing = db.query_one(
        "SELECT 1 FROM follows WHERE follower_id=? AND followee_id=?",
        (follower_id, followee_id),
    )
    if existing is None:
        db.execute(
            "INSERT INTO follows(follower_id, followee_id, created_at) VALUES(?,?,?)",
            (follower_id, followee_id, _now()),
        )

    state.graph.add_edge(follower_id, followee_id)

    # Backfill up to BACKFILL_LIMIT recent tweets of followee into follower timeline
    rows = db.query(
        "SELECT id FROM tweets WHERE author_id=? ORDER BY id DESC LIMIT ?",
        (followee_id, config.BACKFILL_LIMIT),
    )
    q = state.timeline_for(follower_id)
    for row in reversed(rows):  # chronological push so newest ends up last
        q.enqueue(row["id"], evict_if_full=config.TIMELINE_CAP)

    # Celebrity flag refresh on target
    follower_count = int(db.scalar("SELECT COUNT(*) FROM follows WHERE followee_id=?", (followee_id,)) or 0)
    celeb = 1 if follower_count > config.CELEBRITY_THRESHOLD else 0
    db.execute("UPDATE users SET celebrity=? WHERE id=?", (celeb, followee_id))

    state.emitter.emit(
        TraceEvent(
            interaction="social.follow",
            endpoint="POST /users/{id}/follow",
            block_id="graph.add_edge+backfill",
            code_snippet="graph.add_edge(a, b); timeline[a].enqueue(...backfill)",
            dsa={"type": "Graph", "op": "add_edge", "best": "O(1)", "avg": "O(1)", "worst": "O(1)", "why": "Store directed edge; backfill recent tweets into follower queue (Tree→Queue)."},
            state={"follower": follower_id, "followee": followee_id, "backfilled": len(rows)},
        )
    )
    return {"status": "following", "followee_id": followee_id, "backfilled": len(rows)}


def unfollow(follower_id: int, followee_id: int) -> dict[str, Any]:
    """Remove edges both directions (FR-031). Timeline history kept (ADR-011)."""
    db.execute(
        "DELETE FROM follows WHERE follower_id=? AND followee_id=?",
        (follower_id, followee_id),
    )
    state.graph.remove_edge(follower_id, followee_id)
    state.emitter.emit(
        TraceEvent(
            interaction="social.unfollow",
            endpoint="POST /users/{id}/unfollow",
            block_id="graph.remove_edge",
            code_snippet="graph.remove_edge(a, b)",
            dsa={"type": "Graph", "op": "remove_edge", "best": "O(1)", "avg": "O(1)", "worst": "O(1)", "why": "Drop directed edge; prior timeline entries remain (ADR-011)."},
            state={"follower": follower_id, "followee": followee_id},
        )
    )
    return {"status": "unfollowed", "followee_id": followee_id}


def profile(user_id: int) -> dict[str, Any]:
    """Profile with graph-degree counts (FR-010)."""
    row = auth_svc.get_user_row(user_id)
    if row is None:
        raise NotFound("user not found")
    return auth_svc.profile_of(row)


def suggestions(user_id: int, limit: int = 5) -> list[dict[str, Any]]:
    """Who-to-follow: 2-hop BFS candidates ranked by common-neighbor count (FR-033)."""
    me = set(state.graph.neighbors(user_id))
    candidates: dict[int, int] = {}
    for mid in me:
        for cand in state.graph.neighbors(mid):
            if cand == user_id or cand in me:
                continue
            # common neighbors between me and candidate
            mutual = len(set(state.graph.neighbors(user_id)) & set(state.graph.neighbors(cand)))
            # also count mid as the connecting friend
            score = mutual + 1
            candidates[cand] = candidates.get(cand, 0) + score

    ranked = sorted(candidates.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]
    out = []
    for cand_id, mutual in ranked:
        row = auth_svc.get_user_row(cand_id)
        if row is None:
            continue
        prof = auth_svc.profile_of(row)
        out.append({"user": prof, "mutual": mutual})

    state.emitter.emit(
        TraceEvent(
            interaction="social.suggestions",
            endpoint="GET /suggestions",
            block_id="graph.bfs_depth+rank",
            code_snippet="bfs_depth(u, 2); rank by common_neighbors",
            dsa={"type": "Graph", "op": "bfs_depth", "best": "O(V+E)", "avg": "O(deg²)", "worst": "O(V+E)", "why": "Two-hop friend-of-friend walk ranked by intersection size."},
            state={"candidates": len(out)},
        )
    )
    return out
