"""AVL draw: binary tree layout + height/bf labels + rotation badge (DESIGN_SYSTEM §7)."""

from __future__ import annotations

from typing import Any

from . import COLOR_MUTED, COLOR_TREE, _line, _oval, _text


def draw(state: dict[str, Any], width: int = 600, height: int = 360) -> list[dict[str, Any]]:
    """state: {size, height, root:{key,score,height,bf,left,right}, rotation?}."""
    shapes: list[dict[str, Any]] = []
    size = int(state.get("size", 0) or 0)
    h = state.get("height", 0)
    shapes.append(_text(12, 16, f"AVL  n={size}  h={h}", COLOR_TREE, "w", "title"))
    rot = state.get("rotation")
    if rot:
        shapes.append(_text(width - 12, 16, f"rotation {rot}", "#FF7A00", "e"))

    root = state.get("root")
    if not root:
        shapes.append(_text(width // 2, height // 2, "(empty)", COLOR_MUTED, "center"))
        return shapes

    ordered: list[dict[str, Any]] = []
    _inorder(root, ordered)
    if not ordered:
        return shapes

    # inorder index → x position
    x_of: dict[int, float] = {}
    span = width - 80
    if len(ordered) == 1:
        for i in range(len(ordered)):
            x_of[id(ordered[i])] = 40 + span / 2
    else:
        step = span / (len(ordered) - 1)
        for i, n in enumerate(ordered):
            x_of[id(n)] = 40 + step * i

    max_depth = _depth(root, 0)
    y_step = max(48.0, (height - 90) / max(1, max_depth + 1))
    r = 16

    # place nodes with parent links
    placed: list[dict[str, Any]] = []

    def place(node: dict[str, Any] | None, depth: int, parent_idx: int | None) -> None:
        if not node or len(placed) > 64:
            return
        idx = len(placed)
        placed.append(
            {
                "node": node,
                "x": x_of.get(id(node), width / 2),
                "y": 50 + depth * y_step,
                "parent": parent_idx,
            }
        )
        place(node.get("left"), depth + 1, idx)
        place(node.get("right"), depth + 1, idx)

    place(root, 0, None)

    for rec in placed:
        if rec["parent"] is not None:
            pref = placed[rec["parent"]]
            shapes.append(_line(pref["x"], pref["y"] + r, rec["x"], rec["y"] - r, COLOR_TREE, "edge"))

    for rec in placed:
        n = rec["node"]
        key = str(n.get("key", ""))[:7]
        shapes.append(_oval(rec["x"], rec["y"], r, COLOR_TREE, key, "node"))
        shapes.append(_text(rec["x"], rec["y"], key, "#FFFFFF", "center", "nlabel"))
        shapes.append(
            _text(
                rec["x"],
                rec["y"] - r - 12,
                f"h={n.get('height', '?')} bf={n.get('bf', 0)}",
                COLOR_MUTED,
                "center",
                "meta",
            )
        )

    shapes.append(_text(16, height - 24, "balance factor ∈ {-1,0,1}; rotate on |bf|>1", COLOR_MUTED, "w"))
    return shapes


def _inorder(node: dict[str, Any] | None, out: list[dict[str, Any]]) -> None:
    if not node:
        return
    _inorder(node.get("left"), out)
    out.append(node)
    _inorder(node.get("right"), out)


def _depth(node: dict[str, Any] | None, d: int) -> int:
    if not node:
        return d - 1
    return max(_depth(node.get("left"), d + 1), _depth(node.get("right"), d + 1))
