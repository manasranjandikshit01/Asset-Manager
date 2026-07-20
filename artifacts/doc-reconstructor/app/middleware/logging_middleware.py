"""Request / response logging middleware.

Logs every HTTP request with method, path, status code, and elapsed time.
Uses structlog for structured, machine-readable output.
"""
from __future__ import annotations

import time
import uuid

import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

logger = structlog.get_logger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """ASGI middleware that logs each request/response pair."""

    async def dispatch(self, request: Request, call_next) -> Response:  # noqa: ANN001
        request_id = str(uuid.uuid4())
        start = time.perf_counter()

        # Bind request context so all downstream log calls include it
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
        )

        logger.info(
            "request_received",
            query_params=str(request.query_params),
            client=request.client.host if request.client else "unknown",
        )

        try:
            response = await call_next(request)
        except Exception:
            elapsed = time.perf_counter() - start
            logger.exception("request_error", elapsed_ms=round(elapsed * 1000, 2))
            raise

        elapsed = time.perf_counter() - start
        logger.info(
            "request_complete",
            status_code=response.status_code,
            elapsed_ms=round(elapsed * 1000, 2),
        )

        # Inject request ID into response headers for client-side tracing
        response.headers["X-Request-ID"] = request_id
        return response
