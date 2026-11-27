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
            code_snippet=(
                "def follow(follower_id, followee_id):\n"
                "    if follower_id == followee_id:\n"
                "        raise Validation('cannot follow yourself')\n"
                "    db.execute('INSERT INTO follows(follower_id, followee_id, ...)'\n"
                "               'VALUES(?,?,?)', (...))\n"
                "    state.graph.add_edge(follower_id, followee_id)   # O(1)\n"
                "    # backfill: push ≤50 recent tweets into follower's queue\n"
                "    rows = db.query(\n"
                "        'SELECT id FROM tweets WHERE author_id=? '\n"
                "        'ORDER BY id DESC LIMIT ?',\n"
                "        (followee_id, BACKFILL_LIMIT))\n"
                "    q = state.timeline_for(follower_id)\n"
                "    for row in reversed(rows):        # chronological push\n"
                "        q.enqueue(row['id'], evict_if_full=800)   # O(1)\n"
                "    # refresh celebrity flag if followers > 1000\n"
                "    follower_count = db.scalar(\n"
                "        'SELECT COUNT(*) FROM follows WHERE followee_id=?',\n"
                "        (followee_id,))\n"
                "    celeb = 1 if follower_count > 1000 else 0\n"
                "    db.execute('UPDATE users SET celebrity=? WHERE id=?',\n"
                "               (celeb, followee_id))"
            ),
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
            code_snippet=(
                "def unfollow(follower_id, followee_id):\n"
                "    db.execute('DELETE FROM follows '\n"
                "               'WHERE follower_id=? AND followee_id=?',\n"
                "               (follower_id, followee_id))\n"
                "    state.graph.remove_edge(follower_id, followee_id)  # O(1)\n"
                "    # timeline history kept (ADR-011): previously pushed\n"
                "    # entries remain until cap eviction"
            ),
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


def update_profile(
    user_id: int, *, name: str | None = None, bio: str | None = None
) -> dict[str, Any]:
    """Edit own profile fields (name/bio) on the graph vertex (FR-010)."""
    row = auth_svc.get_user_row(user_id)
    if row is None:
        raise NotFound("user not found")
    sets: list[str] = []
    params: list[Any] = []
    if name is not None:
        name = name.strip()
        if not name or len(name) > 50:
            raise Validation("name must be 1-50 characters")
        sets.append("name=?")
        params.append(name)
    if bio is not None:
        bio = bio.strip()
        if len(bio) > 160:
            raise Validation("bio must be ≤ 160 characters")
        sets.append("bio=?")
        params.append(bio)
    if not sets:
        raise Validation("nothing to update")
    params.append(user_id)
    db.execute(f"UPDATE users SET {', '.join(sets)} WHERE id=?", tuple(params))

    state.emitter.emit(
        TraceEvent(
            interaction="profile.update",
            endpoint="PATCH /users/me",
            block_id="graph.update_vertex",
            code_snippet=(
                "def update_profile(user_id, *, name=None, bio=None):\n"
                "    row = get_user_row(user_id)          # graph vertex lookup\n"
                "    if row is None:\n"
                "        raise NotFound('user not found')\n"
                "    sets, params = [], []\n"
                "    if name is not None:\n"
                "        name = name.strip()\n"
                "        if not 1 <= len(name) <= 50:\n"
                "            raise Validation('name must be 1-50 characters')\n"
                "        sets.append('name=?'); params.append(name)\n"
                "    if bio is not None:\n"
                "        bio = bio.strip()\n"
                "        if len(bio) > 160:\n"
                "            raise Validation('bio must be ≤ 160 characters')\n"
                "        sets.append('bio=?'); params.append(bio)\n"
                "    if not sets:\n"
                "        raise Validation('nothing to update')\n"
                "    params.append(user_id)\n"
                "    db.execute(f\"UPDATE users SET {', '.join(sets)} WHERE id=?\",\n"
                "               tuple(params))            # mutate vertex attributes\n"
                "    return profile_of(get_user_row(user_id))"
            ),
            dsa={
                "type": "Graph",
                "op": "update_vertex",
                "best": "O(1)",
                "avg": "O(1)",
                "worst": "O(1)",
                "why": "Update attributes (name/bio) on an existing graph vertex by id.",
            },
            state={"user_id": user_id, "fields": [s.split("?")[0] for s in sets]},
        )
    )
    updated = auth_svc.get_user_row(user_id)
    assert updated is not None
    return auth_svc.profile_of(updated)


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
            code_snippet=(
                "def suggestions(user_id, limit=5):\n"
                "    me = set(state.graph.neighbors(user_id))   # people I follow\n"
                "    candidates = {}\n"
                "    for mid in me:                      # my followees\n"
                "        for cand in state.graph.neighbors(mid):\n"
                "            # 2-hop: friend-of-friend (excl. self + already following)\n"
                "            if cand == user_id or cand in me:\n"
                "                continue\n"
                "            mutual = len(\n"
                "                set(state.graph.neighbors(user_id))\n"
                "                & set(state.graph.neighbors(cand)))\n"
                "            score = mutual + 1         # rank by common neighbors\n"
                "            candidates[cand] = \\\n"
                "                candidates.get(cand, 0) + score\n"
                "    ranked = sorted(candidates.items(),\n"
                "                    key=lambda kv: (-kv[1], kv[0]))[:limit]\n"
                "    return [profile_of(cand) for cand, _ in ranked]"
            ),
            dsa={"type": "Graph", "op": "bfs_depth", "best": "O(V+E)", "avg": "O(deg²)", "worst": "O(V+E)", "why": "Two-hop friend-of-friend walk ranked by intersection size."},
            state={"candidates": len(out)},
        )
    )
    return out
