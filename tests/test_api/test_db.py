"""TC-DB tests — migrations and schema."""

from __future__ import annotations

from src.server.db import connection as db


def test_migrations_apply(temp_db) -> None:
    """TC-DB-001: schema_version=1; FK check clean."""
    assert db.schema_version() == 2
    fk = db.query("PRAGMA foreign_key_check")
    assert fk == []


def test_schema_tables_exist(temp_db) -> None:
    tables = {
        row["name"]
        for row in db.query("SELECT name FROM sqlite_master WHERE type='table'")
    }
    assert {"users", "tweets", "follows", "notifications", "meta"} <= tables


def test_init_schema_idempotent(temp_db) -> None:
    v1 = db.init_schema()
    v2 = db.init_schema()
    assert v1 == v2 == 2
