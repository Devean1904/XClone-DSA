"""Shared application state: emitter, structures, queues, hub."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Callable

from src.core_dsa import AVLTree, Graph, TQueue, TraceEmitter, Trie

logger = logging.getLogger(__name__)


class TraceHub:
    """WebSocket fan-out hub. Thread-safe submit → asyncio queue → broadcast."""

    def __init__(self) -> None:
        self.clients: set[Any] = set()
        self.queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=5000)
        self._loop: asyncio.AbstractEventLoop | None = None

    def bind_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        self._loop = loop

    def submit(self, event: dict[str, Any]) -> None:
        """Called from any thread (emitter sender). Enqueue without blocking."""
        loop = self._loop
        if loop is None or loop.is_closed():
            return
        try:
            loop.call_soon_threadsafe(self._put, event)
        except RuntimeError:
            pass

    def _put(self, event: dict[str, Any]) -> None:
        try:
            self.queue.put_nowait(event)
        except asyncio.QueueFull:
            try:
                self.queue.get_nowait()
            except asyncio.QueueEmpty:
                pass
            try:
                self.queue.put_nowait(event)
            except asyncio.QueueFull:
                pass

    async def broadcast(self, event: dict[str, Any]) -> None:
        dead = []
        for ws in list(self.clients):
            try:
                await ws.send_json(event)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.clients.discard(ws)

    async def drain_once(self) -> None:
        """Drain up to 10 events (batch) and broadcast."""
        batch: list[dict[str, Any]] = []
        try:
            batch.append(self.queue.get_nowait())
        except asyncio.QueueEmpty:
            return
        while len(batch) < 10:
            try:
                batch.append(self.queue.get_nowait())
            except asyncio.QueueEmpty:
                break
        for event in batch:
            await self.broadcast(event)


class AppState:
    """Process-wide containers shared by routes, services, and workers."""

    def __init__(self) -> None:
        self.emitter = TraceEmitter()
        self.hub = TraceHub()
        self.graph = Graph("social", self.emitter)
        self.search_trie = Trie("search", self.emitter)
        self.trending_avl = AVLTree("trending", self.emitter)
        self.timelines: dict[int, TQueue] = {}
        self.chat_queues: dict[tuple[int, int], TQueue] = {}
        self.ingest_q: TQueue = TQueue("ingest", self.emitter)
        self.fanout_q: TQueue = TQueue("fanout", self.emitter)
        self.index_q: TQueue = TQueue("index", self.emitter)
        self.trending_q: TQueue = TQueue("trending_jobs", self.emitter)
        self.workers: list[Any] = []
        self._stop = False
        self.jwt_secret: str = ""

    def timeline_for(self, user_id: int) -> TQueue:
        """Get or create a user's timeline queue (cap 800 applied on enqueue)."""
        q = self.timelines.get(user_id)
        if q is None:
            q = TQueue(f"timeline:{user_id}", self.emitter)
            self.timelines[user_id] = q
        return q

    def stop_workers(self) -> None:
        self._stop = True

    @property
    def stopped(self) -> bool:
        return self._stop


state = AppState()


def reset_state() -> None:
    """Fresh state for tests (does not touch DB path)."""
    state.emitter.clear()
    state.emitter.set_websocket_sender(None)
    state.graph = Graph("social", state.emitter)
    state.search_trie = Trie("search", state.emitter)
    state.trending_avl = AVLTree("trending", state.emitter)
    state.timelines.clear()
    state.chat_queues.clear()
    state.ingest_q = TQueue("ingest", state.emitter)
    state.fanout_q = TQueue("fanout", state.emitter)
    state.index_q = TQueue("index", state.emitter)
    state.trending_q = TQueue("trending_jobs", state.emitter)
    state.workers.clear()
    state._stop = False
    state.hub = TraceHub()
