"""Schemas for the document upload endpoint."""
from __future__ import annotations

from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    """Response returned immediately after a successful file upload."""

    job_id: str = Field(..., description="Unique identifier for the processing job")
    message: str = Field(default="Document upload accepted. Processing has started.")
    filename: str = Field(..., description="Name of the uploaded file")
    status: str = Field(default="queued")

    model_config = {"json_schema_extra": {
        "example": {
            "job_id": "3f47a2b1-7c8d-4e9f-a012-b345c678d901",
            "message": "Document upload accepted. Processing has started.",
            "filename": "handwritten_notes.pdf",
            "status": "queued",
        }
    }}
