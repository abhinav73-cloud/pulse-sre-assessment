"""FastAPI application and HTTP endpoints for PULSE."""

import time

from fastapi import FastAPI, Request

from app.config import SERVICE_NAME, SERVICE_VERSION
from app.logging_config import configure_logging

logger = configure_logging()
START_TIME = time.monotonic()

app = FastAPI(title=SERVICE_NAME, version=SERVICE_VERSION)


@app.middleware("http")
async def log_request(request: Request, call_next):
    started_at = time.monotonic()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    except Exception:
        logger.exception(
            "request_failed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": status_code,
                "duration_ms": round((time.monotonic() - started_at) * 1000, 3),
            },
        )
        raise
    finally:
        logger.info(
            "request_completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": status_code,
                "duration_ms": round((time.monotonic() - started_at) * 1000, 3),
            },
        )


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    """Report that the HTTP process can respond to requests."""
    return {"status": "healthy"}


@app.get("/api/v1/status")
async def service_status() -> dict[str, str | float]:
    """Return service metadata and process uptime in seconds."""
    return {
        "service": SERVICE_NAME,
        "version": SERVICE_VERSION,
        "status": "running",
        "uptime_seconds": max(0.0, time.monotonic() - START_TIME),
    }
