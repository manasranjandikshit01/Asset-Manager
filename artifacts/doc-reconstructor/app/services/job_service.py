"""Job service — manages job lifecycle via the repository."""
from __future__ import annotations

from app.core.exceptions import JobNotFoundError
from app.core.logging import get_logger
from app.models.job import Job, JobStatus, ProcessingStage
from app.repositories.job_repository import JobRepository

logger = get_logger(__name__)


class JobService:
    """Orchestrates job creation, retrieval, and state transitions.

    Depends only on the abstract ``JobRepository`` interface — swap the
    repository implementation without changing this class.
    """

    def __init__(self, repository: JobRepository) -> None:
        self._repo = repository

    async def create_job(self, input_filename: str, input_path: str) -> Job:
        """Create and persist a new queued job."""
        job = Job(input_filename=input_filename, input_path=input_path)
        await self._repo.save(job)
        logger.info("job_created", job_id=job.id, filename=input_filename)
        return job

    async def get_job(self, job_id: str) -> Job:
        """Return the job or raise ``JobNotFoundError``."""
        job = await self._repo.get(job_id)
        if job is None:
            raise JobNotFoundError(f"Job '{job_id}' not found")
        return job

    async def update_job(self, job: Job) -> None:
        """Persist the updated job state."""
        await self._repo.save(job)

    async def advance_stage(self, job: Job, stage: ProcessingStage) -> Job:
        """Advance a job to the next processing stage and persist."""
        job.advance_to(stage)
        await self._repo.save(job)
        logger.debug("job_stage_advanced", job_id=job.id, stage=stage.value, progress=job.progress)
        return job

    async def fail_job(self, job: Job, error_message: str, error_code: str = "PROCESSING_ERROR") -> Job:
        """Mark a job as failed and persist."""
        job.mark_failed(error_message, error_code)
        await self._repo.save(job)
        logger.error("job_failed", job_id=job.id, error=error_message, error_code=error_code)
        return job

    async def complete_job(self, job: Job, output_path: str) -> Job:
        """Mark a job as completed and persist."""
        job.mark_completed(output_path)
        await self._repo.save(job)
        logger.info("job_completed", job_id=job.id, output_path=output_path)
        return job

    async def list_jobs(self) -> list[Job]:
        return await self._repo.list_all()
