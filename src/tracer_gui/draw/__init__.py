"""Pure draw helpers: state dict → abstract canvas shapes (no Tk imports)."""

from __future__ import annotations

from typing import Any

# DESIGN_SYSTEM §1 trace-* colors
COLOR_QUEUE = "#7856FF"
COLOR_STACK = "#FF7A00"
COLOR_TREE = "#00BA7C"
COLOR_GRAPH = "#1D9BF0"
COLOR_ERROR = "#F4212E"
COLOR_TEXT = "#0F1419"
COLOR_MUTED = "#536471"
COLOR_SURFACE = "#F7F9F9"


def _rect(x: float, y: float, w: float, h: float, fill: str, text: str = "", tag: str = "") -> dict[str, Any]:
    return {"kind": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill, "text": text, "tag": tag}


def _line(x1: float, y1: float, x2: float, y2: float, fill: str, tag: str = "") -> dict[str, Any]:
    return {"kind": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "fill": fill, "tag": tag}


def _oval(cx: float, cy: float, r: float, fill: str, text: str = "", tag: str = "") -> dict[str, Any]:
    return {"kind": "oval", "cx": cx, "cy": cy, "r": r, "fill": fill, "text": text, "tag": tag}


def _text(x: float, y: float, text: str, fill: str = COLOR_TEXT, anchor: str = "w", tag: str = "") -> dict[str, Any]:
    return {"kind": "text", "x": x, "y": y, "text": text, "fill": fill, "anchor": anchor, "tag": tag}
