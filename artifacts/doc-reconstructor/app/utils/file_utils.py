"""File utility helpers — extension detection, MIME sniffing, path operations."""
from __future__ import annotations

import imghdr
import struct
from pathlib import Path


# ---------------------------------------------------------------------------
# Extension helpers
# ---------------------------------------------------------------------------

def get_file_extension(filename: str) -> str:
    """Return the lowercase file extension without the leading dot."""
    return Path(filename).suffix.lstrip(".").lower()


def is_pdf(data: bytes) -> bool:
    """Return True if the byte sequence begins with the PDF magic bytes."""
    return data[:4] == b"%PDF"


def is_tiff(data: bytes) -> bool:
    """Return True if the data starts with a TIFF magic number."""
    return data[:4] in (b"II*\x00", b"MM\x00*")


def detect_mime_type(data: bytes) -> str:
    """Heuristically detect the MIME type from file magic bytes.

    Covers all supported input formats:
      application/pdf, image/jpeg, image/png, image/tiff, image/bmp.
    """
    if is_pdf(data):
        return "application/pdf"
    if data[:2] == b"\xff\xd8":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if is_tiff(data):
        return "image/tiff"
    if data[:2] == b"BM":
        return "image/bmp"
    return "application/octet-stream"


# ---------------------------------------------------------------------------
# Size helpers
# ---------------------------------------------------------------------------

def format_bytes(size: int) -> str:
    """Return a human-readable file size string."""
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size //= 1024
    return f"{size:.1f} TB"
