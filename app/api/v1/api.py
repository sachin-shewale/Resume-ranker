"""
API router configuration with centralized route definitions.
"""
from fastapi import APIRouter
from app.api.v1.endpoints import resumes, jobs
from app.api.routes import APIRoutes, APITags

api_router = APIRouter()

# Include endpoint routers with centralized route configuration
api_router.include_router(
    resumes.router,
    prefix=APIRoutes.RESUMES_PREFIX,
    tags=[APITags.RESUMES]
)

api_router.include_router(
    jobs.router,
    prefix=APIRoutes.JOBS_PREFIX,
    tags=[APITags.JOBS]
)

