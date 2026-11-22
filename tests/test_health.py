"""TC-HEALTH-001: GET /health."""

from __future__ import annotations


def test_health_returns_200(client) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["schema_version"] == 2
