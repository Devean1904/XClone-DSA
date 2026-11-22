"""Tracer GUI headless logic tests (TC-TRACE-005, draw purity, parse safety)."""

from __future__ import annotations

import time

from src.tracer_gui.draw import avl_draw, graph_draw, queue_draw, stack_draw, trie_draw
from src.tracer_gui.throttle import MIN_FRAME_MS, RingBuffer, ThrottleScheduler
from src.tracer_gui.ws_client import parse_event


def test_ring_buffer_cap_1000() -> None:
    """TC-TRACE-002 / FR-065: retain ≤1000 events."""
    rb = RingBuffer(cap=1000)
    for i in range(1200):
        rb.push({"i": i})
    assert len(rb) == 1000
    assert rb.snapshot()[0]["i"] == 200
    assert rb.snapshot()[-1]["i"] == 1199


def test_throttle_min_frame_ms() -> None:
    """TC-TRACE-005: scheduler enforces ≥50ms between runs (≤20 FPS)."""
    assert MIN_FRAME_MS == 50
    times: list[float] = []
    sched = ThrottleScheduler()
    for _ in range(5):
        sched.submit(lambda: times.append(time.monotonic()))
        time.sleep(0.06)
    sched.cancel()
    # allow last fire
    time.sleep(0.08)
    assert len(times) >= 2
    gaps = [(b - a) * 1000 for a, b in zip(times, times[1:])]
    assert all(g >= 45 for g in gaps), gaps  # small timer jitter allowance


def test_parse_event_ok() -> None:
    raw = '{"schema":1,"trace_id":"t1","interaction":"Queue.enqueue","dsa":{"type":"Queue","op":"enqueue"},"state":{"size":1},"code_snippet":"x","block_id":"b","ts":1.0}'
    ev = parse_event(raw)
    assert ev is not None
    assert ev["schema"] == 1
    assert ev["dsa"]["type"] == "Queue"


def test_parse_event_malformed_returns_none() -> None:
    assert parse_event("not-json") is None
    assert parse_event('{"schema":99}') is None
    assert parse_event(b"\xff\xfe") is None or parse_event(b"\xff\xfe") is None


def test_queue_draw_returns_shapes() -> None:
    shapes = queue_draw.draw({"size": 2, "tail_preview": ["a", "b"]}, width=400, height=200)
    kinds = {s["kind"] for s in shapes}
    assert "rect" in kinds
    assert any(s.get("text") for s in shapes if s["kind"] == "text")


def test_stack_draw_empty() -> None:
    shapes = stack_draw.draw({"size": 0}, width=400, height=200)
    assert any("empty" in str(s.get("text", "")) for s in shapes)


def test_trie_draw_tree() -> None:
    tree = {"c": "", "end": False, "n": 0, "kids": [{"c": "a", "end": True, "n": 3, "kids": []}]}
    shapes = trie_draw.draw({"word_count": 1, "tree": tree}, width=400, height=300)
    assert any(s["kind"] == "oval" for s in shapes)
    assert any(s["kind"] == "line" for s in shapes)


def test_avl_draw_rotation_badge() -> None:
    root = {"key": "x", "score": 1, "height": 2, "bf": 0, "left": None, "right": None}
    shapes = avl_draw.draw({"size": 1, "height": 1, "root": root, "rotation": "RR"}, width=400, height=300)
    assert any("rotation RR" in str(s.get("text", "")) for s in shapes)


def test_graph_draw_cap() -> None:
    nodes = list(range(40))
    edges = [[i, i + 1] for i in range(39)]
    shapes = graph_draw.draw(
        {"node_count": 40, "nodes": nodes, "edges": edges, "truncated": True},
        width=400,
        height=300,
    )
    ovals = [s for s in shapes if s["kind"] == "oval"]
    assert len(ovals) <= 30
    assert any("truncated" in str(s.get("text", "")) for s in shapes)


def test_draw_modules_have_no_tk_import() -> None:
    """COMPONENT_LIBRARY: draw functions pure — no top-level Tk import."""
    import ast
    from pathlib import Path

    draw_dir = Path(__file__).resolve().parents[2] / "src" / "tracer_gui" / "draw"
    for path in draw_dir.glob("*_draw.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert "tkinter" not in alias.name, path.name
            if isinstance(node, ast.ImportFrom) and node.module:
                assert "tkinter" not in node.module, path.name
