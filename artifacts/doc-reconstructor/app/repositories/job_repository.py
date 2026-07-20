"""Job repository — abstract interface and in-memory implementation.

The in-memory implementation is suitable for single-process deployments.
Swap for a database-backed implementation (e.g. PostgreSQL via SQLAlchemy)
without touching any service layer code.
"""
from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from typing import Optional

from app.models.job import Job


class JobRepository(ABC):
    """Abstract repository interface for Job persistence."""

    @abstractmethod
    async def save(self, job: Job) -> None:
        """Persist (create or update) a job."""

    @abstractmethod
    async def get(self, job_id: str) -> Optional[Job]:
        """Return the Job for the given ID, or None if not found."""

    @abstractmethod
    async def list_all(self) -> list[Job]:
        """Return all stored jobs."""

    @abstractmethod
    async def delete(self, job_id: str) -> bool:
        """Remove a job. Returns True if it existed."""


class InMemoryJobRepository(JobRepository):
    """Thread-safe in-memory implementation backed by a plain dict.

    Suitable for development and single-process production deployments.
    Replace with a database-backed implementation for multi-process deploys.
    """

    def __init__(self) -> None:
        self._store: dict[str, Job] = {}
        self._lock = asyncio.Lock()

    async def save(self, job: Job) -> None:
        async with self._lock:
            self._store[job.id] = job.model_copy(deep=True)

    async def get(self, job_id: str) -> Optional[Job]:
        async with self._lock:
            stored = self._store.get(job_id)
            if stored is None:
                return None
            return stored.model_copy(deep=True)

    async def list_all(self) -> list[Job]:
        async with self._lock:
            return [j.model_copy(deep=True) for j in self._store.values()]

    async def delete(self, job_id: str) -> bool:
        async with self._lock:
            if job_id in self._store:
                del self._store[job_id]
                return True
            return False
