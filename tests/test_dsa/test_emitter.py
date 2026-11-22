"""TC-TRACE / emitter tests."""

from __future__ import annotations

from src.core_dsa.emitter import RING_CAP, TraceEmitter, TraceEvent, get_trace_id, set_trace_id


def test_event_schema_required_fields() -> None:
    """TC-TRACE-001: all required fields present."""
    em = TraceEmitter()
    em.emit(TraceEvent(interaction="test", dsa={"type": "Queue", "op": "enqueue"}))
    ev = em.ring()[0]
    d = ev.to_dict()
    assert d["schema"] == 1
    assert d["trace_id"]
    assert d["ts"] > 0
    assert d["interaction"] == "test"
    assert d["block_id"] or d["dsa"]
    assert d["dsa"]["type"] == "Queue"
    assert d["dsa"]["op"] == "enqueue"


def test_ring_buffer_cap() -> None:
    """TC-TRACE-002: ring ≤ 1000."""
    em = TraceEmitter()
    for i in range(RING_CAP + 50):
        em.emit(TraceEvent(interaction=f"e{i}"))
    assert len(em) <= RING_CAP
    assert len(em.ring()) <= RING_CAP


def test_trace_id_from_context() -> None:
    """TC-TRACE-003: contextvar provides correlation id."""
    em = TraceEmitter()
    set_trace_id("trace-abc")
    em.emit(TraceEvent(interaction="x"))
    assert em.ring()[0].trace_id == "trace-abc"
    set_trace_id("")


def test_sender_receives_dict() -> None:
    received: list[dict] = []
    em = TraceEmitter()
    em.set_websocket_sender(received.append)
    em.emit(TraceEvent(interaction="y", dsa={"type": "Graph", "op": "add_edge"}))
    assert received and received[0]["dsa"]["op"] == "add_edge"


def test_emit_never_raises_on_bad_sender() -> None:
    def boom(_: dict) -> None:
        raise RuntimeError("ws down")

    em = TraceEmitter()
    em.set_websocket_sender(boom)
    em.emit(TraceEvent(interaction="z"))  # must not raise
    assert len(em) == 1


def test_get_trace_id_default_empty() -> None:
    set_trace_id("")
    assert get_trace_id() == ""
