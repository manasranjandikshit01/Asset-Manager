"""Input validation utilities for the upload pipeline."""
from __future__ import annotations

from app.config import get_settings
from app.core.exceptions import EmptyFileError, FileTooLargeError, UnsupportedFileTypeError
from app.utils.file_utils import detect_mime_type, get_file_extension


def validate_upload(filename: str, data: bytes) -> None:
    """Validate an uploaded file before processing.

    Checks:
      1. File is not empty.
      2. File size is within the configured limit.
      3. File extension is in the allowed list.
      4. File magic bytes match the declared extension (basic content sniffing).

    Args:
        filename: Original filename as submitted by the client.
        data:     Raw file bytes.

    Raises:
        EmptyFileError:          File has no content.
        FileTooLargeError:       File exceeds the size limit.
        UnsupportedFileTypeError: Extension or magic bytes are not allowed.
    """
    settings = get_settings()

    # 1. Empty check
    if not data:
        raise EmptyFileError("Uploaded file is empty")

    # 2. Size check
    if len(data) > settings.max_file_size_bytes:
        from app.utils.file_utils import format_bytes
        raise FileTooLargeError(
            f"File size {format_bytes(len(data))} exceeds the "
            f"maximum allowed {settings.max_file_size_mb} MB",
            detail=f"max_size_bytes={settings.max_file_size_bytes}",
        )

    # 3. Extension check
    ext = get_file_extension(filename)
    if ext not in settings.allowed_extensions_set:
        raise UnsupportedFileTypeError(
            f"File extension '.{ext}' is not supported",
            detail=f"Allowed: {', '.join(sorted(settings.allowed_extensions_set))}",
        )

    # 4. Magic byte check (basic — prevents trivial content-type spoofing)
    detected_mime = detect_mime_type(data)
    allowed_mimes = {
        "pdf":  "application/pdf",
        "jpg":  "image/jpeg",
        "jpeg": "image/jpeg",
        "png":  "image/png",
        "tiff": "image/tiff",
        "bmp":  "image/bmp",
    }
    expected_mime = allowed_mimes.get(ext)
    if expected_mime and detected_mime != expected_mime:
        raise UnsupportedFileTypeError(
            f"File content does not match extension '.{ext}'",
            detail=f"Detected: {detected_mime}, Expected: {expected_mime}",
        )
