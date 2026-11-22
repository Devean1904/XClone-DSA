"""Server configuration and constants."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

HOST = os.getenv("XCLONE_HOST", "127.0.0.1")
PORT = int(os.getenv("XCLONE_PORT", "4000"))
DB_PATH = Path(os.getenv("XCLONE_DB", str(ROOT / "x.db")))
UPLOADS_DIR = Path(os.getenv("XCLONE_UPLOADS", str(ROOT / "uploads")))

CELEBRITY_THRESHOLD = int(os.getenv("CELEBRITY_THRESHOLD", "1000"))
TIMELINE_CAP = 800
BACKFILL_LIMIT = 50
TRACE_BIND = os.getenv("TRACE_BIND", "127.0.0.1")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

JWT_TTL_SECONDS = 24 * 3600
PBKDF2_ITERATIONS = 100_000

MAX_AVATAR_BYTES = 2 * 1024 * 1024
ALLOWED_AVATAR_MIMES = frozenset({"image/jpeg", "image/png"})

TWEET_MAX_LEN = 280


def get_jwt_secret() -> str:
    """JWT_SECRET from env; dev fallback generated once per process (never committed)."""
    secret = os.getenv("JWT_SECRET", "")
    if secret:
        return secret
    secret = secrets.token_hex(32)
    os.environ["JWT_SECRET"] = secret
    return secret
