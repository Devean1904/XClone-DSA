"""SQLite access — single guarded connection + idempotent migrations."""

from __future__ import annotations

import logging
import sqlite3
import threading
from pathlib import Path
from typing import Any

from src.server import config

logger = logging.getLogger(__name__)

MIGRATIONS_DIR = Path(__file__).parent / "migrations"

_lock = threading.RLock()
_conn: sqlite3.Connection | None = None
_db_path: Path | None = None


def set_db_path(path: Path | str) -> None:
    """Point the database at a new file (tests use temp dbs). Closes existing conn."""
    global _conn, _db_path
    with _lock:
        if _conn is not None:
            _conn.close()
            _conn = None
        _db_path = Path(path)


def get_conn() -> sqlite3.Connection:
    """Return the process-wide guarded SQLite connection (creates on first use)."""
    global _conn, _db_path
    with _lock:
        if _conn is None:
            path = _db_path or config.DB_PATH
            path.parent.mkdir(parents=True, exist_ok=True)
            _conn = sqlite3.connect(str(path), check_same_thread=False)
            _conn.row_factory = sqlite3.Row
            _conn.execute("PRAGMA foreign_keys = ON")
        return _conn


def close_conn() -> None:
    """Close and forget the current connection (tests / shutdown)."""
    global _conn
    with _lock:
        if _conn is not None:
            _conn.close()
            _conn = None


def execute(sql: str, params: tuple | list = ()) -> sqlite3.Cursor:
    """Run a write statement inside the guard; commit immediately."""
    with _lock:
        conn = get_conn()
        cur = conn.execute(sql, params)
        conn.commit()
        return cur


def query(sql: str, params: tuple | list = ()) -> list[sqlite3.Row]:
    """Run a read query; return all rows."""
    with _lock:
        conn = get_conn()
        return list(conn.execute(sql, params).fetchall())


def query_one(sql: str, params: tuple | list = ()) -> sqlite3.Row | None:
    """Run a read query; return first row or None."""
    with _lock:
        conn = get_conn()
        return conn.execute(sql, params).fetchone()


def scalar(sql: str, params: tuple | list = ()) -> Any:
    """Run a query; return first column of first row."""
    row = query_one(sql, params)
    return row[0] if row is not None else None


def init_schema() -> int:
    """Apply pending migrations in order; return final schema_version."""
    with _lock:
        conn = get_conn()
        conn.execute(
            "CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
        conn.commit()
        row = conn.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()
        current = int(row["value"]) if row else 0

        files = sorted(MIGRATIONS_DIR.glob("*.sql"))
        for path in files:
            version = int(path.name.split("_", 1)[0])
            if version <= current:
                continue
            sql = path.read_text(encoding="utf-8")
            try:
                conn.execute("BEGIN")
                conn.executescript(sql)
                conn.execute(
                    "INSERT INTO meta(key, value) VALUES('schema_version', ?) "
                    "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                    (str(version),),
                )
                conn.commit()
                logger.info("applied migration %s", path.name)
                current = version
            except Exception:
                conn.rollback()
                logger.exception("migration %s failed", path.name)
                raise
        return current


def schema_version() -> int:
    """Current schema version (0 if none)."""
    try:
        val = scalar("SELECT value FROM meta WHERE key='schema_version'")
        return int(val) if val is not None else 0
    except sqlite3.Error:
        return 0
