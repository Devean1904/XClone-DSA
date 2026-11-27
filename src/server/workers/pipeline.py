"""Worker threads: Ingest → Fanout → Index → Trending (ADR-005)."""

from __future__ import annotations

import logging
import re
import threading
import time
from typing import Any

from src.core_dsa.emitter import TraceEvent
from src.server import config
from src.server.db import connection as db
from src.server.state import state
from src.server.workers.runtime import stop_event

logger = logging.getLogger(__name__)

_TOKEN_RE = re.compile(r"[\w']+")
_TAG_RE = re.compile(r"#(\w+)")

_threads: list[threading.Thread] = []


def _spawn(target, name: str) -> threading.Thread:
    t = threading.Thread(target=target, name=name, daemon=True)
    t.start()
    _threads.append(t)
    return t


def start_workers() -> None:
    """Launch the four pipeline worker threads once."""
    global _threads
    if _threads:
        return
    stop_event().clear()
    _threads = [
        _spawn(_ingest_loop, "ingest-worker"),
        _spawn(_fanout_loop, "fanout-worker"),
        _spawn(_index_loop, "index-worker"),
        _spawn(_trending_loop, "trending-worker"),
    ]
    logger.info("started %d workers", len(_threads))


def stop_workers() -> None:
    stop_event().set()
    for t in _threads:
        t.join(timeout=1.0)
    _threads.clear()


def drain_sync(max_jobs: int = 500, timeout: float = 2.0) -> int:
    """Process pending jobs synchronously (tests). Returns jobs handled."""
    deadline = time.time() + timeout
    handled = 0
    while handled < max_jobs and time.time() < deadline:
        job = _try_dequeue(state.ingest_q)
        if job is None:
            if state.fanout_q and len(state.fanout_q) == 0 and state.index_q and len(state.index_q) == 0:
                break
            # still try fanout/index directly
            if not _drain_one():
                break
            continue
        _process_ingest(job)
        handled += 1
        while _drain_one():
            handled += 1
    # final sweep
    while _drain_one():
        handled += 1
    return handled


def _try_dequeue(q) -> Any | None:
    try:
        return q.dequeue()
    except Exception:
        return None


def _drain_one() -> bool:
    """Run one pending job from fanout/index/trending queues. True if did work."""
    for q, fn in (
        (state.fanout_q, _process_fanout),
        (state.index_q, _process_index),
        (state.trending_q, _process_trending),
    ):
        job = _try_dequeue(q)
        if job is not None:
            fn(job)
            return True
    return False


def _ingest_loop() -> None:
    while not stop_event().is_set() and not state.stopped:
        job = _try_dequeue(state.ingest_q)
        if job is None:
            time.sleep(0.005)
            continue
        try:
            _process_ingest(job)
        except Exception:
            logger.exception("ingest failed")


def _fanout_loop() -> None:
    while not stop_event().is_set() and not state.stopped:
        job = _try_dequeue(state.fanout_q)
        if job is None:
            time.sleep(0.005)
            continue
        try:
            _process_fanout(job)
        except Exception:
            logger.exception("fanout failed")


def _index_loop() -> None:
    while not stop_event().is_set() and not state.stopped:
        job = _try_dequeue(state.index_q)
        if job is None:
            time.sleep(0.005)
            continue
        try:
            _process_index(job)
        except Exception:
            logger.exception("index failed")


def _trending_loop() -> None:
    while not stop_event().is_set() and not state.stopped:
        job = _try_dequeue(state.trending_q)
        if job is None:
            time.sleep(0.005)
            continue
        try:
            _process_trending(job)
        except Exception:
            logger.exception("trending failed")


def _process_ingest(job: dict[str, Any]) -> None:
    """Store tweet row; enqueue fanout + index + trending jobs."""
    db.execute(
        "INSERT OR REPLACE INTO tweets(id, author_id, text, parent_id, created_at) VALUES(?,?,?,?,?)",
        (job["tweet_id"], job["author_id"], job["text"], job.get("parent_id"), job["created_at"]),
    )
    state.fanout_q.enqueue(
        {"tweet_id": job["tweet_id"], "author_id": job["author_id"], "text": job["text"]}
    )
    state.index_q.enqueue(
        {"tweet_id": job["tweet_id"], "text": job["text"]}
    )
    state.emitter.emit(
        TraceEvent(
            interaction="pipeline.ingest",
            endpoint="worker:ingest",
            block_id="ingest.store",
            code_snippet=(
                "def _process_ingest(job):\n"
                "    # store the tweet row (id is snowflake — time-ordered)\n"
                "    db.execute(\n"
                "        'INSERT OR REPLACE INTO tweets(id, author_id, text, '\n"
                "        'parent_id, created_at) VALUES(?,?,?,?,?)',\n"
                "        (job['tweet_id'], job['author_id'], job['text'],\n"
                "         job.get('parent_id'), job['created_at']))\n"
                "    # fan-out stage: push to follower timelines\n"
                "    state.fanout_q.enqueue(\n"
                "        {'tweet_id': job['tweet_id'],\n"
                "         'author_id': job['author_id'],\n"
                "         'text': job['text']})              # O(1)\n"
                "    # index stage: build trie + trending scores\n"
                "    state.index_q.enqueue(\n"
                "        {'tweet_id': job['tweet_id'], 'text': job['text']})  # O(1)"
            ),
            dsa={"type": "Queue", "op": "dequeue", "best": "O(1)", "avg": "O(1)", "worst": "O(1)", "why": "Pop job from ingest FIFO; fan out to downstream queues."},
            state={"tweet_id": job["tweet_id"]},
        )
    )


def _process_fanout(job: dict[str, Any]) -> None:
    """Push tweet id to follower timelines unless author is celebrity."""
    author_id = job["author_id"]
    tweet_id = job["tweet_id"]

    row = db.query_one("SELECT celebrity FROM users WHERE id=?", (author_id,))
    celebrity = bool(row and row["celebrity"])

    followers = db.query(
        "SELECT follower_id FROM follows WHERE followee_id=?", (author_id,)
    )
    follower_ids = [r["follower_id"] for r in followers]

    if celebrity:
        # FR-024: skip push; fan-in at read time
        state.emitter.emit(
            TraceEvent(
                interaction="pipeline.fanout.celebrity_skip",
                endpoint="worker:fanout",
                block_id="fanout.skip",
                code_snippet=(
                    "def _process_fanout(job):\n"
                    "    row = db.query_one(\n"
                    "        'SELECT celebrity FROM users WHERE id=?',\n"
                    "        (job['author_id'],))\n"
                    "    celebrity = bool(row and row['celebrity'])\n"
                    "    followers = db.query(\n"
                    "        'SELECT follower_id FROM follows WHERE followee_id=?',\n"
                    "        (job['author_id'],))\n"
                    "    if celebrity:\n"
                    "        # FR-024: >1000 followers → SKIP push (O(1))\n"
                    "        # readers fan-in celebrity tweets at timeline read\n"
                    "        return\n"
                    "    # else: push path (see fanout.push)"
                ),
                dsa={"type": "Queue", "op": "skip", "best": "O(1)", "avg": "O(1)", "worst": "O(1)", "why": "Celebrity (>1000 followers): readers merge at timeline read."},
                state={"tweet_id": tweet_id, "followers": len(follower_ids)},
            )
        )
        return

    recipients = set(follower_ids)
    recipients.add(author_id)
    for fid in recipients:
        q = state.timeline_for(fid)
        q.enqueue(tweet_id, evict_if_full=config.TIMELINE_CAP)

    state.emitter.emit(
        TraceEvent(
            interaction="pipeline.fanout",
            endpoint="worker:fanout",
            block_id="fanout.push",
            code_snippet=(
                "def _process_fanout(job):\n"
                "    ...\n"
                "    for fid in follower_ids:            # F followers\n"
                "        q = state.timeline_for(fid)     # per-user FIFO\n"
                "        q.enqueue(tweet_id,\n"
                "                  evict_if_full=800)    # cap 800 → evict oldest\n"
                "    # cost: O(1) per follower, O(F) total\n"
                "    # eviction keeps each timeline ≤ 800 ids (FR-023)"
            ),
            dsa={"type": "Queue", "op": "enqueue", "best": "O(1)", "avg": "O(1)/follower", "worst": "O(F)", "why": "Push id to each follower queue; cap 800 evicts oldest (FR-023)."},
            state={"tweet_id": tweet_id, "pushed_to": len(follower_ids)},
        )
    )


def _process_index(job: dict[str, Any]) -> None:
    """Tokenize → Trie.insert; hashtags → AVL.upsert (FR-025, FR-026)."""
    text = job["text"]
    tweet_id = job["tweet_id"]
    words = [w.casefold() for w in _TOKEN_RE.findall(text) if len(w) > 1]
    tags = [t.casefold() for t in _TAG_RE.findall(text)]

    for w in set(words):
        state.search_trie.insert(w, tweet_id)
    for t in set(tags):
        state.search_trie.insert(f"#{t}", tweet_id)

    state.emitter.emit(
        TraceEvent(
            interaction="pipeline.index",
            endpoint="worker:index",
            block_id="index.trie_insert",
            code_snippet=(
                "def _process_index(job):\n"
                "    text = job['text']\n"
                "    words = [w.casefold()\n"
                "             for w in TOKEN_RE.findall(text) if len(w) > 1]\n"
                "    tags = [t.casefold() for t in TAG_RE.findall(text)]\n"
                "    for w in set(words):                # index each unique word\n"
                "        state.search_trie.insert(w, tweet_id)      # O(len)\n"
                "    for t in set(tags):                 # index '#hashtag' too\n"
                "        state.search_trie.insert(f'#{t}', tweet_id)\n"
                "    # trending scores: hashtag +1.0, word +0.25\n"
                "    for t in set(tags):\n"
                "        cur = state.trending_avl.get(t) or 0.0    # O(log n)\n"
                "        state.trending_avl.upsert(t, cur + 1.0)    # O(log n)"
            ),
            dsa={"type": "Trie", "op": "insert", "best": "O(len)", "avg": "O(len)", "worst": "O(len)", "why": "Index tokens for search/autocomplete (FR-025)."},
            state={"tweet_id": tweet_id, "tokens": len(set(words)), "tags": tags},
        )
    )

    # Topic scores for trending: hashtags +1, plain words +0.25 (demo heuristic)
    for t in set(tags):
        current = state.trending_avl.get(t) or 0.0
        state.trending_avl.upsert(t, current + 1.0)
        state.trending_q.enqueue({"topic": t, "delta": 1.0})
    for w in set(words):
        if w.startswith("#"):
            continue
        current = state.trending_avl.get(w) or 0.0
        state.trending_avl.upsert(w, current + 0.25)


def _process_trending(job: dict[str, Any]) -> None:
    """Merge trending deltas into AVL (FR-043 support)."""
    topic = job.get("topic")
    delta = float(job.get("delta", 0.0))
    if not topic:
        return
    current = state.trending_avl.get(topic) or 0.0
    # already applied at index time; this worker re-emits a trace marker
    state.emitter.emit(
        TraceEvent(
            interaction="pipeline.trending",
            endpoint="worker:trending",
            block_id="trending.avl_upsert",
            code_snippet=(
                "def _process_trending(job):\n"
                "    topic = job['topic']\n"
                "    delta = float(job.get('delta', 0.0))\n"
                "    current = state.trending_avl.get(topic) or 0.0\n"
                "    # upsert = BST insert/update + rebalance — O(log n)\n"
                "    state.trending_avl.upsert(topic, current + delta)\n"
                "    # read later via top_k: in-order collect + sort + slice"
            ),
            dsa={"type": "AVL", "op": "upsert", "best": "O(log n)", "avg": "O(log n)", "worst": "O(log n)", "why": "Rebalance topic scores for trending board (FR-026)."},
            state={"topic": topic, "score": current, "delta": delta},
        )
    )
