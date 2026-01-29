"""
Resume-related request and response schemas.
"""
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional

from .enums import ResumeStatus


class ResumeUploadResponse(BaseModel):
    """Response schema for resume upload."""
    resume_id: str = Field(..., description="Unique identifier for the uploaded resume")
    file_name: str = Field(..., description="Original filename")
    message: str = Field(..., description="Status message")
    status: ResumeStatus = Field(
        default=ResumeStatus.PROCESSED,
        description="Processing status"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "resume_id": "resume_x1y2z3",
                "file_name": "john_doe_resume.pdf",
                "message": "Resume uploaded and processed successfully",
                "status": "processed"
            }
        }


class ScoreBreakdown(BaseModel):
    """Detailed breakdown of resume scores."""
    skill_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Skills match score (0-1)"
    )
    experience_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Experience match score (0-1)"
    )
    education_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Education match score (0-1)"
    )
    keyword_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Keyword match score (0-1)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "skill_score": 0.85,
                "experience_score": 1.0,
                "education_score": 1.0,
                "keyword_score": 0.72
            }
        }


class RankedResumeResponse(BaseModel):
    """Individual ranked resume with scores."""
    rank: int = Field(..., ge=1, description="Ranking position (1 = best match)")
    resume_id: str = Field(..., description="Unique resume identifier")
    file_name: str = Field(..., description="Resume filename")
    overall_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Weighted overall match score (0-1)"
    )
    score_breakdown: ScoreBreakdown = Field(..., description="Detailed score breakdown")

    class Config:
        json_schema_extra = {
            "example": {
                "rank": 1,
                "resume_id": "resume_x1y2z3",
                "file_name": "john_doe_resume.pdf",
                "overall_score": 0.89,
                "score_breakdown": {
                    "skill_score": 0.85,
                    "experience_score": 1.0,
                    "education_score": 1.0,
                    "keyword_score": 0.72
                }
            }
        }


class ResumeRankRequest(BaseModel):
    """Request schema for ranking resumes."""
    job_id: str = Field(..., description="Job ID to rank resumes against")
    resume_ids: list[str] = Field(
        ...,
        min_length=1,
        max_length=100,
        description="List of resume IDs to rank"
    )
    weights: Optional[dict[str, float]] = Field(
        None,
        description="Custom scoring weights (must sum to 1.0)"
    )
    top_n: Optional[int] = Field(
        None,
        ge=1,
        le=100,
        description="Return only top N resumes"
    )

    @field_validator("weights")
    @classmethod
    def validate_weights(cls, v: Optional[dict[str, float]]) -> Optional[dict[str, float]]:
        """Validate that weights sum to 1.0 and contain valid categories."""
        if v is None:
            return v
        
        required_keys = {"skills", "experience", "education", "keywords"}
        if set(v.keys()) != required_keys:
            raise ValueError(
                f"Weights must contain exactly these keys: {required_keys}"
            )
        
        total = sum(v.values())
        if not (0.99 <= total <= 1.01):  # Allow small floating-point errors
            raise ValueError(f"Weights must sum to 1.0, got {total}")
        
        for key, value in v.items():
            if not (0.0 <= value <= 1.0):
                raise ValueError(f"Weight for {key} must be between 0 and 1, got {value}")
        
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "job_a1b2c3d4",
                "resume_ids": ["resume_x1y2z3", "resume_p4q5r6"],
                "weights": {
                    "skills": 0.4,
                    "experience": 0.3,
                    "education": 0.2,
                    "keywords": 0.1
                },
                "top_n": 10
            }
        }


class ResumeRankResponse(BaseModel):
    """Response schema for ranked resumes."""
    job_id: str = Field(..., description="Job ID used for ranking")
    total_resumes: int = Field(..., ge=0, description="Total number of resumes ranked")
    ranked_resumes: list[RankedResumeResponse] = Field(
        ...,
        description="Ranked list of resumes (best match first)"
    )
    weights_used: dict[str, float] = Field(
        ...,
        description="Scoring weights used for ranking"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "job_a1b2c3d4",
                "total_resumes": 2,
                "ranked_resumes": [
                    {
                        "rank": 1,
                        "resume_id": "resume_x1y2z3",
                        "file_name": "john_doe_resume.pdf",
                        "overall_score": 0.89,
                        "score_breakdown": {
                            "skill_score": 0.85,
                            "experience_score": 1.0,
                            "education_score": 1.0,
                            "keyword_score": 0.72
                        }
                    }
                ],
                "weights_used": {
                    "skills": 0.4,
                    "experience": 0.3,
                    "education": 0.2,
                    "keywords": 0.1
                }
            }
        }
