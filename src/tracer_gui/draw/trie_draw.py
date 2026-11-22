"""Trie draw: circles + edges, root centered (DESIGN_SYSTEM §7)."""

from __future__ import annotations

from typing import Any

from . import COLOR_MUTED, COLOR_TREE, COLOR_TEXT, _line, _oval, _text

MAX_NODES = 40


def draw(state: dict[str, Any], width: int = 600, height: int = 360) -> list[dict[str, Any]]:
    """state: {word_count, tree: {c, end, n, kids[]}}. Returns abstract shapes."""
    shapes: list[dict[str, Any]] = []
    tree = state.get("tree")
    wc = state.get("word_count", 0)
    shapes.append(_text(12, 16, f"Trie  words={wc}", COLOR_TREE, "w", "title"))

    if not tree:
        shapes.append(_text(width // 2, height // 2, "(empty root)", COLOR_MUTED, "center"))
        return shapes

    nodes: list[dict[str, Any]] = []
    _flatten(tree, nodes, 0)
    if not nodes:
        return shapes

    # layered layout by depth
    levels: dict[int, list[int]] = {}
    for i, n in enumerate(nodes):
        levels.setdefault(n["depth"], []).append(i)

    max_depth = max(levels) if levels else 0
    r = 14
    y_step = max(40.0, (height - 80) / max(1, max_depth + 1))
    positions: list[tuple[float, float]] = [(0.0, 0.0)] * len(nodes)

    for depth, idxs in levels.items():
        y = 50 + depth * y_step
        span = width - 60
        step = span / max(1, len(idxs))
        for j, i in enumerate(idxs):
            x = 30 + step * (j + 0.5)
            positions[i] = (x, y)

    for i, n in enumerate(nodes):
        parent = n["parent"]
        x, y = positions[i]
        if parent is not None:
            px, py = positions[parent]
            shapes.append(_line(px, py + r, x, y - r, COLOR_TREE, "edge"))
        fill = COLOR_TREE if n.get("end") else "#CFF5EA"
        label = n.get("c") or "ε"
        shapes.append(_oval(x, y, r, fill, label, "node"))
        shapes.append(_text(x, y, label, "#FFFFFF" if n.get("end") else COLOR_TEXT, "center", "nlabel"))
        if n.get("n"):
            shapes.append(_text(x + r + 4, y - 10, f"#{n['n']}", COLOR_MUTED, "w"))

    shapes.append(_text(16, height - 24, f"depth ≤6 · {len(nodes)} nodes shown", COLOR_MUTED, "w"))
    return shapes


def _flatten(node: dict[str, Any], out: list[dict[str, Any]], depth: int, parent: int | None = None) -> None:
    if len(out) >= MAX_NODES:
        return
    idx = len(out)
    out.append(
        {
            "c": node.get("c", ""),
            "end": bool(node.get("end")),
            "n": int(node.get("n", 0) or 0),
            "depth": depth,
            "parent": parent,
        }
    )
    for kid in node.get("kids") or []:
        if len(out) >= MAX_NODES:
            out.append({"c": "…", "end": False, "n": 0, "depth": depth + 1, "parent": idx, "truncated": True})
            break
        _flatten(kid, out, depth + 1, idx)
