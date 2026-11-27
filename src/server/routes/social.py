"""Social routes: follow/unfollow/suggestions/profile (FR-010, FR-030…033)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from src.server.deps import current_user
from src.server.services import graph_svc

router = APIRouter(tags=["social"])


class ProfileUpdateIn(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    bio: str | None = Field(default=None, max_length=160)


@router.get("/users/{user_id}")
def get_user(user_id: int) -> dict:
    """Public profile (FR-010)."""
    return graph_svc.profile(user_id)


@router.patch("/users/me")
def update_me(body: ProfileUpdateIn, user: dict = Depends(current_user)) -> dict:
    """Edit own profile name/bio (FR-010 extension)."""
    return graph_svc.update_profile(
        user["id"], name=body.name, bio=body.bio
    )


@router.post("/users/{user_id}/follow")
def follow(user_id: int, user: dict = Depends(current_user)) -> dict:
    """Follow (FR-030)."""
    return graph_svc.follow(user["id"], user_id)


@router.post("/users/{user_id}/unfollow")
def unfollow(user_id: int, user: dict = Depends(current_user)) -> dict:
    """Unfollow (FR-031)."""
    return graph_svc.unfollow(user["id"], user_id)


@router.get("/suggestions")
def suggestions(user: dict = Depends(current_user)) -> dict:
    """Who-to-follow via 2-hop BFS (FR-033)."""
    return {"users": graph_svc.suggestions(user["id"])}
