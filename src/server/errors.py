"""Domain exceptions mapped to HTTP responses by routes."""

from __future__ import annotations


class DomainError(Exception):
    """Base domain error."""

    status_code = 500

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class Validation(DomainError):
    status_code = 400


class Unauthorized(DomainError):
    status_code = 401


class NotFound(DomainError):
    status_code = 404


class Conflict(DomainError):
    status_code = 409
