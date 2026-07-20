"""Repositories package — data access layer."""
from .job_repository import JobRepository, InMemoryJobRepository

__all__ = ["JobRepository", "InMemoryJobRepository"]
