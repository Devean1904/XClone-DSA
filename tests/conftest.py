"""Shared fixtures: temp DB + fresh app state per test module."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture()
def temp_db(tmp_path: Path):
    """Point server DB at a fresh temp file and apply schema."""
    db_file = tmp_path / "test.db"
    from src.server.db import connection as db
    from src.server.state import reset_state

    db.set_db_path(db_file)
    db.init_schema()
    reset_state()
    yield db_file
    db.close_conn()


@pytest.fixture()
def client(temp_db):
    """TestClient with lifespan; background workers stopped so tests own the pipeline."""
    from fastapi.testclient import TestClient

    from src.server.main import create_app
    from src.server.workers.runtime import stop_workers

    app = create_app()
    with TestClient(app) as c:
        stop_workers()  # deterministic drain_sync in tests
        yield c
    stop_workers()
