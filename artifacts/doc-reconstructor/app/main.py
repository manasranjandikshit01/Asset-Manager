"""FastAPI application factory for the Handwritten Document Reconstruction API."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.config import get_settings
from app.core.exceptions import AppError
from app.core.logging import configure_logging, get_logger
from app.middleware.error_handler import app_error_handler, unhandled_error_handler
from app.middleware.logging_middleware import RequestLoggingMiddleware

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):  # noqa: ANN001
    """Application lifespan — startup and shutdown hooks."""
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_format)
    logger.info(
        "server_starting",
        port=settings.port,
        env=settings.app_env,
        upload_dir=str(settings.upload_dir),
        output_dir=str(settings.output_dir),
    )
    yield
    logger.info("server_stopping")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="Handwritten Document Reconstruction API",
        description=(
            "Accepts handwritten documents (PDF, image formats) and reconstructs "
            "them as professionally formatted computer-written PDFs using a "
            "multi-stage AI processing pipeline."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # -----------------------------------------------------------------
    # Middleware (applied in reverse order — last registered = outermost)
    # -----------------------------------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Restrict in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestLoggingMiddleware)

    # -----------------------------------------------------------------
    # Exception handlers
    # -----------------------------------------------------------------
    app.add_exception_handler(AppError, app_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_error_handler)

    # -----------------------------------------------------------------
    # Routers
    # -----------------------------------------------------------------
    app.include_router(api_router)

    return app


app = create_app()
