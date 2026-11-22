"""Trace frame middleware — correlation id + enter/exit Frame events."""

from __future__ import annotations

import logging
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from src.core_dsa.emitter import TraceEvent, reset_trace_id, set_trace_id
from src.server.state import state

logger = logging.getLogger(__name__)


class TraceFrameMiddleware(BaseHTTPMiddleware):
    """Bind x-trace-id (or new uuid4) to contextvar; emit Frame enter/exit."""

    async def dispatch(self, request: Request, call_next) -> Response:
        trace_id = request.headers.get("x-trace-id") or str(uuid.uuid4())
        token = set_trace_id(trace_id)
        endpoint = f"{request.method} {request.url.path}"
        started = time.time()
        state.emitter.emit(
            TraceEvent(
                trace_id=trace_id,
                interaction="request.enter",
                endpoint=endpoint,
                block_id="frame.enter",
                code_snippet="with frame():  # enter",
                dsa={"type": "Frame", "op": "enter", "best": "O(1)", "avg": "O(1)", "worst": "O(1)", "why": "Open interaction frame for trace correlation."},
                state={"method": request.method, "path": request.url.path},
            )
        )
        try:
            response = await call_next(request)
        finally:
            state.emitter.emit(
                TraceEvent(
                    trace_id=trace_id,
                    interaction="request.exit",
                    endpoint=endpoint,
                    block_id="frame.exit",
                    code_snippet="finally:  # pop frame",
                    dsa={"type": "Frame", "op": "exit", "best": "O(1)", "avg": "O(1)", "worst": "O(1)", "why": "Close interaction frame; duration for log."},
                    state={"duration_ms": round((time.time() - started) * 1000, 2)},
                )
            )
            reset_trace_id(token)
        response.headers["X-Trace-Id"] = trace_id
        return response
