"""Centralised exception hierarchy for the Document Reconstruction System.

Every domain error extends ``AppError`` so callers can catch broadly
(``except AppError``) or narrowly (``except OCRError``).
"""
from __future__ import annotations

from http import HTTPStatus


class AppError(Exception):
    """Base application error."""

    http_status: int = HTTPStatus.INTERNAL_SERVER_ERROR
    error_code: str = "APP_ERROR"

    def __init__(self, message: str, detail: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail

    def to_dict(self) -> dict:
        payload: dict = {"error_code": self.error_code, "message": self.message}
        if self.detail:
            payload["detail"] = self.detail
        return payload


# ---------------------------------------------------------------------------
# Validation errors
# ---------------------------------------------------------------------------


class ValidationError(AppError):
    """Raised when request or input data fails validation."""

    http_status = HTTPStatus.UNPROCESSABLE_ENTITY
    error_code = "VALIDATION_ERROR"


class UnsupportedFileTypeError(ValidationError):
    """File extension or MIME type is not accepted."""

    error_code = "UNSUPPORTED_FILE_TYPE"


class FileTooLargeError(ValidationError):
    """Uploaded file exceeds the configured size limit."""

    error_code = "FILE_TOO_LARGE"


class EmptyFileError(ValidationError):
    """Uploaded file is empty."""

    error_code = "EMPTY_FILE"


# ---------------------------------------------------------------------------
# Storage errors
# ---------------------------------------------------------------------------


class StorageError(AppError):
    """Raised when file I/O operations fail."""

    http_status = HTTPStatus.INTERNAL_SERVER_ERROR
    error_code = "STORAGE_ERROR"


class FileNotFoundError(StorageError):  # noqa: A001 (shadows built-in intentionally)
    """Requested file does not exist in storage."""

    http_status = HTTPStatus.NOT_FOUND
    error_code = "FILE_NOT_FOUND"


# ---------------------------------------------------------------------------
# Job errors
# ---------------------------------------------------------------------------


class JobError(AppError):
    """Base error for job management."""

    error_code = "JOB_ERROR"


class JobNotFoundError(JobError):
    """No job with the given ID exists."""

    http_status = HTTPStatus.NOT_FOUND
    error_code = "JOB_NOT_FOUND"


class JobNotCompleteError(JobError):
    """Result requested for a job that has not yet finished."""

    http_status = HTTPStatus.CONFLICT
    error_code = "JOB_NOT_COMPLETE"


# ---------------------------------------------------------------------------
# Processing errors
# ---------------------------------------------------------------------------


class ProcessingError(AppError):
    """Raised when a pipeline stage fails unexpectedly."""

    http_status = HTTPStatus.INTERNAL_SERVER_ERROR
    error_code = "PROCESSING_ERROR"


class ImageProcessingError(ProcessingError):
    """Failure in the image enhancement stage."""

    error_code = "IMAGE_PROCESSING_ERROR"


class LayoutDetectionError(ProcessingError):
    """Failure in the layout detection stage."""

    error_code = "LAYOUT_DETECTION_ERROR"


class OCRError(ProcessingError):
    """Failure in any OCR stage."""

    error_code = "OCR_ERROR"


class ReasoningError(ProcessingError):
    """Failure in the AI reasoning / correction stage."""

    error_code = "REASONING_ERROR"


class ReconstructionError(ProcessingError):
    """Failure in the PDF reconstruction stage."""

    error_code = "RECONSTRUCTION_ERROR"


class ExportError(AppError):
    """Failure during PDF export."""

    http_status = HTTPStatus.INTERNAL_SERVER_ERROR
    error_code = "EXPORT_ERROR"


class PipelineTimeoutError(ProcessingError):
    """Pipeline exceeded the configured processing timeout."""

    http_status = HTTPStatus.GATEWAY_TIMEOUT
    error_code = "PIPELINE_TIMEOUT"
