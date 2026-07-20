"""Job management endpoints.

GET /api/job/{job_id}      — real-time status
GET /api/result/{job_id}   — final result metadata
GET /api/download/{job_id} — download the reconstructed PDF
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import Response

from app.core.exceptions import JobNotCompleteError
from app.core.logging import get_logger
from app.models.job import JobStatus
from app.schemas.job import JobResultResponse, JobStatusResponse
from app.services.job_service import JobService
from app.services.storage_service import StorageService
from app.api.deps import get_job_service, get_storage_service

logger = get_logger(__name__)
router = APIRouter()


@router.get(
    "/job/{job_id}",
    response_model=JobStatusResponse,
    summary="Get job processing status",
    description="Returns the current processing stage, progress fraction, and estimated completion time.",
)
async def get_job_status(
    job_id: str,
    job_service: JobService = Depends(get_job_service),
) -> JobStatusResponse:
    """Return the real-time status of a processing job."""
    job = await job_service.get_job(job_id)

    return JobStatusResponse(
        job_id=job.id,
        status=job.status,
        current_stage=job.current_stage,
        progress=job.progress,
        progress_percent=round(job.progress * 100, 1),
        created_at=job.created_at,
        started_at=job.started_at,
        estimated_completion_at=job.estimated_completion_at,
        error_message=job.error_message,
    )


@router.get(
    "/result/{job_id}",
    response_model=JobResultResponse,
    summary="Get job result metadata",
    description=(
        "Returns result metadata once the job has completed. "
        "Returns 409 Conflict if the job is still processing."
    ),
)
async def get_job_result(
    job_id: str,
    job_service: JobService = Depends(get_job_service),
) -> JobResultResponse:
    """Return the result metadata of a completed job."""
    job = await job_service.get_job(job_id)

    if job.status != JobStatus.COMPLETED:
        raise JobNotCompleteError(
            f"Job '{job_id}' is not yet complete (status: {job.status.value})",
            detail=f"current_stage={job.current_stage.value}, progress={job.progress:.0%}",
        )

    return JobResultResponse(
        job_id=job.id,
        status=job.status,
        download_url=f"/api/download/{job.id}",
        page_count=job.page_count,
        overall_confidence=job.metadata.get("overall_confidence"),
        duration_seconds=job.duration_seconds,
        completed_at=job.completed_at,
        metadata=job.metadata,
    )


@router.get(
    "/download/{job_id}",
    summary="Download reconstructed PDF",
    description="Streams the reconstructed PDF for the completed job.",
    responses={
        200: {
            "content": {"application/pdf": {}},
            "description": "Reconstructed PDF document",
        }
    },
)
async def download_pdf(
    job_id: str,
    job_service: JobService = Depends(get_job_service),
    storage_service: StorageService = Depends(get_storage_service),
) -> Response:
    """Download the reconstructed PDF for a completed job."""
    job = await job_service.get_job(job_id)

    if job.status != JobStatus.COMPLETED:
        raise JobNotCompleteError(
            f"Job '{job_id}' has not completed (status: {job.status.value})"
        )

    pdf_bytes = await storage_service.read_output(job_id)
    filename = f"reconstructed_{job.input_filename.rsplit('.', 1)[0]}.pdf"

    logger.info("pdf_download", job_id=job_id, size_bytes=len(pdf_bytes))

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Length": str(len(pdf_bytes)),
        },
    )
