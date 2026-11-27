"""FastAPI application factory: middleware, routes, WS /trace, lifespan."""

from __future__ import annotations

import asyncio
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.server import config
from src.server.db import connection as db
from src.server.errors_handler import install_exception_handlers
from src.server.middleware.trace_frame import TraceFrameMiddleware
from src.server.routes import auth as auth_routes
from src.server.routes import health as health_routes
from src.server.routes import timeline as timeline_routes
from src.server.routes import trace as trace_routes
from src.server.state import state

logger = logging.getLogger(__name__)


async def _drain_loop() -> None:
    while True:
        try:
            await state.hub.drain_once()
            await asyncio.sleep(0.005)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("trace drain failed")
            await asyncio.sleep(0.05)


@asynccontextmanager
async def lifespan(app: FastAPI):
    state.jwt_secret = config.get_jwt_secret()
    version = db.init_schema()
    logger.info("schema_version=%s", version)

    loop = asyncio.get_running_loop()
    state.hub.bind_loop(loop)
    state.emitter.set_websocket_sender(state.hub.submit)
    drain = asyncio.create_task(_drain_loop())

    # Load graph/timelines/trie/avl from SQLite (seeded or existing demo data)
    try:
        from src.server.reindex import rebuild_from_db

        summary = rebuild_from_db()
        logger.info("state rebuilt: %s", summary)
    except Exception:
        logger.exception("rebuild_from_db failed (continuing with empty structures)")

    from src.server.workers.runtime import start_workers, stop_workers

    start_workers()

    yield

    stop_workers()
    drain.cancel()
    state.emitter.set_websocket_sender(None)
    db.close_conn()


def _include_optional(app: FastAPI, module_name: str) -> None:
    try:
        module = __import__(f"src.server.routes.{module_name}", fromlist=["router"])
    except ImportError:
        logger.info("route module %s not yet implemented", module_name)
        return
    app.include_router(module.router)


def create_app() -> FastAPI:
    app = FastAPI(title="XClone-DSA", version="0.1.0", lifespan=lifespan)
    app.add_middleware(TraceFrameMiddleware)
    install_exception_handlers(app)

    # CORS for Flutter web / Chrome demo (FR-054, AC-F20-3): allowlisted origins only.
    # Env CORS_ORIGINS = comma-separated list; default = common local web dev ports.
    from fastapi.middleware.cors import CORSMiddleware

    origins = [
        o.strip()
        for o in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:8080,http://127.0.0.1:8080,"
            "http://localhost:8081,http://127.0.0.1:8081,"
            "http://localhost:5000,http://127.0.0.1:5000",
        ).split(",")
        if o.strip()
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:[0-9]+)?$",
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Trace-Id"],
    )

    @app.exception_handler(RequestValidationError)
    async def _validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        from src.core_dsa.emitter import get_trace_id

        detail = "; ".join(
            f"{'.'.join(str(p) for p in e.get('loc', []))}: {e.get('msg', 'invalid')}"
            for e in exc.errors()
        )
        return JSONResponse(
            status_code=400,
            content={"detail": detail or "validation error", "trace_id": get_trace_id()},
        )

    app.include_router(health_routes.router)
    app.include_router(auth_routes.router)
    app.include_router(trace_routes.router)
    app.include_router(timeline_routes.router)

    for name in ("tweets", "social", "search", "media", "chat"):
        _include_optional(app, name)

    @app.websocket("/trace")
    async def trace_ws(websocket: WebSocket) -> None:
        """WebSocket trace stream (FR-060). Server pushes TraceEvent JSON."""
        await websocket.accept()
        state.hub.clients.add(websocket)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            pass
        except Exception:
            pass
        finally:
            state.hub.clients.discard(websocket)

    return app


app = create_app()
