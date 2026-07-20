"""Application configuration via environment variables using Pydantic Settings."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import FrozenSet

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application settings.

    All values can be overridden via environment variables or a .env file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # -----------------------------------------------------------------
    # Server
    # -----------------------------------------------------------------
    port: int = Field(default=8000, description="HTTP port the server listens on")
    app_env: str = Field(default="development", description="deployment environment")
    debug: bool = Field(default=False, description="Enable debug mode")
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(default="json", description="'json' or 'console'")

    # -----------------------------------------------------------------
    # Storage
    # -----------------------------------------------------------------
    upload_dir: Path = Field(default=Path("storage/uploads"), description="Directory for uploaded files")
    output_dir: Path = Field(default=Path("storage/outputs"), description="Directory for reconstructed PDFs")
    max_file_size_mb: int = Field(default=50, description="Maximum allowed upload size in MB")

    # -----------------------------------------------------------------
    # Processing
    # -----------------------------------------------------------------
    processing_timeout_seconds: int = Field(default=300, description="Max seconds a pipeline job may run")
    allowed_extensions: str = Field(
        default="pdf,jpg,jpeg,png,tiff,bmp",
        description="Comma-separated list of accepted file extensions",
    )

    # -----------------------------------------------------------------
    # Computed helpers
    # -----------------------------------------------------------------

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024

    @property
    def allowed_extensions_set(self) -> FrozenSet[str]:
        return frozenset(ext.strip().lower() for ext in self.allowed_extensions.split(","))

    # -----------------------------------------------------------------
    # Validators
    # -----------------------------------------------------------------

    @field_validator("upload_dir", "output_dir", mode="before")
    @classmethod
    def ensure_directory_exists(cls, v: str | Path) -> Path:
        path = Path(v)
        path.mkdir(parents=True, exist_ok=True)
        return path

    @field_validator("log_level", mode="before")
    @classmethod
    def normalise_log_level(cls, v: str) -> str:
        return v.upper()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached singleton of the application settings."""
    return Settings()
