"""Queue draw: horizontal rounded boxes, arrow right (DESIGN_SYSTEM §7)."""

from __future__ import annotations

from typing import Any

from . import COLOR_MUTED, COLOR_QUEUE, COLOR_TEXT, _line, _rect, _text


def draw(state: dict[str, Any], width: int = 600, height: int = 360) -> list[dict[str, Any]]:
    """state: {size, tail_preview[]}. Returns abstract shapes for CanvasPane."""
    shapes: list[dict[str, Any]] = []
    size = int(state.get("size", 0) or 0)
    items = list(state.get("tail_preview") or state.get("items") or [])
    shapes.append(_text(12, 16, f"Queue  size={size}", COLOR_QUEUE, "w", "title"))

    box_w, box_h, gap = 72, 44, 16
    y = height // 2 - box_h // 2
    x = 16
    max_boxes = min(len(items), max(1, (width - 40) // (box_w + gap)))
    shown = items[-max_boxes:] if len(items) > max_boxes else items

    if not shown and size == 0:
        shapes.append(_text(width // 2, height // 2, "(empty)", COLOR_MUTED, "center"))
        return shapes

    for i, item in enumerate(shown):
        label = str(item)
        if len(label) > 8:
            label = label[:7] + "…"
        shapes.append(_rect(x, y, box_w, box_h, COLOR_QUEUE, label, "box"))
        shapes.append(_text(x + box_w / 2, y + box_h / 2, label, "#FFFFFF", "center", "label"))
        if i < len(shown) - 1:
            shapes.append(_line(x + box_w, y + box_h / 2, x + box_w + gap - 4, y + box_h / 2, COLOR_QUEUE, "arrow"))
        x += box_w + gap

    shapes.append(_text(16, height - 24, "head → tail  (enqueue right, dequeue left)", COLOR_MUTED, "w"))
    if state.get("evicted"):
        shapes.append(_text(width - 12, 16, f"evicted {state['evicted']}", COLOR_MUTED, "e"))
    return shapes
