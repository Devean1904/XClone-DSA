"""Log pane: Listbox of events + filter by traceId (FR-061)."""

from __future__ import annotations

from typing import Any, Callable

from ..throttle import RING_CAP


class LogPane:
    """Wraps a tk.Listbox: append events, filter by trace_id, notify on select."""

    def __init__(self, master: Any, on_select: Callable[[dict[str, Any]], None] | None = None) -> None:
        import tkinter as tk
        from tkinter import ttk

        self.frame = ttk.Frame(master)
        self.frame.pack(fill="both", expand=True)

        top = ttk.Frame(self.frame)
        top.pack(fill="x", padx=4, pady=2)
        ttk.Label(top, text="Filter traceId:").pack(side="left")
        self.filter_var = tk.StringVar()
        self.filter_var.trace_add("write", lambda *_: self._rebuild())
        entry = ttk.Entry(top, textvariable=self.filter_var)
        entry.pack(side="left", fill="x", expand=True, padx=4)

        self.listbox = tk.Listbox(self.frame, exportselection=False, font=("Consolas", 9))
        self.listbox.pack(fill="both", expand=True, padx=4, pady=4)
        self._events: list[dict[str, Any]] = []
        self._on_select = on_select
        self.show_frames = False  # hide request.enter/exit noise by default
        self.listbox.bind("<<ListboxSelect>>", self._handle_select)

    def append(self, event: dict[str, Any]) -> None:
        self._events.append(event)
        if len(self._events) > RING_CAP:
            del self._events[: len(self._events) - RING_CAP]
        if self._passes(event):
            self.listbox.insert("end", self._label(event))
            self.listbox.see("end")

    def set_filter(self, trace_id: str) -> None:
        self.filter_var.set(trace_id)

    def filter_text(self) -> str:
        return self.filter_var.get().strip()

    def _passes(self, event: dict[str, Any]) -> bool:
        if not self.show_frames and str(event.get("block_id", "")) in (
            "frame.enter",
            "frame.exit",
        ):
            return False
        f = self.filter_var.get().strip()
        if not f:
            return True
        return f in str(event.get("trace_id", ""))

    def _rebuild(self) -> None:
        self.listbox.delete(0, "end")
        for ev in self._events:
            if self._passes(ev):
                self.listbox.insert("end", self._label(ev))

    @staticmethod
    def _label(event: dict[str, Any]) -> str:
        dsa = event.get("dsa") or {}
        tid = str(event.get("trace_id", ""))[:8]
        if event.get("error"):
            return f"[ERR] {event.get('interaction', 'malformed')}"
        interaction = str(event.get("interaction", ""))
        dsa_name = f"{dsa.get('type', '')}.{dsa.get('op', '')}"
        why = str(dsa.get("why") or "").strip()
        if len(why) > 64:
            why = why[:61] + "..."
        if why:
            return f"{tid}  {interaction}  [{dsa_name}]  {why}"
        return f"{tid}  {interaction}  [{dsa_name}]"

    def _handle_select(self, _evt: Any) -> None:
        if self._on_select is None:
            return
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        # map visible index → event
        visible = [e for e in self._events if self._passes(e)]
        if 0 <= idx < len(visible):
            self._on_select(visible[idx])
