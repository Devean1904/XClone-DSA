"""Tracer console — Tk root, 4-pane layout, WS wiring (FR-060…065).

Run: python src/tracer_gui/console.py
"""

from __future__ import annotations

import logging
import queue
import sys
from pathlib import Path
from typing import Any

# Allow `python src/tracer_gui/console.py` from repo root
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.tracer_gui.panes.canvas_pane import CanvasPane
from src.tracer_gui.panes.code_pane import CodePane
from src.tracer_gui.panes.complexity_pane import ComplexityPane
from src.tracer_gui.panes.log_pane import LogPane
from src.tracer_gui.throttle import RingBuffer, ThrottleScheduler
from src.tracer_gui.ws_client import TraceClient

logger = logging.getLogger(__name__)

DEFAULT_URL = "ws://localhost:4000/trace"
SCHEMA_VERSION = 1


class TracerApp:
    """Owns Tk widgets, event queue, throttle, and WS client."""

    def __init__(self, root: Any, url: str = DEFAULT_URL) -> None:
        import tkinter as tk
        from tkinter import ttk

        self.root = root
        self.url = url
        self.root.title("XClone-DSA Tracer")
        self.root.geometry("1280x800")
        self.root.minsize(1024, 680)

        self._ui_q: queue.Queue[dict[str, Any]] = queue.Queue()
        self.ring = RingBuffer()
        self.throttle = ThrottleScheduler()
        self.client: TraceClient | None = None
        self._selected: dict[str, Any] | None = None

        self._build_menu()
        self._build_layout()
        self._status_dot("disconnected")
        self._poll_queue()

    # --- layout ---

    def _build_menu(self) -> None:
        import tkinter as tk

        menubar = tk.Menu(self.root)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Connect…", command=self._connect_dialog)
        file_menu.add_command(label="Disconnect", command=self._disconnect)
        file_menu.add_separator()
        file_menu.add_command(label="Quit", command=self.root.destroy)
        menubar.add_cascade(label="File", menu=file_menu)

        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="Reset layout", command=self._reset_layout)
        view_menu.add_checkbutton(
            label="Show request frames",
            command=self._toggle_frames,
        )
        menubar.add_cascade(label="View", menu=view_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self._about)
        menubar.add_cascade(label="Help", menu=help_menu)
        self.root.config(menu=menubar)

    def _build_layout(self) -> None:
        import tkinter as tk
        from tkinter import ttk

        # main horizontal: left log 25% | right column
        main = ttk.PanedWindow(self.root, orient="horizontal")
        main.pack(fill="both", expand=True)

        left = ttk.Frame(main)
        main.add(left, weight=1)

        right = ttk.Frame(main)
        main.add(right, weight=3)

        self.log = LogPane(left, on_select=self._on_log_select)
        self.log.frame.pack(fill="both", expand=True)

        # right: top code 50% | bottom canvas 50%
        vpaned = ttk.PanedWindow(right, orient="vertical")
        vpaned.pack(fill="both", expand=True)

        code_host = ttk.Frame(vpaned)
        vpaned.add(code_host, weight=1)
        self.code = CodePane(code_host)

        canvas_host = ttk.Frame(vpaned)
        vpaned.add(canvas_host, weight=1)
        self.canvas = CanvasPane(canvas_host)

        # bottom strip for educational complexity and explanations
        strip = ttk.Frame(self.root, height=140)
        strip.pack(fill="x", side="bottom")

        # Top line status header for strip
        status_bar = ttk.Frame(strip)
        status_bar.pack(fill="x", side="bottom", padx=6, pady=2)
        self.status_var = tk.StringVar(value="disconnected")
        self.dot = tk.Canvas(status_bar, width=14, height=14, highlightthickness=0)
        self.dot.pack(side="right", padx=10)
        ttk.Label(status_bar, textvariable=self.status_var).pack(side="right", padx=6)

        self.complexity = ComplexityPane(strip)

    def _reset_layout(self) -> None:
        self.root.geometry("1280x800")

    def _toggle_frames(self) -> None:
        self.log.show_frames = not self.log.show_frames
        self.log._rebuild()

    def _about(self) -> None:
        import tkinter as tk
        from tkinter import messagebox

        messagebox.showinfo(
            "About",
            f"XClone-DSA Tracer\nschema v{SCHEMA_VERSION}\nread-only observer · ≤20 FPS · ring 1000",
        )

    def _connect_dialog(self) -> None:
        import tkinter as tk
        from tkinter import simpledialog

        url = simpledialog.askstring("Connect", "WebSocket URL:", initialvalue=self.url, parent=self.root)
        if url:
            self.url = url.strip()
            self._connect()

    # --- WS ---

    def _connect(self) -> None:
        self._disconnect()
        self.client = TraceClient(
            self.url,
            on_event=lambda ev: self._ui_q.put(ev),
            on_status=lambda s: self._ui_q.put({"_status": s}),
        )
        self.client.start()
        self.status_var.set(f"connecting → {self.url}")

    def _disconnect(self) -> None:
        if self.client is not None:
            self.client.stop()
            self.client = None
        self._status_dot("disconnected")
        self.status_var.set("disconnected")

    def _status_dot(self, state: str) -> None:
        color = {"connected": "#00BA7C", "connecting": "#FF7A00"}.get(state, "#F4212E")
        self.dot.delete("all")
        self.dot.create_oval(2, 2, 12, 12, fill=color, outline="")

    # --- event pump ---

    def _poll_queue(self) -> None:
        try:
            while True:
                item = self._ui_q.get_nowait()
                if "_status" in item:
                    st = str(item["_status"])
                    self.status_var.set(st)
                    self._status_dot("connected" if st == "connected" else ("connecting" if st.startswith("connecting") else "disconnected"))
                    continue
                self._ingest(item)
        except queue.Empty:
            pass
        self.root.after(30, self._poll_queue)

    def _ingest(self, event: dict[str, Any]) -> None:
        self.ring.push(event)
        self.log.append(event)
        # skip pane updates for request-frame noise unless toggled on
        if (
            not self.log.show_frames
            and str(event.get("block_id", "")) in ("frame.enter", "frame.exit")
        ):
            return
        # immediate light update of panes, heavy canvas redraw throttled
        dsa = event.get("dsa") or {}
        self.code.show(
            str(event.get("block_id", "")),
            str(event.get("code_snippet", "")),
            1,
            dsa=dsa,
            endpoint=str(event.get("endpoint", "")),
        )
        self.complexity.show(dsa)
        dsa_type = str(dsa.get("type") or "Unknown")
        state = event.get("state") or {}
        # merge rotation badge if present at top level
        if "rotation" in dsa and "rotation" not in state:
            state = {**state, "rotation": dsa["rotation"]}
        self.throttle.submit(lambda: self.canvas.render(state, dsa_type))

    def _on_log_select(self, event: dict[str, Any]) -> None:
        self._selected = event
        dsa = event.get("dsa") or {}
        self.code.show(
            str(event.get("block_id", "")),
            str(event.get("code_snippet", "")),
            1,
            dsa=dsa,
            endpoint=str(event.get("endpoint", "")),
        )
        self.complexity.show(dsa)
        state = event.get("state") or {}
        if "rotation" in dsa and "rotation" not in state:
            state = {**state, "rotation": dsa["rotation"]}
        self.canvas.render(state, str(dsa.get("type") or "Unknown"))

    def autoconnect(self) -> None:
        self._connect()


def main() -> int:
    logging.basicConfig(level=logging.INFO)
    import tkinter as tk

    root = tk.Tk()
    app = TracerApp(root)
    url = DEFAULT_URL
    if len(sys.argv) > 1:
        url = sys.argv[1]
        app.url = url
    app.autoconnect()
    try:
        root.mainloop()
    finally:
        app._disconnect()
        app.throttle.cancel()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
