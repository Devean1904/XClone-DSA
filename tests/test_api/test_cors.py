"""CORS middleware tests — AC-F20-3 / FR-054."""

from __future__ import annotations


def test_cors_preflight_allows_local_origin(client) -> None:
    r = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:8080",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )
    assert r.status_code in (200, 204)
    assert r.headers.get("access-control-allow-origin") == "http://localhost:8080"


def test_cors_get_returns_allow_origin(client) -> None:
    r = client.get("/health", headers={"Origin": "http://localhost:8080"})
    assert r.status_code == 200
    assert r.headers.get("access-control-allow-origin") == "http://localhost:8080"


def test_cors_rejects_unlisted_origin(client) -> None:
    r = client.get("/health", headers={"Origin": "https://evil.example"})
    # CORSMiddleware omits allow-origin header for disallowed origins
    assert r.headers.get("access-control-allow-origin") is None
