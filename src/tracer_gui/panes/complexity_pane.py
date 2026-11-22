"""Complexity pane: best/avg/worst + one-line why for active operation (FR-064)."""

from __future__ import annotations

from typing import Any


class ComplexityPane:
    """Bottom strip labels for DSA complexity + rationale."""

    def __init__(self, master: Any) -> None:
        import tkinter as tk
        from tkinter import ttk

        self.frame = ttk.Frame(master)
        self.frame.pack(fill="x", padx=6, pady=4)

        self.best = tk.StringVar(value="best: —")
        self.avg = tk.StringVar(value="avg: —")
        self.worst = tk.StringVar(value="worst: —")
        self.op = tk.StringVar(value="op: —")

        for var in (self.op, self.best, self.avg, self.worst):
            ttk.Label(self.frame, textvariable=var, padding=(8, 2)).pack(side="left")

        self.why = tk.StringVar(value="")
        ttk.Label(self.frame, textvariable=self.why, foreground="#536471").pack(
            side="left", padx=16, fill="x", expand=True
        )

    def show(self, dsa: dict[str, Any]) -> None:
        dsa = dsa or {}
        self.op.set(f"op: {dsa.get('type', '—')}.{dsa.get('op', '—')}")
        self.best.set(f"best: {dsa.get('best', '—')}")
        self.avg.set(f"avg: {dsa.get('avg', '—')}")
        self.worst.set(f"worst: {dsa.get('worst', '—')}")
        self.why.set(str(dsa.get("why", "")))

    def clear(self) -> None:
        self.show({})
