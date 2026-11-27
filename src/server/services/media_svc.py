"""MediaService — avatar upload with sharded directory-tree storage (FR-011, FR-012)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.core_dsa.emitter import TraceEvent
from src.server import config
from src.server.db import connection as db
from src.server.errors import NotFound, Validation
from src.server.state import state

_SAFE_NAME_RE = re.compile(r"^[a-fA-F0-9]+$")


def save_avatar(user_id: int, filename: str, content: bytes, content_type: str) -> dict[str, Any]:
    """Validate mime/size; write under uploads/xx/yy/xx….ext; update user row.

    Sharded path built server-side only from user id hash (path-walk Tree demo).
    """
    if content_type not in config.ALLOWED_AVATAR_MIMES:
        raise Validation(f"avatar must be one of {sorted(config.ALLOWED_AVATAR_MIMES)}")
    if len(content) == 0:
        raise Validation("avatar file is empty")
    if len(content) > config.MAX_AVATAR_BYTES:
        raise Validation(f"avatar must be ≤ {config.MAX_AVATAR_BYTES} bytes")

    ext = "png" if content_type == "image/png" else "jpg"
    # Shard: first 2 hex of sha-like spread from user id + next 2
    uid_hex = f"{user_id:08x}"
    aa, bb = uid_hex[:2], uid_hex[2:4]
    base = f"{uid_hex}.{ext}"
    rel_path = f"{aa}/{bb}/{base}"
    abs_dir = config.UPLOADS_DIR / aa / bb
    abs_dir.mkdir(parents=True, exist_ok=True)
    abs_file = abs_dir / base
    abs_file.write_bytes(content)

    # Tree path walk for trace (FR-012): root → aa → bb → file
    path_walk = ["uploads", aa, bb, base]

    db.execute("UPDATE users SET avatar_path=? WHERE id=?", (rel_path, user_id))

    state.emitter.emit(
        TraceEvent(
            interaction="media.upload",
            endpoint="POST /users/me/avatar",
            block_id="media.path_walk",
            code_snippet=(
                "def save_avatar(user_id, filename, content, content_type):\n"
                "    if content_type not in {'image/jpeg', 'image/png'}:\n"
                "        raise Validation('avatar must be jpeg or png')\n"
                "    if len(content) == 0 or len(content) > 2 * 1024 * 1024:\n"
                "        raise Validation('avatar must be 1 byte … 2 MB')\n"
                "    ext = 'png' if content_type == 'image/png' else 'jpg'\n"
                "    # directory-tree sharding from user id — O(depth)\n"
                "    uid_hex = f'{user_id:08x}'\n"
                "    aa, bb = uid_hex[:2], uid_hex[2:4]\n"
                "    rel_path = f'{aa}/{bb}/{uid_hex}.{ext}'\n"
                "    # walk: uploads/ → aa/ → bb/ → file (create dirs)\n"
                "    abs_dir = config.UPLOADS_DIR / aa / bb\n"
                "    abs_dir.mkdir(parents=True, exist_ok=True)\n"
                "    abs_file = abs_dir / f'{uid_hex}.{ext}'\n"
                "    abs_file.write_bytes(content)    # write bytes at leaf\n"
                "    db.execute('UPDATE users SET avatar_path=? WHERE id=?',\n"
                "               (rel_path, user_id))\n"
                "    return {'avatar_url': f'/uploads/{rel_path}',\n"
                "            'path_walk': ['uploads', aa, bb, base]}"
            ),
            dsa={"type": "Tree", "op": "path_walk", "best": "O(depth)", "avg": "O(depth)", "worst": "O(depth)", "why": "Directory-tree storage: walk 3 levels (O(depth)) then write file (FR-011/012)."},
            state={"user_id": user_id, "path_walk": path_walk, "bytes": len(content)},
        )
    )

    return {"avatar_url": f"/uploads/{rel_path}", "path_walk": path_walk}


def resolve_avatar(rel_path: str) -> tuple[Path, str] | None:
    """Walk directory levels to existing avatar file; return (abs_path, mime)."""
    if not rel_path:
        return None
    parts = Path(rel_path).parts
    # Reject traversal
    if any(p in ("..", ".") or p.startswith("/") or p.startswith("\\") for p in parts):
        return None
    if len(parts) != 3:
        return None
    current = config.UPLOADS_DIR
    for part in parts:
        if not _SAFE_NAME_RE.match(part.replace(".", "")):
            # allow dots only in final filename
            if part != parts[-1] or not re.match(r"^[a-fA-F0-9]+\.(jpg|png)$", part):
                return None
        current = current / part
        if not current.exists():
            return None
    if not current.is_file():
        return None
    mime = "image/png" if current.suffix == ".png" else "image/jpeg"
    return current, mime


def get_profile_with_avatar_path(user_id: int) -> dict[str, Any]:
    row = db.query_one("SELECT avatar_path FROM users WHERE id=?", (user_id,))
    if row is None:
        raise NotFound("user not found")
    return {"avatar_path": row["avatar_path"]}
