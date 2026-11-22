"""Seed script tests — AC-F22-1 (50 users, ≥200 tweets, follows, idempotent)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_seed_creates_minimums(tmp_path, monkeypatch) -> None:
    from src.server.db import connection as db
    from src.server.state import reset_state

    db.set_db_path(tmp_path / "seed_test.db")
    db.init_schema()
    reset_state()

    from scripts.seed import DEMO_PASSWORD, seed

    result = seed(50, 200, reset=False)
    assert result["users"] == 50
    assert result["tweets"] >= 200
    assert result["follows"] > 0
    assert result["password"] == DEMO_PASSWORD

    # AC-F22-1: without --reset, re-run skips (idempotent)
    again = seed(50, 200, reset=False)
    assert again.get("skipped") is True
    assert again["users"] == 50

    db.close_conn()


def test_seed_reset_is_idempotent(tmp_path) -> None:
    from src.server.db import connection as db
    from src.server.state import reset_state

    db.set_db_path(tmp_path / "seed_reset.db")
    db.init_schema()
    reset_state()

    from scripts.seed import seed

    r1 = seed(10, 30, reset=True)
    r2 = seed(10, 30, reset=True)
    assert r1["users"] == 10
    assert r2["users"] == 10
    assert r2["tweets"] == 30  # not doubled
    assert int(db.scalar("SELECT COUNT(*) FROM users") or 0) == 10
    db.close_conn()


def test_rebuild_populates_structures(tmp_path) -> None:
    from src.server.db import connection as db
    from src.server.state import reset_state, state

    db.set_db_path(tmp_path / "seed_rebuild.db")
    db.init_schema()
    reset_state()

    from scripts.seed import seed
    from src.server.reindex import rebuild_from_db

    seed(12, 40, reset=True)
    summary = rebuild_from_db()
    assert summary["users"] == 12
    assert summary["tweets"] == 40
    assert summary["graph_vertices"] == 12
    assert summary["avl_size"] > 0
    # at least one timeline non-empty (hub has many followers)
    assert any(len(q) > 0 for q in state.timelines.values())
    db.close_conn()
