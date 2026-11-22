"""Auth routes: POST /auth/signup, POST /auth/login."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from src.server.errors import Unauthorized
from src.server.services import auth_svc

router = APIRouter(prefix="/auth", tags=["auth"])


class SignupIn(BaseModel):
    handle: str = Field(min_length=3, max_length=15)
    name: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    handle: str
    password: str


@router.post("/signup", status_code=201)
def signup(body: SignupIn) -> dict:
    """Create account (FR-001)."""
    return auth_svc.signup(body.handle, body.name, body.password)


@router.post("/login", status_code=200)
def login(body: LoginIn) -> dict:
    """Login (FR-002)."""
    return auth_svc.login(body.handle, body.password)
