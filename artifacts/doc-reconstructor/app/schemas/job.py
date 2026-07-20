"""Schemas for job status and result endpoints."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.job import JobStatus, ProcessingStage


class JobStatusResponse(BaseModel):
    """Real-time status snapshot for a processing job."""

    job_id: str
    status: JobStatus
    current_stage: ProcessingStage
    progress: float = Field(..., ge=0.0, le=1.0, description="0.0–1.0 completion fraction")
    progress_percent: float = Field(..., ge=0.0, le=100.0, description="Rounded percentage for display")
    created_at: datetime
    started_at: Optional[datetime] = None
    estimated_completion_at: Optional[datetime] = None
    error_message: Optional[str] = None

    model_config = {"json_schema_extra": {
        "example": {
            "job_id": "3f47a2b1-7c8d-4e9f-a012-b345c678d901",
            "status": "processing",
            "current_stage": "image_enhancement",
            "progress": 0.27,
            "progress_percent": 27.0,
            "created_at": "2024-01-15T10:30:00Z",
            "started_at": "2024-01-15T10:30:01Z",
            "estimated_completion_at": "2024-01-15T10:32:00Z",
        }
    }}


class JobResultResponse(BaseModel):
    """Final result payload once the job has completed."""

    job_id: str
    status: JobStatus
    download_url: Optional[str] = None
    page_count: Optional[int] = None
    overall_confidence: Optional[float] = None
    duration_seconds: Optional[float] = None
    completed_at: Optional[datetime] = None
    metadata: dict = Field(default_factory=dict)

    model_config = {"json_schema_extra": {
        "example": {
            "job_id": "3f47a2b1-7c8d-4e9f-a012-b345c678d901",
            "status": "completed",
            "download_url": "/api/download/3f47a2b1-7c8d-4e9f-a012-b345c678d901",
            "page_count": 3,
            "overall_confidence": 0.91,
            "duration_seconds": 87.4,
        }
    }}
