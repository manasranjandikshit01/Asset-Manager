"""FastAPI dependency injection providers.

All service instances are created here and injected into route handlers.
Swap implementations (e.g. database-backed repositories) by changing
these factory functions only.
"""
from __future__ import annotations

from functools import lru_cache

from app.processing.pipeline import ReconstructionPipeline
from app.repositories.job_repository import InMemoryJobRepository
from app.services.job_service import JobService
from app.services.pipeline_service import PipelineService
from app.services.storage_service import StorageService

# Singletons (one instance per process)
_job_repo = InMemoryJobRepository()
_storage_service = StorageService()
_pipeline = ReconstructionPipeline(storage_service=_storage_service)
_job_service = JobService(repository=_job_repo)
_pipeline_service = PipelineService(
    job_service=_job_service,
    storage_service=_storage_service,
    pipeline=_pipeline,
)


def get_job_service() -> JobService:
    return _job_service


def get_storage_service() -> StorageService:
    return _storage_service


def get_pipeline_service() -> PipelineService:
    return _pipeline_service
