"""Search / suggest / trending routes (FR-041…043)."""

from __future__ import annotations

from fastapi import APIRouter

from src.server.services import search_svc

router = APIRouter(tags=["search"])


@router.get("/search")
def search(q: str = "", limit: int = 20) -> dict:
    """Search tweets via Trie postings (FR-041)."""
    return {"tweets": search_svc.search(q, limit)}


@router.get("/suggest")
def suggest(q: str = "") -> dict:
    """Autocomplete suggestions (FR-042)."""
    return {"suggestions": search_svc.suggest(q)}


@router.get("/trending")
def trending(k: int = 10) -> dict:
    """Top topics from AVL (FR-043)."""
    return {"topics": search_svc.trending(k)}
