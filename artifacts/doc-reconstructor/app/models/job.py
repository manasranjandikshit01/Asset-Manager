"""Job domain model — represents a single document reconstruction task."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    """Lifecycle states of a processing job."""

    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ProcessingStage(str, Enum):
    """Named stages of the reconstruction pipeline (in order)."""

    UPLOAD = "upload"
    VALIDATION = "validation"
    IMAGE_EXTRACTION = "image_extraction"
    IMAGE_ENHANCEMENT = "image_enhancement"
    PAGE_RESTORATION = "page_restoration"
    LAYOUT_DETECTION = "layout_detection"
    CONTENT_CLASSIFICATION = "content_classification"
    TEXT_DETECTION = "text_detection"
    OCR_ROUTING = "ocr_routing"
    HANDWRITING_RECOGNITION = "handwriting_recognition"
    GRAMMAR_CORRECTION = "grammar_correction"
    DOCUMENT_UNDERSTANDING = "document_understanding"
    SEMANTIC_MODELLING = "semantic_modelling"
    LAYOUT_RECONSTRUCTION = "layout_reconstruction"
    PDF_GENERATION = "pdf_generation"
    COMPLETE = "complete"


# Ordered list used to compute progress percentage
_STAGE_ORDER = list(ProcessingStage)


def stage_progress(stage: ProcessingStage) -> float:
    """Return a 0.0–1.0 progress fraction for the given stage."""
    try:
        idx = _STAGE_ORDER.index(stage)
        return idx / (len(_STAGE_ORDER) - 1)
    except ValueError:
        return 0.0


class Job(BaseModel):
    """Mutable domain object tracked throughout the pipeline."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: JobStatus = JobStatus.QUEUED
    current_stage: ProcessingStage = ProcessingStage.UPLOAD
    progress: float = Field(default=0.0, ge=0.0, le=1.0)

    # File paths (relative to storage roots)
    input_filename: str
    input_path: str
    output_path: Optional[str] = None

    # Timing
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_completion_at: Optional[datetime] = None

    # Error details
    error_message: Optional[str] = None
    error_code: Optional[str] = None

    # Processing metadata (populated as stages complete)
    page_count: Optional[int] = None
    metadata: dict = Field(default_factory=dict)

    # -----------------------------------------------------------------
    # Helpers
    # -----------------------------------------------------------------

    def advance_to(self, stage: ProcessingStage) -> None:
        """Move the job to the given stage and update progress."""
        self.current_stage = stage
        self.progress = stage_progress(stage)

    def mark_started(self) -> None:
        self.status = JobStatus.PROCESSING
        self.started_at = datetime.now(timezone.utc)

    def mark_completed(self, output_path: str) -> None:
        self.status = JobStatus.COMPLETED
        self.output_path = output_path
        self.current_stage = ProcessingStage.COMPLETE
        self.progress = 1.0
        self.completed_at = datetime.now(timezone.utc)

    def mark_failed(self, error_message: str, error_code: str = "PROCESSING_ERROR") -> None:
        self.status = JobStatus.FAILED
        self.error_message = error_message
        self.error_code = error_code
        self.completed_at = datetime.now(timezone.utc)

    @property
    def duration_seconds(self) -> Optional[float]:
        if self.started_at is None:
            return None
        end = self.completed_at or datetime.now(timezone.utc)
        return (end - self.started_at).total_seconds()
