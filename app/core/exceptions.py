"""
Custom exceptions for the resume ranker application.
"""
from typing import Optional, Any
from app.schemas.enums import ErrorCode



class ApplicationError(Exception):
    """Base exception for all application errors."""
    
    def __init__(
        self,
        message: str,
        error_code: ErrorCode = ErrorCode.INTERNAL_ERROR,
        details: Optional[dict[str, Any]] = None
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class FileValidationError(ApplicationError):
    """Raised when file validation fails."""
    
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code=ErrorCode.FILE_TYPE_NOT_SUPPORTED,
            details=details
        )


class FileTooLargeError(ApplicationError):
    """Raised when uploaded file exceeds size limit."""
    
    def __init__(self, file_size: int, max_size: int):
        super().__init__(
            message=f"File size {file_size} bytes exceeds maximum allowed size of {max_size} bytes",
            error_code=ErrorCode.FILE_TOO_LARGE,
            details={"file_size": file_size, "max_size": max_size}
        )


class FileEmptyError(ApplicationError):
    """Raised when uploaded file is empty."""
    
    def __init__(self):
        super().__init__(
            message="File is empty or contains no extractable content",
            error_code=ErrorCode.FILE_EMPTY
        )


class FileCorruptedError(ApplicationError):
    """Raised when file appears to be corrupted."""
    
    def __init__(self, file_type: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"File appears to be corrupted or invalid {file_type}",
            error_code=ErrorCode.FILE_CORRUPTED,
            details=details
        )


class ResumeParserError(ApplicationError):
    """Raised when resume parsing fails."""
    
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code=ErrorCode.PARSING_FAILED,
            details=details
        )


class JobAnalyzerError(ApplicationError):
    """Raised when job description analysis fails."""
    
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code=ErrorCode.ANALYSIS_FAILED,
            details=details
        )


class ScoringEngineError(ApplicationError):
    """Raised when resume scoring fails."""
    
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code=ErrorCode.SCORING_FAILED,
            details=details
        )


class InvalidInputError(ApplicationError):
    """Raised when input validation fails."""
    
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code=ErrorCode.INVALID_INPUT,
            details=details
        )


class JobNotFoundError(ApplicationError):
    """Raised when requested job is not found."""
    
    def __init__(self, job_id: str):
        super().__init__(
            message=f"Job with ID '{job_id}' not found",
            error_code=ErrorCode.JOB_NOT_FOUND,
            details={"job_id": job_id}
        )


class ResumeNotFoundError(ApplicationError):
    """Raised when requested resume is not found."""
    
    def __init__(self, resume_id: str):
        super().__init__(
            message=f"Resume with ID '{resume_id}' not found",
            error_code=ErrorCode.RESUME_NOT_FOUND,
            details={"resume_id": resume_id}
        )


class InvalidWeightsError(ApplicationError):
    """Raised when scoring weights are invalid."""
    
    def __init__(self, message: str):
        super().__init__(
            message=message,
            error_code=ErrorCode.INVALID_WEIGHTS
        )
