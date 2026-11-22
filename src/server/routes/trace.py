"""Trace route extras (WS lives in main.py; HTTP helpers here if needed)."""

from __future__ import annotations

from fastapi import APIRouter

from src.server.state import state

router = APIRouter(prefix="/trace", tags=["trace"])


@router.get("/recent")
def recent(limit: int = 50) -> dict:
    """Return recent ring-buffer events (debug/inspection)."""
    events = [e.to_dict() for e in state.emitter.ring()[-limit:]]
    return {"events": events, "count": len(events)}
