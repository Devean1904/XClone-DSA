"""Dependencies: current_user via Bearer JWT."""

from __future__ import annotations

from typing import Any

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.server.errors import Unauthorized
from src.server.services import auth_svc

_bearer = HTTPBearer(auto_error=False)


def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> dict[str, Any]:
    """Resolve Authorization: Bearer <jwt> → user dict. Raises Unauthorized."""
    if creds is None or not creds.credentials:
        raise Unauthorized("missing bearer token")
    return auth_svc.authenticate(creds.credentials)


def optional_trace_id(x_trace_id: str | None = Header(default=None)) -> str | None:
    return x_trace_id
