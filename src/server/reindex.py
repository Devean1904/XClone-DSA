"""Rebuild in-memory DSA structures from SQLite (boot / after seed)."""

from __future__ import annotations

import logging
import re
from typing import Any

from src.core_dsa import AVLTree, Graph, Trie
from src.server import config
from src.server.db import connection as db
from src.server.state import state

logger = logging.getLogger(__name__)

_TOKEN_RE = re.compile(r"[\w']+")
_TAG_RE = re.compile(r"#(\w+)")


def rebuild_from_db(*, max_tweet_index: int = 5000, timeline_cap: int | None = None) -> dict[str, Any]:
    """Load graph, timelines, search trie, and trending AVL from DB.

    Safe to call multiple times (replaces structures, then reloads). Returns count summary.
    """
    cap = timeline_cap if timeline_cap is not None else config.TIMELINE_CAP
    # replace (structures have no clear(); fresh instances avoid residual edges)
    state.graph = Graph("social", state.emitter)
    state.search_trie = Trie("search", state.emitter)
    state.trending_avl = AVLTree("trending", state.emitter)
    state.timelines.clear()

    users = db.query("SELECT id, celebrity FROM users")
    for u in users:
        state.graph.add_vertex(int(u["id"]))

    follows = db.query("SELECT follower_id, followee_id FROM follows")
    for f in follows:
        state.graph.add_edge(int(f["follower_id"]), int(f["followee_id"]))

    tweets = db.query(
        "SELECT id, author_id, text FROM tweets ORDER BY id ASC LIMIT ?",
        (max_tweet_index,),
    )

    celebrity_ids = {int(u["id"]) for u in users if u["celebrity"]}
    followers_of: dict[int, list[int]] = {}
    for f in follows:
        followers_of.setdefault(int(f["followee_id"]), []).append(int(f["follower_id"]))

    for t in tweets:
        tid = int(t["id"])
        aid = int(t["author_id"])
        text = str(t["text"] or "")

        if aid not in celebrity_ids:
            recipients = set(followers_of.get(aid, ()))
            recipients.add(aid)
            for fid in recipients:
                state.timeline_for(fid).enqueue(tid, evict_if_full=cap)

        words = [w.casefold() for w in _TOKEN_RE.findall(text) if len(w) > 1]
        tags = [tcase.casefold() for tcase in _TAG_RE.findall(text)]
        for w in set(words):
            state.search_trie.insert(w, tid)
        for tag in set(tags):
            state.search_trie.insert(f"#{tag}", tid)
        for tag in set(tags):
            cur = state.trending_avl.get(tag) or 0.0
            state.trending_avl.upsert(tag, cur + 1.0)
        for w in set(words):
            cur = state.trending_avl.get(w) or 0.0
            state.trending_avl.upsert(w, cur + 0.25)

    summary = {
        "users": len(users),
        "follows": len(follows),
        "tweets": len(tweets),
        "timelines": len(state.timelines),
        "avl_size": len(state.trending_avl),
        "graph_vertices": len(users),
    }
    logger.info("rebuild_from_db: %s", summary)
    return summary
