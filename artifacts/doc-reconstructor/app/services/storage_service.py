"""Storage service — manages file I/O for uploads and generated PDFs."""
from __future__ import annotations

import uuid
from pathlib import Path
from typing import Optional

import aiofiles
import aiofiles.os

from app.config import get_settings
from app.core.exceptions import FileNotFoundError, StorageError
from app.core.logging import get_logger

logger = get_logger(__name__)


class StorageService:
    """Handles all file system operations for the application.

    Uses async file I/O to avoid blocking the event loop.
    """

    def __init__(self) -> None:
        settings = get_settings()
        self._upload_dir = settings.upload_dir
        self._output_dir = settings.output_dir

    # -----------------------------------------------------------------
    # Upload storage
    # -----------------------------------------------------------------

    async def save_upload(self, filename: str, content: bytes) -> str:
        """Persist an uploaded file and return its full path string."""
        safe_name = self._sanitise_filename(filename)
        dest = self._upload_dir / safe_name
        try:
            async with aiofiles.open(dest, "wb") as fh:
                await fh.write(content)
            logger.info("upload_saved", path=str(dest), size_bytes=len(content))
            return str(dest)
        except OSError as exc:
            raise StorageError(f"Failed to save upload: {exc}") from exc

    async def get_upload_path(self, filename: str) -> Optional[Path]:
        path = self._upload_dir / filename
        if await aiofiles.os.path.exists(str(path)):
            return path
        return None

    # -----------------------------------------------------------------
    # Output storage
    # -----------------------------------------------------------------

    async def save_output(self, job_id: str, content: bytes) -> str:
        """Save a reconstructed PDF and return its full path string."""
        filename = f"{job_id}.pdf"
        dest = self._output_dir / filename
        try:
            async with aiofiles.open(dest, "wb") as fh:
                await fh.write(content)
            logger.info("output_saved", job_id=job_id, path=str(dest))
            return str(dest)
        except OSError as exc:
            raise StorageError(f"Failed to save output PDF: {exc}") from exc

    async def read_output(self, job_id: str) -> bytes:
        """Read and return the bytes of a completed output PDF."""
        path = self._output_dir / f"{job_id}.pdf"
        if not await aiofiles.os.path.exists(str(path)):
            raise FileNotFoundError(f"Output PDF for job {job_id} not found")
        try:
            async with aiofiles.open(path, "rb") as fh:
                return await fh.read()
        except OSError as exc:
            raise StorageError(f"Failed to read output PDF: {exc}") from exc

    async def output_exists(self, job_id: str) -> bool:
        path = self._output_dir / f"{job_id}.pdf"
        return await aiofiles.os.path.exists(str(path))

    # -----------------------------------------------------------------
    # Helpers
    # -----------------------------------------------------------------

    @staticmethod
    def _sanitise_filename(filename: str) -> str:
        """Produce a unique, safe filename from the original name."""
        stem = Path(filename).stem[:64]          # trim long names
        suffix = Path(filename).suffix.lower()
        unique = uuid.uuid4().hex[:8]
        # Strip any path traversal characters
        safe_stem = "".join(c for c in stem if c.isalnum() or c in "-_")
        return f"{safe_stem}_{unique}{suffix}"
