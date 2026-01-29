"""
Job analysis API endpoints.
"""
from fastapi import APIRouter, HTTPException, status
from typing import Dict, Any

from app.schemas.job import JobDescriptionRequest, JobAnalysisResponse
from app.core.logger import get_logger
from app.core.exceptions import ApplicationError, JobAnalyzerError
from app.api.routes import APIRoutes, ROUTE_SUMMARIES, ROUTE_DESCRIPTIONS
from app.services import job_service  # Import shared instance

logger = get_logger(__name__)
router = APIRouter()



@router.post(
    APIRoutes.JOB_ANALYZE,
    response_model=JobAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary=ROUTE_SUMMARIES[APIRoutes.JOB_ANALYZE],
    description=ROUTE_DESCRIPTIONS[APIRoutes.JOB_ANALYZE]
)
async def analyze_job_description(request: JobDescriptionRequest) -> Dict[str, Any]:
    """
    Analyze a job description and extract requirements.
    
    This endpoint accepts either:
    1. A raw job description text to be analyzed using NLP/ML
    2. Structured data (required_skills, preferred_skills, experience_years, education_requirements)
    3. Both (structured data takes precedence, job description provides fallback)
    
    When structured data is provided, it uses those values directly.
    When only job description is provided, it uses NLP and ML techniques to extract:
    - Required and preferred skills
    - Years of experience needed
    - Education requirements
    - Job responsibilities
    
    Args:
        request: Job description request containing either raw job text or structured data
        
    Returns:
        Job analysis response with extracted requirements
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info("Received job analysis request")
        result = job_service.analyze_job_description(
            job_description=request.job_description,
            required_skills=request.required_skills,
            preferred_skills=request.preferred_skills,
            experience_years=request.experience_years,
            education_requirements=request.education_requirements
        )
        return result
    except JobAnalyzerError as e:
        logger.error(f"Job analysis failed: {e.message}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error_code": e.error_code.value,
                "message": e.message,
                "details": e.details
            }
        )
    except Exception as e:
        logger.error(f"Unexpected error in job analysis: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )

