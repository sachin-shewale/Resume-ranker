"""
Job-related request and response schemas.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Any

from .enums import JobStatus, EducationLevel


class JobDescriptionRequest(BaseModel):
    """Request schema for analyzing a job description."""
    job_description: Optional[str] = Field(
        None,
        min_length=50,
        max_length=10000,
        description="Full job description text (optional if structured data is provided)",
    )
    
    required_skills: Optional[list[str]] = Field(
        None,
        description="List of required technical skills"
    )
    
    preferred_skills: Optional[list[str]] = Field(
        None,
        description="List of preferred/nice-to-have skills"
    )
    
    experience_years: Optional[int] = Field(
        None,
        ge=0,
        le=50,
        description="Minimum years of experience required"
    )
    
    education_requirements: Optional[list[str]] = Field(
        None,
        description="Required education levels (e.g., 'bachelor', 'master', 'phd')"
    )

    @field_validator("job_description")
    @classmethod
    def validate_job_description(cls, v: Optional[str]) -> Optional[str]:
        """Validate job description is not empty or just whitespace if provided."""
        if v is not None and not v.strip():
            raise ValueError("Job description cannot be empty or whitespace")
        return v.strip() if v else None
    
    def model_post_init(self, __context: Any) -> None:
        """Validate that at least one field is provided."""
        if not self.job_description and not any([
            self.required_skills,
            self.preferred_skills,
            self.experience_years is not None,
            self.education_requirements
        ]):
            raise ValueError(
                "Structured data (required_skills, preferred_skills, "
                "experience_years, education_requirements) must be provided"
            )

    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "required_skills": ["Python", "Machine Learning", "FastAPI"],
                    "preferred_skills": ["TensorFlow", "PyTorch", "Docker"],
                    "experience_years": 5,
                    "education_requirements": ["bachelor", "master"]
                }
            ]
        }


class JobRequirementsResponse(BaseModel):
    """Extracted job requirements."""
    required_skills: list[str] = Field(
        default_factory=list,
        description="List of required technical skills"
    )
    preferred_skills: list[str] = Field(
        default_factory=list,
        description="List of preferred/nice-to-have skills"
    )
    experience_years: Optional[int] = Field(
        None,
        ge=0,
        le=50,
        description="Minimum years of experience required"
    )
    education_levels: list[str] = Field(
        default_factory=list,
        description="Required education levels"
    )
    responsibilities: list[str] = Field(
        default_factory=list,
        description="List of job responsibilities"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "required_skills": ["Python", "Machine Learning", "FastAPI"],
                "preferred_skills": ["TensorFlow", "PyTorch"],
                "experience_years": 5,
                "education_levels": ["bachelor", "master"],
                "responsibilities": [
                    "Analyze data and build ML models",
                    "Build APIs using FastAPI",
                    "Collaborate with teams"
                ]
            }
        }


class JobAnalysisResponse(BaseModel):
    """Response schema for job analysis."""
    job_id: str = Field(..., description="Unique identifier for the analyzed job")
    requirements: JobRequirementsResponse = Field(..., description="Extracted requirements")
    message: str = Field(..., description="Status message")
    status: JobStatus = Field(default=JobStatus.ACTIVE, description="Job status")

    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "job_a1b2c3d4",
                "requirements": {
                    "required_skills": ["Python", "Machine Learning"],
                    "preferred_skills": ["TensorFlow"],
                    "experience_years": 5,
                    "education_levels": ["bachelor", "master"],
                    "responsibilities": ["Build ML models", "Analyze data"]
                },
                "message": "Job description analyzed successfully",
                "status": "active"
            }
        }
