"""Trace endpoint + middleware correlation tests."""

from __future__ import annotations


def test_trace_id_header_echo(client) -> None:
    """TC-TRACE-003: same trace_id across request (header honored)."""
    r = client.get("/health", headers={"X-Trace-Id": "corr-123"})
    assert r.status_code == 200
    assert r.headers.get("X-Trace-Id") == "corr-123"


def test_frame_events_emitted(client) -> None:
    from src.server.state import state

    state.emitter.clear()
    client.get("/health")
    interactions = [e.interaction for e in state.emitter.ring()]
    assert "request.enter" in interactions
    assert "request.exit" in interactions


def test_trace_recent_endpoint(client) -> None:
    client.get("/health")
    r = client.get("/trace/recent")
    assert r.status_code == 200
    body = r.json()
    assert body["count"] >= 1
    assert "events" in body


def test_event_schema_via_recent(client) -> None:
    """TC-TRACE-001 via HTTP: required fields on ring events."""
    client.get("/health")
    events = client.get("/trace/recent").json()["events"]
    assert events
    ev = events[-1]
    assert ev["schema"] == 1
    assert ev["trace_id"]
    assert "dsa" in ev
