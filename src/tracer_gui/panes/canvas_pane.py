"""Canvas pane: routes state dicts to draw_* modules and paints shapes (FR-063)."""

from __future__ import annotations

from typing import Any, Callable

from ..draw import avl_draw, graph_draw, queue_draw, stack_draw, trie_draw

_DRAWERS: dict[str, Callable[..., list[dict[str, Any]]]] = {
    "Queue": queue_draw.draw,
    "Stack": stack_draw.draw,
    "Trie": trie_draw.draw,
    "AVL": avl_draw.draw,
    "Graph": graph_draw.draw,
    "Tree": trie_draw.draw,  # media path walk uses Tree label
    "Frame": stack_draw.draw,  # request frames act like a stack
}


class CanvasPane:
    """Tk Canvas wrapper: clear + paint abstract shapes from a draw module."""

    def __init__(self, master: Any) -> None:
        import tkinter as tk
        from tkinter import ttk

        self.frame = ttk.Frame(master)
        self.frame.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(self.frame, bg="#FFFFFF", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=4, pady=4)
        self.canvas.bind("<Configure>", lambda _e: self._repaint())
        self._shapes: list[dict[str, Any]] = []
        self._title = ""

    def render(self, state: dict[str, Any], dsa_type: str) -> None:
        drawer = _DRAWERS.get(dsa_type)
        if drawer is None:
            # unknown type: show raw JSON-ish hint in title only
            self._shapes = []
            self._title = f"{dsa_type or 'Unknown'} (no drawer)"
            self._repaint()
            return
        w = max(self.canvas.winfo_width(), 400)
        h = max(self.canvas.winfo_height(), 300)
        try:
            self._shapes = drawer(state or {}, width=w, height=h)
        except Exception as exc:
            self._shapes = [{"kind": "text", "x": 12, "y": 40, "text": f"draw error: {exc}", "fill": "#F4212E", "anchor": "w", "tag": ""}]
        self._title = dsa_type
        self._repaint()

    def _repaint(self) -> None:
        c = self.canvas
        c.delete("all")
        for s in self._shapes:
            kind = s.get("kind")
            try:
                if kind == "rect":
                    c.create_rectangle(
                        s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"],
                        fill=s.get("fill", ""), outline="", tags=s.get("tag", ""),
                    )
                elif kind == "line":
                    c.create_line(
                        s["x1"], s["y1"], s["x2"], s["y2"],
                        fill=s.get("fill", ""), width=2, tags=s.get("tag", ""),
                    )
                elif kind == "oval":
                    c.create_oval(
                        s["cx"] - s["r"], s["cy"] - s["r"], s["cx"] + s["r"], s["cy"] + s["r"],
                        fill=s.get("fill", ""), outline="", tags=s.get("tag", ""),
                    )
                elif kind == "text":
                    anchor = s.get("anchor", "w")
                    # Canvas anchors: n,ne,e,se,s,sw,w,nw,center
                    if anchor == "center":
                        anchor = "center"
                    elif anchor == "e":
                        anchor = "e"
                    else:
                        anchor = "w"
                    c.create_text(
                        s["x"], s["y"], text=s.get("text", ""),
                        fill=s.get("fill", "#0F1419"), anchor=anchor, tags=s.get("tag", ""),
                    )
            except Exception:
                continue
        # overlay labels for shapes that carry text on colored fills
        for s in self._shapes:
            if s.get("kind") in ("rect", "oval") and s.get("text"):
                if s["kind"] == "rect":
                    cx, cy = s["x"] + s["w"] / 2, s["y"] + s["h"] / 2
                else:
                    cx, cy = s["cx"], s["cy"]
                c.create_text(cx, cy, text=s["text"], fill="#FFFFFF", tags="overlay")
