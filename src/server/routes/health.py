"""Health route: GET /health."""

from __future__ import annotations

from fastapi import APIRouter

from src.server.db import connection as db

router = APIRouter(tags=["system"])


@router.get("/health")
def health() -> dict:
    """Health check + schema_version."""
    return {"status": "ok", "schema_version": db.schema_version()}
