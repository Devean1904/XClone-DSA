"""Tweet routes: POST /tweets (FR-020)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from src.server.deps import current_user
from src.server.services import tweet_svc

router = APIRouter(tags=["tweets"])


class TweetIn(BaseModel):
    text: str = Field(min_length=1, max_length=280)
    parent_id: int | None = None


@router.post("/tweets", status_code=202)
def post_tweet(body: TweetIn, user: dict = Depends(current_user)) -> dict:
    """Accept tweet into async pipeline (FR-020)."""
    return tweet_svc.create(user["id"], body.text, body.parent_id)
