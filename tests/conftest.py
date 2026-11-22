"""Shared fixtures: temp DB + fresh app state per test module."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest


@pytest.fixture()
def temp_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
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
    """TestClient with lifespan (schema already applied by temp_db)."""
    from fastapi.testclient import TestClient

    from src.server.main import create_app

    app = create_app()
    with TestClient(app) as c:
        yield c
