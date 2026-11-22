"""SearchService + TrendingService — Trie search/suggest + AVL trending (FR-041…043)."""

from __future__ import annotations

import time
from typing import Any

from src.core_dsa.emitter import TraceEvent
from src.server.services import tweet_svc
from src.server.state import state


def search(q: str, limit: int = 20) -> list[dict[str, Any]]:
    """Tweets whose indexed tokens match query (exact token or prefix)."""
    q = (q or "").strip().casefold()
    if not q:
        return []
    limit = max(1, min(limit, 100))

    ids: list[int] = []
    # Exact token postings first
    ids.extend(state.search_trie.postings(q))
    if q.startswith("#"):
        ids.extend(state.search_trie.postings(q))
    else:
        ids.extend(state.search_trie.postings(f"#{q}"))

    # Prefix completions → union their postings
    for word in state.search_trie.prefix_search(q, limit=10):
        for tid in state.search_trie.postings(word):
            if tid not in ids:
                ids.append(tid)

    # Dedupe preserving order, cap
    seen: set[int] = set()
    ordered: list[int] = []
    for tid in ids:
        if tid not in seen:
            seen.add(tid)
            ordered.append(tid)
    ordered = ordered[: limit * 3]

    state.emitter.emit(
        TraceEvent(
            interaction="search.query",
            endpoint="GET /search",
            block_id="trie.postings+hydrate",
            code_snippet="ids = trie.postings(q) + prefix_search(q)",
            dsa={"type": "Trie", "op": "postings", "best": "O(len)", "avg": "O(len + out)", "worst": "O(N)", "why": "Lookup posting lists along the query path; hydrate matching tweets."},
            state={"q": q, "matches": len(ordered)},
        )
    )

    if not ordered:
        return []
    from src.server.db import connection as db

    rows: list[Any] = []
    chunk = 100
    for i in range(0, len(ordered), chunk):
        part = ordered[i : i + chunk]
        placeholders = ",".join("?" * len(part))
        rows.extend(db.query(f"SELECT * FROM tweets WHERE id IN ({placeholders})", part))
    return tweet_svc.hydrate(rows)[:limit]


def suggest(q: str, limit: int = 10) -> list[str]:
    """Autocomplete words in O(len(q)) walk + DFS collect."""
    q = (q or "").strip().casefold()
    if not q:
        return []
    limit = max(1, min(limit, 10))
    started = time.perf_counter()
    results = state.search_trie.prefix_search(q, limit=limit)
    elapsed_ms = (time.perf_counter() - started) * 1000

    state.emitter.emit(
        TraceEvent(
            interaction="search.suggest",
            endpoint="GET /suggest",
            block_id="trie.prefix_search",
            code_snippet="words = trie.prefix_search(q, limit=10)",
            dsa={"type": "Trie", "op": "prefix_search", "best": "O(len)", "avg": "O(len + out)", "worst": "O(N)", "why": "Walk to prefix node then DFS completions (FR-042)."},
            state={"q": q, "count": len(results), "elapsed_ms": round(elapsed_ms, 3)},
        )
    )
    return results


def trending(k: int = 10) -> list[dict[str, Any]]:
    """Top-k topics by score from AVL (FR-043)."""
    k = max(1, min(k, 50))
    pairs = state.trending_avl.top_k(k)
    state.emitter.emit(
        TraceEvent(
            interaction="trending.top",
            endpoint="GET /trending",
            block_id="avl.top_k",
            code_snippet="topics = avl.top_k(10)",
            dsa={"type": "AVL", "op": "top_k", "best": "O(log n + k)", "avg": "O(n log n)", "worst": "O(n log n)", "why": "Read highest scores from balanced tree for trending board (FR-043)."},
            state={"k": k, "count": len(pairs)},
        )
    )
    return [{"topic": t, "score": s} for t, s in pairs]
