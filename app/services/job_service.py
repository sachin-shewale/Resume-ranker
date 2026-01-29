"""
Job analysis service with database persistence.
"""
from typing import Dict, Any, Optional
import uuid

from app.core.job_analyzer import JobAnalyzer
from app.core.logger import get_logger
from app.core.exceptions import JobNotFoundError, JobAnalyzerError
from app.core.database import get_db_session
from app.core.models import Job
from app.schemas.enums import JobStatus

logger = get_logger(__name__)


class JobService:
    """Service for analyzing and managing job descriptions."""
    
    def __init__(self):
        self.analyzer = JobAnalyzer()
        logger.info("JobService initialized with database backend")

    def analyze_job_description(
        self,
        job_description: Optional[str] = None,
        required_skills: Optional[list[str]] = None,
        preferred_skills: Optional[list[str]] = None,
        experience_years: Optional[int] = None,
        education_requirements: Optional[list[str]] = None
    ) -> Dict[str, Any]:
        """
        Analyze job description and extract requirements.
        
        Can accept either:
        1. A raw job_description text to be analyzed
        2. Structured data (required_skills, preferred_skills, etc.)
        3. Both (structured data takes precedence, job description provides fallback)
        
        Args:
            job_description: Raw job description text (optional if structured data provided)
            required_skills: List of required technical skills
            preferred_skills: List of preferred/nice-to-have skills
            experience_years: Minimum years of experience required
            education_requirements: Required education levels
            
        Returns:
            Dictionary with job_id, requirements, and message
            
        Raises:
            JobAnalyzerError: If analysis fails
        """
        job_id = f"job_{str(uuid.uuid4())[:8]}"
        
        try:
            logger.info(f"Analyzing job description", extra={
                "job_id": job_id,
                "has_description": job_description is not None,
                "has_structured_data": any([required_skills, preferred_skills, 
                                           experience_years is not None, education_requirements])
            })
            
            # Determine if need to run the analyzer
            if job_description and not any([required_skills, preferred_skills, 
                                           experience_years is not None, education_requirements]):
                # Only job description provided - analyze it
                requirements = self.analyzer.analyze_job_description(job_description)
            elif not job_description and any([required_skills, preferred_skills, 
                                             experience_years is not None, education_requirements]):
                # Only structured data provided - use it directly
                requirements = {
                    "required_skills": required_skills or [],
                    "preferred_skills": preferred_skills or [],
                    "experience_years": experience_years,
                    "education_levels": education_requirements or [],
                    "responsibilities": []
                }
            else:
                # Both provided - analyze description and merge with structured data
                # Structured data takes precedence
                analyzed = self.analyzer.analyze_job_description(job_description)
                requirements = {
                    "required_skills": required_skills if required_skills is not None else analyzed.get("required_skills", []),
                    "preferred_skills": preferred_skills if preferred_skills is not None else analyzed.get("preferred_skills", []),
                    "experience_years": experience_years if experience_years is not None else analyzed.get("experience_years"),
                    "education_levels": education_requirements if education_requirements is not None else analyzed.get("education_levels", []),
                    "responsibilities": analyzed.get("responsibilities", [])
                }
            
            # Save to database
            with get_db_session() as db:
                job = Job(
                    id=job_id,
                    raw_description=job_description or "",
                    required_skills=requirements.get("required_skills", []),
                    preferred_skills=requirements.get("preferred_skills", []),
                    experience_years=requirements.get("experience_years"),
                    education_levels=requirements.get("education_levels", []),
                    responsibilities=requirements.get("responsibilities", []),
                    status=JobStatus.ACTIVE
                )
                db.add(job)
                db.commit()
            
            logger.info(
                f"Job description analyzed and saved successfully",
                extra={
                    "job_id": job_id,
                    "skills_count": len(requirements.get("required_skills", []))
                }
            )
            
            return {
                "job_id": job_id,
                "requirements": requirements,
                "message": "Job description analyzed successfully",
                "status": JobStatus.ACTIVE.value
            }
        except Exception as e:
            logger.error(
                f"Failed to analyze job description",
                extra={"job_id": job_id, "error": str(e)},
                exc_info=True
            )
            raise JobAnalyzerError(
                f"Failed to analyze job description: {str(e)}",
                details={"job_id": job_id}
            )
    
    def get_job(self, job_id: str) -> Dict[str, Any]:
        """
        Retrieve job by ID from database.
        
        Args:
            job_id: Job identifier
            
        Returns:
            Job data with raw_description and requirements
            
        Raises:
            JobNotFoundError: If job not found
        """
        with get_db_session() as db:
            job = db.query(Job).filter(Job.id == job_id).first()
            
            if not job:
                logger.warning(f"Job not found", extra={"job_id": job_id})
                raise JobNotFoundError(job_id)
            
            return {
                "raw_description": job.raw_description,
                "requirements": {
                    "required_skills": job.required_skills or [],
                    "preferred_skills": job.preferred_skills or [],
                    "experience_years": job.experience_years,
                    "education_levels": job.education_levels or [],
                    "responsibilities": job.responsibilities or []
                }
            }
    
    def list_jobs(self) -> Dict[str, Any]:
        """List all analyzed jobs from database."""
        with get_db_session() as db:
            jobs = db.query(Job).all()
            return {
                "total": len(jobs),
                "jobs": [job.to_dict() for job in jobs]
            }


