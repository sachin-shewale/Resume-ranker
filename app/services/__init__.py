"""
Shared service instances for dependency injection.

This module provides singleton instances of services to ensure
data consistency across different API endpoints.
"""
from app.services.job_service import JobService
from app.services.resume_service import ResumeService

# Create singleton instances
job_service = JobService()
resume_service = ResumeService(job_service=job_service)

# These instances should be imported and used by all endpoints
# to ensure data consistency across the application
