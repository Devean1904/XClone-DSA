"""Timeline route (FR-040) — queue peek + celebrity fan-in."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from src.server.deps import current_user
from src.server.services import timeline_svc

router = APIRouter(tags=["timeline"])


@router.get("/timeline")
def get_timeline(limit: int = 40, user: dict = Depends(current_user)) -> dict:
    """Home timeline newest-first (FR-040)."""
    return {"tweets": timeline_svc.get_home(user["id"], limit)}
