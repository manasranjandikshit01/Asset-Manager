"""Document upload endpoint — POST /api/upload."""
from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile

from app.core.logging import get_logger
from app.schemas.upload import UploadResponse
from app.services.job_service import JobService
from app.services.pipeline_service import PipelineService
from app.services.storage_service import StorageService
from app.utils.validators import validate_upload
from app.api.deps import get_job_service, get_pipeline_service, get_storage_service

logger = get_logger(__name__)
router = APIRouter()


@router.post(
    "/upload",
    response_model=UploadResponse,
    status_code=202,
    summary="Upload a handwritten document",
    description=(
        "Accepts a handwritten document (PDF, JPG, PNG, TIFF, BMP) and "
        "immediately returns a ``job_id``.  Processing runs asynchronously. "
        "Poll ``GET /api/job/{job_id}`` for progress."
    ),
)
async def upload_document(
    file: UploadFile = File(..., description="Handwritten document to reconstruct"),
    job_service: JobService = Depends(get_job_service),
    storage_service: StorageService = Depends(get_storage_service),
    pipeline_service: PipelineService = Depends(get_pipeline_service),
) -> UploadResponse:
    """Upload a handwritten document and enqueue it for reconstruction."""
    filename = file.filename or "document"

    logger.info("upload_received", filename=filename, content_type=file.content_type)

    # Read file into memory (bounded by max_file_size_mb in validator)
    data = await file.read()

    # Validate before touching the filesystem
    validate_upload(filename, data)

    # Persist the upload
    saved_path = await storage_service.save_upload(filename, data)

    # Create and persist the job
    job = await job_service.create_job(filename, saved_path)

    # Kick off background processing (non-blocking)
    pipeline_service.enqueue(job)

    logger.info("upload_accepted", job_id=job.id, filename=filename)
    return UploadResponse(
        job_id=job.id,
        filename=filename,
        status="queued",
    )
