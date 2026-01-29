"""
Centralized route definitions for the API.

This module defines all API endpoints as constants to ensure consistency
and make it easy to update routes without changing multiple files.
"""


class APIRoutes:
    """API route constants."""
    
    # API Version prefix (defined in config)
    API_V1 = "/api/v1"
    
    # Job endpoints
    JOBS_PREFIX = "/jobs"
    JOB_ANALYZE = "/analyze"
    
    # Resume endpoints
    RESUMES_PREFIX = "/resumes"
    RESUME_UPLOAD = "/upload"
    RESUME_RANK = "/rank"
    
    # Health check
    HEALTH = "/health"
    
    @classmethod
    def get_full_path(cls, prefix: str, endpoint: str) -> str:
        """
        Get the full API path.
        
        Args:
            prefix: Route prefix (e.g., JOBS_PREFIX)
            endpoint: Specific endpoint (e.g., JOB_ANALYZE)
            
        Returns:
            Full path combining API version, prefix, and endpoint
        """
        return f"{cls.API_V1}{prefix}{endpoint}"


class APITags:
    """API documentation tags."""
    
    JOBS = "jobs"
    RESUMES = "resumes"
    HEALTH = "health"
    
    @classmethod
    def get_all_tags(cls) -> list[dict[str, str]]:
        """
        Get all tags with descriptions for OpenAPI documentation.
        
        Returns:
            List of tag metadata
        """
        return [
            {
                "name": cls.JOBS,
                "description": "Job description analysis and requirement extraction"
            },
            {
                "name": cls.RESUMES,
                "description": "Resume upload, parsing, and ranking operations"
            },
        ]


# Route documentation
ROUTE_SUMMARIES = {
    APIRoutes.JOB_ANALYZE: "Analyze Job Description",
    APIRoutes.RESUME_UPLOAD: "Upload Resume",
    APIRoutes.RESUME_RANK: "Rank Resumes",
    APIRoutes.HEALTH: "Health Check",
}

ROUTE_DESCRIPTIONS = {
    APIRoutes.JOB_ANALYZE: (
        "Analyze a job description using NLP and ML techniques to extract:\n"
        "- Required and preferred skills\n"
        "- Years of experience\n"
        "- Education requirements\n"
        "- Job responsibilities"
    ),
    APIRoutes.RESUME_UPLOAD: (
        "Upload and parse a resume file. Supported formats:\n"
        "- PDF (.pdf)\n"
        "- Microsoft Word (.doc, .docx)\n"
        "- Plain Text (.txt)\n\n"
        "Maximum file size: 5MB"
    ),
    APIRoutes.RESUME_RANK: (
        "Rank resumes against job requirements using weighted scoring:\n"
        "- Skills match (40% default)\n"
        "- Experience match (30% default)\n"
        "- Education match (20% default)\n"
        "- Keyword match (10% default)\n\n"
        "Custom weights can be provided."
    ),
    APIRoutes.HEALTH: "Check API health and service status",
}
