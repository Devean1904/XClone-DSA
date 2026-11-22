"""Chat routes: DMs with per-conversation FIFO queues (FR-081, F-26)."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from src.server.deps import current_user
from src.server.services import chat_svc

router = APIRouter(tags=["chat"])


@router.get("/messages")
def conversations(user: dict = Depends(current_user)) -> dict:
    """Inbox: conversation previews (FR-081)."""
    return {"conversations": chat_svc.conversations(user["id"])}


@router.get("/messages/{user_id}")
def thread(
    user_id: int,
    limit: int = 100,
    user: dict = Depends(current_user),
) -> dict:
    """Full DM thread with another user (FR-081)."""
    return {"messages": chat_svc.thread(user["id"], user_id, limit=limit)}


@router.post("/messages/{user_id}")
def send(
    user_id: int,
    payload: dict,
    user: dict = Depends(current_user),
) -> dict:
    """Send a DM: text (FR-081)."""
    return chat_svc.send(user["id"], user_id, str(payload.get("text", "")))


@router.get("/search/users")
def search(q: str = "", user: dict = Depends(current_user)) -> dict:
    """Search users to start a chat (demo multi-account helper)."""
    return {"users": chat_svc.search_users(user["id"], q)}
