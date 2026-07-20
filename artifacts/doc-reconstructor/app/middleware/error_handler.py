"""Centralised exception handler middleware.

Converts all ``AppError`` subclasses and unhandled exceptions into
structured JSON error responses.  No error detail ever leaks to the client
in production.
"""
from __future__ import annotations

from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AppError
from app.core.logging import get_logger

logger = get_logger(__name__)


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Handle all application-domain errors."""
    logger.warning(
        "app_error",
        error_code=exc.error_code,
        message=exc.message,
        path=str(request.url),
        method=request.method,
    )
    return JSONResponse(
        status_code=exc.http_status,
        content=exc.to_dict(),
    )


async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all handler for unexpected exceptions."""
    logger.exception(
        "unhandled_error",
        path=str(request.url),
        method=request.method,
        error=str(exc),
    )
    return JSONResponse(
        status_code=500,
        content={
            "error_code": "INTERNAL_ERROR",
            "message": "An unexpected error occurred. Please try again later.",
        },
    )
