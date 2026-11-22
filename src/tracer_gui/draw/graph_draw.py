"""Graph draw: circular layout, edges, ≤30 nodes (DESIGN_SYSTEM §7)."""

from __future__ import annotations

import math
from typing import Any

from . import COLOR_GRAPH, COLOR_MUTED, _line, _oval, _text

NODE_CAP = 30


def draw(state: dict[str, Any], width: int = 600, height: int = 360) -> list[dict[str, Any]]:
    """state: {node_count, nodes:[id], edges:[[u,v]], truncated?}."""
    shapes: list[dict[str, Any]] = []
    node_count = int(state.get("node_count", 0) or 0)
    nodes = list(state.get("nodes") or [])[:NODE_CAP]
    edges = list(state.get("edges") or [])
    shapes.append(_text(12, 16, f"Graph  V={node_count} (showing {len(nodes)})", COLOR_GRAPH, "w", "title"))
    if state.get("truncated"):
        shapes.append(_text(width - 12, 16, "truncated ≤30", COLOR_MUTED, "e"))

    if not nodes:
        shapes.append(_text(width // 2, height // 2, "(no vertices)", COLOR_MUTED, "center"))
        return shapes

    cx, cy = width / 2, height / 2 + 8
    radius = min(width, height) / 2 - 48
    r = 16
    pos: dict[Any, tuple[float, float]] = {}
    n = len(nodes)
    for i, vid in enumerate(nodes):
        angle = -math.pi / 2 + (2 * math.pi * i / n)
        pos[vid] = (cx + radius * math.cos(angle), cy + radius * math.sin(angle))

    node_set = set(nodes)
    for e in edges:
        if not isinstance(e, (list, tuple)) or len(e) < 2:
            continue
        u, v = e[0], e[1]
        if u in pos and v in pos:
            shapes.append(_line(pos[u][0], pos[u][1], pos[v][0], pos[v][1], COLOR_GRAPH, "edge"))

    for vid in nodes:
        x, y = pos[vid]
        shapes.append(_oval(x, y, r, COLOR_GRAPH, str(vid), "node"))
        shapes.append(_text(x, y, str(vid), "#FFFFFF", "center", "nlabel"))

    shapes.append(_text(16, height - 24, "circular layout · follow edges are undirected in view", COLOR_MUTED, "w"))
    return shapes
