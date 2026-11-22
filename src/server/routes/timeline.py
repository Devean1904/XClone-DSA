"""Timeline route (FR-040) — Phase 3 fills pipeline; auth guard live now."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from src.server.deps import current_user

router = APIRouter(tags=["timeline"])


@router.get("/timeline")
def get_timeline(limit: int = 40, user: dict = Depends(current_user)) -> dict:
    """Home timeline: queue peek + celebrity fan-in (Phase 3 implements merge)."""
    return {"tweets": []}
