"""WebSocket client for /trace: background thread + reconnect backoff (MODULE_SPEC §12)."""

from __future__ import annotations

import asyncio
import json
import logging
import queue
import threading
from typing import Any, Callable

logger = logging.getLogger(__name__)

BACKOFF_START = 0.5
BACKOFF_MAX = 5.0
KNOWN_SCHEMAS = {1}


def parse_event(raw: str | bytes) -> dict[str, Any] | None:
    """Parse one WS message into a TraceEvent dict. Malformed → None (never raise)."""
    try:
        if isinstance(raw, (bytes, bytearray)):
            raw = raw.decode("utf-8", errors="replace")
        data = json.loads(raw)
        if not isinstance(data, dict):
            return None
        schema = data.get("schema", 1)
        if schema not in KNOWN_SCHEMAS:
            return None
        data.setdefault("trace_id", "")
        data.setdefault("interaction", "")
        data.setdefault("dsa", {})
        data.setdefault("state", {})
        data.setdefault("code_snippet", "")
        data.setdefault("block_id", "")
        data.setdefault("ts", 0.0)
        return data
    except Exception:
        return None


class TraceClient:
    """Connects to ws://…/trace, parses events, pushes to on_event from a worker thread."""

    def __init__(
        self,
        url: str,
        on_event: Callable[[dict[str, Any]], None],
        on_status: Callable[[str], None] | None = None,
    ) -> None:
        self.url = url
        self.on_event = on_event
        self.on_status = on_status or (lambda _s: None)
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()
        self._out_q: queue.Queue[str] = queue.Queue()

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="trace-ws", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        try:
            self._out_q.put_nowait("__stop__")
        except Exception:
            pass

    def send(self, payload: dict[str, Any]) -> None:
        self._out_q.put_nowait(json.dumps(payload))

    def _run(self) -> None:
        try:
            asyncio.run(self._main())
        except Exception:
            logger.exception("trace ws thread crashed")
            self.on_status("disconnected")

    async def _main(self) -> None:
        import websockets

        backoff = BACKOFF_START
        while not self._stop.is_set():
            try:
                self.on_status("connecting")
                async with websockets.connect(self.url, open_timeout=5) as ws:
                    backoff = BACKOFF_START
                    self.on_status("connected")
                    reader = asyncio.create_task(self._read_loop(ws))
                    writer = asyncio.create_task(self._write_loop(ws))
                    done, pending = await asyncio.wait(
                        {reader, writer}, return_when=asyncio.FIRST_COMPLETED
                    )
                    for t in pending:
                        t.cancel()
                    for t in done:
                        if t.exception():
                            raise t.exception()
            except Exception as exc:
                if self._stop.is_set():
                    break
                self.on_status(f"disconnected: {exc}")
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, BACKOFF_MAX)
        self.on_status("stopped")

    async def _read_loop(self, ws: Any) -> None:
        async for message in ws:
            if self._stop.is_set():
                return
            event = parse_event(message)
            if event is None:
                self.on_event(
                    {
                        "schema": 1,
                        "trace_id": "",
                        "interaction": "malformed",
                        "dsa": {"type": "Error", "op": "parse", "why": "bad WS payload"},
                        "state": {},
                        "code_snippet": "",
                        "block_id": "",
                        "ts": 0.0,
                        "error": True,
                    }
                )
            else:
                self.on_event(event)

    async def _write_loop(self, ws: Any) -> None:
        loop = asyncio.get_running_loop()
        while not self._stop.is_set():
            try:
                raw = await loop.run_in_executor(None, self._out_q.get, True, 0.5)
            except queue.Empty:
                continue
            if raw == "__stop__":
                return
            try:
                await ws.send(raw)
            except Exception:
                return
