"""
Enumerations for type safety across the application.
"""
from enum import Enum


class FileType(str, Enum):
    """Supported file types for resume upload."""
    PDF = "application/pdf"
    DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    DOC = "application/msword"
    TXT = "text/plain"

    @classmethod
    def get_allowed_types(cls) -> list[str]:
        """Get list of allowed MIME types."""
        return [file_type.value for file_type in cls]

    @classmethod
    def get_extensions(cls) -> list[str]:
        """Get list of file extensions."""
        return [".pdf", ".docx", ".doc", ".txt"]


class EducationLevel(str, Enum):
    """Education levels in hierarchical order."""
    HIGH_SCHOOL = "high_school"
    ASSOCIATE = "associate"
    BACHELOR = "bachelor"
    MASTER = "master"
    PHD = "phd"
    DOCTORATE = "doctorate"

    @classmethod
    def get_display_name(cls, level: str) -> str:
        """Get human-readable display name."""
        display_names = {
            cls.HIGH_SCHOOL.value: "High School",
            cls.ASSOCIATE.value: "Associate's Degree",
            cls.BACHELOR.value: "Bachelor's Degree",
            cls.MASTER.value: "Master's Degree",
            cls.PHD.value: "PhD",
            cls.DOCTORATE.value: "Doctorate",
        }
        return display_names.get(level, level.replace("_", " ").title())

    @classmethod
    def get_level_rank(cls, level: str) -> int:
        """Get numeric ranking for education level (higher = more advanced)."""
        rankings = {
            cls.HIGH_SCHOOL.value: 1,
            cls.ASSOCIATE.value: 2,
            cls.BACHELOR.value: 3,
            cls.MASTER.value: 4,
            cls.PHD.value: 5,
            cls.DOCTORATE.value: 5,  # PhD and Doctorate are equivalent
        }
        return rankings.get(level, 0)


class JobStatus(str, Enum):
    """Job posting status."""
    DRAFT = "draft"
    ACTIVE = "active"
    CLOSED = "closed"
    ARCHIVED = "archived"


class ResumeStatus(str, Enum):
    """Resume processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"


class ScoreCategory(str, Enum):
    """Categories for resume scoring."""
    SKILLS = "skills"
    EXPERIENCE = "experience"
    EDUCATION = "education"
    KEYWORDS = "keywords"

    @classmethod
    def get_all_categories(cls) -> list[str]:
        """Get all scoring categories."""
        return [category.value for category in cls]


class ErrorCode(str, Enum):
    """Application error codes."""
    # File-related errors
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
    FILE_TYPE_NOT_SUPPORTED = "FILE_TYPE_NOT_SUPPORTED"
    FILE_CORRUPTED = "FILE_CORRUPTED"
    FILE_EMPTY = "FILE_EMPTY"
    
    # Processing errors
    PARSING_FAILED = "PARSING_FAILED"
    ANALYSIS_FAILED = "ANALYSIS_FAILED"
    SCORING_FAILED = "SCORING_FAILED"
    
    # Data errors
    INVALID_INPUT = "INVALID_INPUT"
    MISSING_REQUIRED_FIELD = "MISSING_REQUIRED_FIELD"
    INVALID_WEIGHTS = "INVALID_WEIGHTS"
    
    # Resource errors
    JOB_NOT_FOUND = "JOB_NOT_FOUND"
    RESUME_NOT_FOUND = "RESUME_NOT_FOUND"
    
    # System errors
    INTERNAL_ERROR = "INTERNAL_ERROR"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
