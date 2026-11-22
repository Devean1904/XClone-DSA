"""TC-MEDIA tests — avatar upload and path walk."""

from __future__ import annotations

# Minimal valid 1x1 PNG
PNG_BYTES = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
    b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


def _user(client, handle: str) -> dict:
    r = client.post(
        "/auth/signup",
        json={"handle": handle, "name": handle.title(), "password": "password123"},
    )
    return r.json()


def _auth(u: dict) -> dict:
    return {"Authorization": f"Bearer {u['token']}"}


def test_valid_png_upload(client, tmp_path, monkeypatch) -> None:
    """TC-MEDIA-001: path aa/bb; 200 url."""
    from src.server import config

    monkeypatch.setattr(config, "UPLOADS_DIR", tmp_path / "uploads")
    u = _user(client, "alice")
    r = client.post(
        "/users/me/avatar",
        files={"file": ("avatar.png", PNG_BYTES, "image/png")},
        headers=_auth(u),
    )
    assert r.status_code == 200
    body = r.json()
    assert body["avatar_url"].startswith("/uploads/")
    parts = body["avatar_url"].split("/")
    assert len(parts) == 5
    assert body["path_walk"] == ["uploads", parts[2], parts[3], parts[4]]


def test_oversize_rejected(client) -> None:
    """TC-MEDIA-002: 400."""
    u = _user(client, "bob")
    big = b"\xff" * (2 * 1024 * 1024 + 1)
    r = client.post(
        "/users/me/avatar",
        files={"file": ("big.jpg", big, "image/jpeg")},
        headers=_auth(u),
    )
    assert r.status_code == 400


def test_wrong_mime_rejected(client) -> None:
    u = _user(client, "carol")
    r = client.post(
        "/users/me/avatar",
        files={"file": ("evil.svg", b"<svg/>", "image/svg+xml")},
        headers=_auth(u),
    )
    assert r.status_code == 400


def test_path_walk_in_response(client, tmp_path, monkeypatch) -> None:
    """TC-MEDIA-003: path_walk array in response."""
    from src.server import config

    monkeypatch.setattr(config, "UPLOADS_DIR", tmp_path / "uploads")
    u = _user(client, "dave")
    r = client.post(
        "/users/me/avatar",
        files={"file": ("a.png", PNG_BYTES, "image/png")},
        headers=_auth(u),
    )
    walk = r.json()["path_walk"]
    assert walk[0] == "uploads"
    assert len(walk) == 4
    assert walk[-1].endswith(".png")


def test_get_uploads_serves_bytes(client, tmp_path, monkeypatch) -> None:
    """TC-MEDIA-004: GET /uploads serves bytes."""
    from src.server import config

    monkeypatch.setattr(config, "UPLOADS_DIR", tmp_path / "uploads")
    u = _user(client, "erin")
    r = client.post(
        "/users/me/avatar",
        files={"file": ("a.png", PNG_BYTES, "image/png")},
        headers=_auth(u),
    )
    url = r.json()["avatar_url"]
    got = client.get(url)
    assert got.status_code == 200
    assert got.content == PNG_BYTES
    assert got.headers["content-type"].startswith("image/")


def test_unauthenticated_upload_401(client) -> None:
    r = client.post(
        "/users/me/avatar",
        files={"file": ("a.png", PNG_BYTES, "image/png")},
    )
    assert r.status_code == 401
