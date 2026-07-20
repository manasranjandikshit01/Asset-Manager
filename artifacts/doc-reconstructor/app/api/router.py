"""Main API router — aggregates all endpoint routers under /api."""
from fastapi import APIRouter

from app.api.endpoints import health, jobs, upload

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(upload.router, tags=["Upload"])
api_router.include_router(jobs.router, tags=["Jobs"])
