import logging
import os
import sqlite3
import threading
import time
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from .api.routes import router
from .core.auth import bootstrap
from .db.store import db, init
from .ingestion.sources import LIMIT, sync
from .workflow.review import expire


def schedule(stop):
    next_sync = 0
    while not stop.is_set():
        try:
            expire()
            if os.getenv("RICE_SYNC", "1") == "1" and time.monotonic() >= next_sync:
                threading.Thread(target=sync, daemon=True).start()
                next_sync = time.monotonic() + 900
        except Exception:
            logging.getLogger(__name__).exception("Maintenance failed")
        stop.wait(60)


@asynccontextmanager
async def lifespan(app):
    init()
    bootstrap()
    stop = threading.Event()
    worker = threading.Thread(target=schedule, args=(stop,), daemon=True)
    worker.start()
    yield
    stop.set()
    worker.join(5)


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(router)


@app.middleware("http")
async def security(request: Request, call_next):
    if request.method == "POST":
        if (
            request.headers.get("x-rice") != "1"
            or request.headers.get("sec-fetch-site", "same-origin") != "same-origin"
        ):
            return JSONResponse({"detail": "Same-origin request required"}, 403)
        size = request.headers.get("content-length", "")
        if (
            not size.isdigit()
            or int(size) > LIMIT
            or "transfer-encoding" in request.headers
        ):
            return JSONResponse(
                {"detail": "A known length up to 15 MiB is required"}, 413
            )
    response = await call_next(request)
    response.headers.update(
        {
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "Content-Security-Policy": "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
        }
    )
    return response


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    error = exc.errors()[0]
    return JSONResponse({"detail": str(error["loc"][-1]) + ": " + error["msg"]}, 422)


@app.exception_handler(ValueError)
async def bad_data(request, exc):
    return JSONResponse({"detail": str(exc)}, 422)


@app.exception_handler(psycopg.IntegrityError)
@app.exception_handler(sqlite3.IntegrityError)
async def conflict(request, exc):
    return JSONResponse({"detail": "Duplicate or conflicting record"}, 409)


@app.get("/live")
def live():
    # Frequent platform probes must not keep serverless PostgreSQL awake.
    return {"status": "ok"}


@app.get("/health")
def health():
    with db() as c:
        c.execute("select id from audit limit 1")
    return {"status": "ok"}


app.mount("/", StaticFiles(directory="frontend/dist", html=True))
