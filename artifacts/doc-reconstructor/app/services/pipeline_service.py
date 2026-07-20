"""Pipeline service — wires the job service to the processing pipeline.

Receives upload details, launches the pipeline asynchronously, and
reports progress back through the job service.
"""
from __future__ import annotations

import asyncio

from app.core.logging import get_logger
from app.models.job import Job
from app.processing.pipeline import ReconstructionPipeline
from app.services.job_service import JobService
from app.services.storage_service import StorageService

logger = get_logger(__name__)


class PipelineService:
    """Bridges the API layer with the processing pipeline.

    Responsibilities:
    - Accept a job and kick off background processing.
    - Delegate stage progression to ``JobService``.
    - Write the final PDF via ``StorageService``.
    """

    def __init__(
        self,
        job_service: JobService,
        storage_service: StorageService,
        pipeline: ReconstructionPipeline,
    ) -> None:
        self._jobs = job_service
        self._storage = storage_service
        self._pipeline = pipeline

    def enqueue(self, job: Job) -> None:
        """Schedule pipeline execution as a non-blocking background task."""
        asyncio.create_task(self._run(job))
        logger.info("pipeline_enqueued", job_id=job.id)

    async def _run(self, job: Job) -> None:
        """Execute the full pipeline for a job."""
        try:
            job.mark_started()
            await self._jobs.update_job(job)

            output_path = await self._pipeline.execute(job, self._jobs)

            await self._jobs.complete_job(job, output_path)
        except Exception as exc:
            logger.exception("pipeline_failed", job_id=job.id, error=str(exc))
            await self._jobs.fail_job(job, str(exc))
