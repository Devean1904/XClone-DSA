"""Stack draw: vertical plates, top highlighted (DESIGN_SYSTEM §7)."""

from __future__ import annotations

from typing import Any

from . import COLOR_MUTED, COLOR_STACK, _rect, _text


def draw(state: dict[str, Any], width: int = 600, height: int = 360) -> list[dict[str, Any]]:
    """state: {size, top_preview}. Returns abstract shapes for CanvasPane."""
    shapes: list[dict[str, Any]] = []
    size = int(state.get("size", 0) or 0)
    top = state.get("top_preview")
    shapes.append(_text(12, 16, f"Stack  size={size}", COLOR_STACK, "w", "title"))

    if size == 0:
        shapes.append(_text(width // 2, height // 2, "(empty)", COLOR_MUTED, "center"))
        return shapes

    plate_h, gap = 28, 6
    max_plates = min(size, max(1, (height - 70) // (plate_h + gap)))
    plate_w = 160
    x = width // 2 - plate_w // 2
    # top plate at top of stack region
    y0 = 40
    labels: list[str] = []
    if top is not None:
        labels.append(str(top))
    # pad with anonymous plates below the known top
    while len(labels) < max_plates:
        labels.append(f"·{size - len(labels)}" if size - len(labels) > 0 else "·")

    for i, lab in enumerate(labels):
        if len(lab) > 12:
            lab = lab[:11] + "…"
        y = y0 + i * (plate_h + gap)
        is_top = i == 0
        fill = COLOR_STACK if is_top else "#FFE0C2"
        text_color = "#FFFFFF" if is_top else COLOR_STACK
        shapes.append(_rect(x, y, plate_w, plate_h, fill, lab, "plate"))
        shapes.append(_text(x + plate_w / 2, y + plate_h / 2, lab, text_color, "center", "label"))
        if is_top:
            shapes.append(_text(x + plate_w + 12, y + plate_h / 2, "← top", COLOR_STACK, "w"))

    shapes.append(_text(16, height - 24, "push → top rises; pop → top removed", COLOR_MUTED, "w"))
    return shapes
