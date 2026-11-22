"""Seed demo data: 50 users, ≥200 tweets, follow edges (FR-071 / AC-F22-1).

Usage (from repo root):
  .venv/Scripts/python scripts/seed.py --users 50 --tweets 200
  .venv/Scripts/python scripts/seed.py --reset

Demo password for ALL seed users: DemoPass123  (demo only — see SECURITY.md)
Idempotent with --reset; without --reset, refuses if users already exist.
"""

from __future__ import annotations

import argparse
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.server import config  # noqa: E402
from src.server.db import connection as db  # noqa: E402
from src.server.ids import next_snowflake  # noqa: E402
from src.server.security import hash_password  # noqa: E402

DEMO_PASSWORD = "DemoPass123"  # documented demo constant (SECURITY.md §9)

NAMES = [
    "Ada", "Grace", "Alan", "Edsger", "Barbara", "Donald", "Ken", "Linus",
    "Margaret", "Dennis", "Bjarne", "James", "Guido", "Anders", "Brendan",
    "Radia", "Vint", "Tim", "Larry", "Sergey", "Jeff", "Elon", "Sheryl",
    "Susan", "Ginni", "Satya", "Sundar", "Fei", "Yoshua", "Geoffrey",
    "Yann", "Ian", "Vladimir", "Bjarne2", "Leslie", "Frances", "Katherine",
    "Dorothy", "Mary", "Rear", "Jean", "Joan", "Anita", "Karen", "Shafi",
    "Leslie2", "Claude", "John", "Paul", "Richard",
]

TAGS = ["ai", "dsa", "flutter", "python", "graph", "queue", "stack", "tree",
        "avl", "trie", "demo", "xclone", "fastapi", "sqlite", "ws"]

PHRASES = [
    "Working on {tag} for the demo — things are coming together!",
    "Today I learned more about {tag}. Time complexity matters.",
    "Hot take: {tag} makes system design interviews less scary.",
    "Quick note on {tag}: always ask what the constraints are.",
    "Shipping a small {tag} experiment this weekend.",
    "Debugging {tag} edge cases at 2am — classic.",
    "If you understand {tag}, you understand half of CS.",
    "Reading a paper on {tag} right now. Fascinating stuff.",
    "Our team uses {tag} in production (well, demo production).",
    "Reminder: measure before optimizing {tag} code paths.",
]


def _now(offset_s: int = 0) -> str:
    t = datetime.now(timezone.utc)
    return t.strftime("%Y-%m-%dT%H:%M:%S.") + f"{t.microsecond // 1000:03d}Z"


def _reset_db() -> None:
    """Drop all demo tables and re-apply migrations (destructive)."""
    conn = db.get_conn()
    # Drop child tables first, then parents (messages → users; mentions → messages if any)
    for table in ("messages", "notifications", "follows", "tweets", "users", "meta"):
        conn.execute(f"DROP TABLE IF EXISTS {table}")
    conn.commit()
    db.init_schema()


def seed(users_n: int, tweets_n: int, *, reset: bool) -> dict:
    existing = int(db.scalar("SELECT COUNT(*) FROM users") or 0)
    if reset:
        _reset_db()
        existing = 0
    elif existing > 0:
        print(f"DB already has {existing} users. Use --reset to wipe and re-seed.")
        return {"users": existing, "tweets": int(db.scalar("SELECT COUNT(*) FROM tweets") or 0), "follows": int(db.scalar("SELECT COUNT(*) FROM follows") or 0), "skipped": True}

    rng = random.Random(42)
    password_hash = hash_password(DEMO_PASSWORD)
    created = _now()

    user_ids: list[int] = []
    handles: list[str] = []
    for i in range(users_n):
        name = NAMES[i % len(NAMES)]
        handle = f"user{i:02d}" if i >= len(NAMES) else f"{name.lower()}{i}"
        handle = handle[:15]
        cur = db.execute(
            "INSERT INTO users(handle, name, bio, password_hash, celebrity, created_at) "
            "VALUES(?, ?, ?, ?, 0, ?)",
            (
                handle,
                name,
                f"{name} · demo seed account",
                password_hash,
                created,
            ),
        )
        user_ids.append(int(cur.lastrowid))
        handles.append(handle)

    # follow edges: each user follows ~6 others (hub user0 more popular)
    follows = 0
    for i, uid in enumerate(user_ids):
        targets = set()
        # everyone follows the hub (user0) for a dense demo graph
        if i != 0:
            targets.add(user_ids[0])
        while len(targets) < 6:
            t = rng.randrange(users_n)
            if user_ids[t] != uid:
                targets.add(user_ids[t])
        for tid in targets:
            db.execute(
                "INSERT OR IGNORE INTO follows(follower_id, followee_id, created_at) VALUES(?,?,?)",
                (uid, tid, created),
            )
            follows += 1

    # tweets with hashtags for trending + tokens for trie
    tweet_ids: list[int] = []
    for i in range(tweets_n):
        author = user_ids[i % users_n]
        tag = TAGS[i % len(TAGS)]
        phrase = PHRASES[i % len(PHRASES)].format(tag=tag)
        extra = f" #{tag}" if i % 3 == 0 else ""
        text = (phrase + extra)[:280]
        tid = next_snowflake()
        # slightly stagger created_at for ordering demos
        db.execute(
            "INSERT OR REPLACE INTO tweets(id, author_id, text, parent_id, created_at) VALUES(?,?,?,?,?)",
            (tid, author, text, None, created),
        )
        tweet_ids.append(tid)

    # mark hub as non-celebrity (threshold is 1000); keep flag consistent
    db.execute("UPDATE users SET celebrity=0")

    # rebuild in-memory structures so a subsequent in-process server sees data
    from src.server.reindex import rebuild_from_db

    summary = rebuild_from_db()
    result = {
        "users": int(db.scalar("SELECT COUNT(*) FROM users") or 0),
        "tweets": int(db.scalar("SELECT COUNT(*) FROM tweets") or 0),
        "follows": int(db.scalar("SELECT COUNT(*) FROM follows") or 0),
        "password": DEMO_PASSWORD,
        "login_hint": f"user00 / {DEMO_PASSWORD}",
        "rebuild": summary,
    }
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="XClone-DSA demo seed")
    parser.add_argument("--users", type=int, default=50)
    parser.add_argument("--tweets", type=int, default=200)
    parser.add_argument("--reset", action="store_true", help="drop tables and re-seed (destructive)")
    args = parser.parse_args(argv)

    db.init_schema()
    result = seed(args.users, args.tweets, reset=args.reset)
    print(result)
    if result.get("skipped"):
        return 0
    if result["users"] < args.users or result["tweets"] < args.tweets:
        print("WARNING: counts below requested minimums", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
