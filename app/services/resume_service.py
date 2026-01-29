"""
Resume parsing and ranking service with database persistence.
"""
from typing import Dict, List, Any, Optional
import uuid

from app.core.resume_parser import ResumeParser
from app.core.scoring_engine import ScoringEngine
from app.core.logger import get_logger
from app.core.exceptions import (
    ResumeParserError,
    ResumeNotFoundError,
    JobNotFoundError,
    ScoringEngineError
)
from app.core.config import settings
from app.core.database import get_db_session
from app.core.models import Resume
from app.schemas.enums import ResumeStatus

logger = get_logger(__name__)


class ResumeService:
    """Service for parsing and ranking resumes."""
    
    def __init__(self, job_service=None):
        self.parser = ResumeParser()
        self.scoring_engine = ScoringEngine()
        self.job_service = job_service  # Injected dependency
        logger.info("ResumeService initialized with database backend")

    def parse_resume(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a resume file and extract structured data.
        
        Args:
            file_path: Path to resume file
            
        Returns:
            Dictionary with resume_id and parsed data
            
        Raises:
            ResumeParserError: If parsing fails
        """
        resume_id = f"resume_{str(uuid.uuid4())[:8]}"
        
        try:
            logger.info(f"Parsing resume", extra={"resume_id": resume_id, "file_path": file_path})
            parsed_data = self.parser.parse_resume(file_path)
            
            # Extract text from parser output (parser returns "text" field, not "raw_text"/"clean_text")
            extracted_text = parsed_data.get("text", "")
            
            # Save to database
            with get_db_session() as db:
                resume = Resume(
                    id=resume_id,
                    file_name=parsed_data.get("file_name", "unknown"),
                    raw_text=extracted_text,  # Store as both raw and clean for now
                    clean_text=extracted_text,
                    file_size=parsed_data.get("file_size"),
                    status=ResumeStatus.PROCESSED
                )
                db.add(resume)
                db.commit()

            
            logger.info(
                f"Resume parsed and saved successfully",
                extra={
                    "resume_id": resume_id,
                    "file_name": parsed_data.get("file_name"),
                    "text_length": len(extracted_text)
                }
            )

            
            return {"resume_id": resume_id, **parsed_data}
        except Exception as e:
            logger.error(
                f"Failed to parse resume",
                extra={"resume_id": resume_id, "error": str(e)},
                exc_info=True
            )
            raise ResumeParserError(
                f"Failed to parse resume: {str(e)}",
                details={"resume_id": resume_id, "file_path": file_path}
            )

    def get_resume(self, resume_id: str) -> Dict[str, Any]:
        """
        Retrieve resume by ID from database.
        
        Args:
            resume_id: Resume identifier
            
        Returns:
            Resume data
            
        Raises:
            ResumeNotFoundError: If resume not found
        """
        with get_db_session() as db:
            resume = db.query(Resume).filter(Resume.id == resume_id).first()
            
            if not resume:
                logger.warning(f"Resume not found", extra={"resume_id": resume_id})
                raise ResumeNotFoundError(resume_id)
            
            return resume.to_dict()

    def rank_resumes(
        self,
        job_id: str,
        resume_ids: List[str],
        weights: Optional[Dict[str, float]] = None,
        top_n: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Rank resumes based on job requirements.
        
        Args:
            job_id: Job ID to rank against
            resume_ids: List of resume IDs to rank
            weights: Optional custom scoring weights
            top_n: Optional limit on number of results
            
        Returns:
            Ranked resumes with scores
            
        Raises:
            JobNotFoundError: If job not found
            ResumeNotFoundError: If any resume not found
            ScoringEngineError: If scoring fails
        """
        logger.info(
            f"Ranking resumes",
            extra={
                "job_id": job_id,
                "resume_count": len(resume_ids),
                "top_n": top_n
            }
        )
        
        # Get job requirements from job service
        if self.job_service:
            job_data = self.job_service.get_job(job_id)
            job_requirements = job_data.get("requirements", {})
        else:
            raise JobNotFoundError(job_id)
        
        # Use default weights if not provided
        if weights is None:
            weights = settings.SCORE_WEIGHTS
        
        ranked = []
        
        with get_db_session() as db:
            for resume_id in resume_ids:
                resume = db.query(Resume).filter(Resume.id == resume_id).first()
                
                if not resume:
                    logger.warning(f"Resume not found during ranking", extra={"resume_id": resume_id})
                    raise ResumeNotFoundError(resume_id)
                
                try:
                    scores = self.scoring_engine.calculate_overall_score(
                        resume_text=resume.clean_text or "",
                        job_requirements=job_requirements,
                        weights=weights
                    )
                    
                    ranked.append({
                        "resume_id": resume_id,
                        "file_name": resume.file_name,
                        "overall_score": scores["overall_score"],
                        "score_breakdown": {
                            "skill_score": scores["skill_score"],
                            "experience_score": scores["experience_score"],
                            "education_score": scores["education_score"],
                            "keyword_score": scores["keyword_score"]
                        }
                    })
                except Exception as e:
                    logger.error(
                        f"Failed to score resume",
                        extra={"resume_id": resume_id, "error": str(e)},
                        exc_info=True
                    )
                    raise ScoringEngineError(
                        f"Failed to score resume {resume_id}: {str(e)}",
                        details={"resume_id": resume_id, "job_id": job_id}
                    )
        
        # Sort by overall score in descending order
        ranked.sort(key=lambda x: x["overall_score"], reverse=True)
        
        # Add rank numbers
        for idx, resume in enumerate(ranked, start=1):
            resume["rank"] = idx
        
        # Apply top_n filter if specified
        if top_n is not None:
            ranked = ranked[:top_n]
        
        logger.info(
            f"Resumes ranked successfully",
            extra={
                "job_id": job_id,
                "total_ranked": len(ranked),
                "top_score": ranked[0]["overall_score"] if ranked else 0
            }
        )
        
        return {
            "job_id": job_id,
            "total_resumes": len(ranked),
            "ranked_resumes": ranked,
            "weights_used": weights
        }


