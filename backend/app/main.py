"""
Application entrypoint.

Run locally with:
    uvicorn app.main:app --reload --port 8000
"""
from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.responses import JSONResponse

from app.api import routes_analytics, routes_scenario, routes_screenings
from app.config import settings
from app.database import init_db
from app.logging_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "A from-scratch backend that recreates the calculations and business "
        "rules of a cinema box-office revenue-tracking spreadsheet: "
        "screening logs, executive KPIs, genre/monthly rollups, and a "
        "revenue scenario planner."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_screenings.router, prefix=settings.api_prefix)
app.include_router(routes_analytics.router, prefix=settings.api_prefix)
app.include_router(routes_scenario.router, prefix=settings.api_prefix)


@app.on_event("startup")
def on_startup() -> None:
    logger.info("Starting %s", settings.app_name)
    init_db()


@app.exception_handler(Exception)
async def unhandled_exception_handler(request, exc):  # pragma: no cover
    logger.exception("Unhandled exception on %s %s", request.method, request.url)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "app": settings.app_name}


# Serve the lightweight static frontend (if present) at the site root.
try:
    app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")
except RuntimeError:  # pragma: no cover - directory may not exist in some envs
    logger.warning("Frontend directory not found; static UI not mounted.")
