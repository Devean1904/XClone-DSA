"""Media routes: POST /users/me/avatar, GET /uploads/{path} (FR-011/012)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import FileResponse

from src.server.deps import current_user
from src.server.errors import NotFound, Validation
from src.server.services import media_svc

router = APIRouter(tags=["users"])


@router.post("/users/me/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    user: dict = Depends(current_user),
) -> dict:
    """Upload avatar (FR-011): directory-tree sharded storage."""
    content = await file.read()
    return media_svc.save_avatar(
        user_id=user["id"],
        filename=file.filename or "avatar",
        content=content,
        content_type=file.content_type or "",
    )


@router.get("/uploads/{file_path:path}")
def get_upload(file_path: str) -> FileResponse:
    """Serve avatar bytes by walking the directory tree (FR-012)."""
    resolved = media_svc.resolve_avatar(file_path)
    if resolved is None:
        raise NotFound("avatar not found")
    abs_path, mime = resolved
    return FileResponse(abs_path, media_type=mime)
