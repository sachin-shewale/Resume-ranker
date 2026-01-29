"""
Resume upload and ranking API endpoints.
"""
from fastapi import APIRouter, File, UploadFile, HTTPException, status
from typing import List, Dict, Any
from pathlib import Path
import tempfile
import shutil
import magic

from app.core.config import settings
from app.schemas.resume import (
    ResumeUploadResponse,
    ResumeRankRequest,
    ResumeRankResponse
)
from app.core.logger import get_logger
from app.core.exceptions import (
    ApplicationError,
    FileValidationError,
    FileTooLargeError,
    FileEmptyError,
    ResumeParserError,
    ResumeNotFoundError,
    JobNotFoundError,
    ScoringEngineError
)
from app.api.routes import APIRoutes, ROUTE_SUMMARIES, ROUTE_DESCRIPTIONS
from app.services import job_service, resume_service  # Import shared instances

logger = get_logger(__name__)
router = APIRouter()



def validate_file(file: UploadFile) -> None:
    """
    Validate uploaded file.
    
    Args:
        file: Uploaded file
        
    Raises:
        FileValidationError: If file type not allowed
        FileTooLargeError: If file exceeds size limit
    """
    # Validate file type
    if file.content_type not in settings.ALLOWED_FILE_TYPES:
        logger.warning(
            f"Invalid file type",
            extra={"content_type": file.content_type, "uploaded_file": file.filename}
        )
        raise FileValidationError(
            f"File type not allowed. Allowed types: {', '.join(settings.ALLOWED_FILE_TYPES)}",
            details={"content_type": file.content_type}
        )
    
    # Note: File size validation should happen after reading
    # FastAPI doesn't provide file size before reading the content


@router.post(
    APIRoutes.RESUME_UPLOAD,
    response_model=ResumeUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary=ROUTE_SUMMARIES[APIRoutes.RESUME_UPLOAD],
    description=ROUTE_DESCRIPTIONS[APIRoutes.RESUME_UPLOAD]
)
async def upload_resume(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Upload and parse a resume file.
    
    Supported formats:
    - PDF (.pdf)
    - Microsoft Word (.doc, .docx)
    - Plain Text (.txt)
    
    The file will be parsed to extract text content for later matching against job requirements.
    
    Args:
        file: Resume file to upload
        
    Returns:
        Upload response with resume ID and processing status
        
    Raises:
        HTTPException: If file validation or parsing fails
    """
    temp_dir = None
    
    try:
        # Validate file type
        validate_file(file)
        
        # Create temporary directory
        temp_dir = Path(tempfile.mkdtemp())
        file_path = temp_dir / file.filename
        
        logger.info(f"Processing resume upload", extra={"uploaded_file": file.filename})
        
        # Save file to temp location
        with file_path.open("wb") as buffer:
            content = await file.read()
            
            # Validate file size
            if len(content) > settings.MAX_FILE_SIZE:
                raise FileTooLargeError(len(content), settings.MAX_FILE_SIZE)
            
            # Check if file is empty
            if len(content) == 0:
                raise FileEmptyError()
            
            buffer.write(content)
        
        # Parse resume
        parsed_data = resume_service.parse_resume(str(file_path))
        
        logger.info(
            f"Resume uploaded successfully",
            extra={"resume_id": parsed_data["resume_id"], "uploaded_file": file.filename}
        )
        
        return {
            "resume_id": parsed_data["resume_id"],
            "file_name": file.filename,
            "message": "Resume uploaded and processed successfully"
        }
        
    except FileValidationError as e:
        logger.error(f"File validation failed: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error_code": e.error_code.value,
                "message": e.message,
                "details": e.details
            }
        )
    except FileTooLargeError as e:
        logger.error(f"File too large: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={
                "error_code": e.error_code.value,
                "message": e.message,
                "details": e.details
            }
        )
    except FileEmptyError as e:
        logger.error(f"File is empty: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error_code": e.error_code.value,
                "message": e.message
            }
        )
    except ResumeParserError as e:
        logger.error(f"Resume parsing failed: {e.message}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "error_code": e.error_code.value,
                "message": e.message,
                "details": e.details
            }
        )
    except Exception as e:
        logger.error(f"Unexpected error during resume upload: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )
    finally:
        # Clean up temp directory
        if temp_dir and temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


@router.post(
    APIRoutes.RESUME_RANK,
    response_model=ResumeRankResponse,
    status_code=status.HTTP_200_OK,
    summary=ROUTE_SUMMARIES[APIRoutes.RESUME_RANK],
    description=ROUTE_DESCRIPTIONS[APIRoutes.RESUME_RANK]
)
async def rank_resumes(request: ResumeRankRequest) -> Dict[str, Any]:
    """
    Rank resumes against job requirements.
    
    This endpoint scores each resume based on:
    - Skills match (40% by default)
    - Experience match (30% by default)
    - Education match (20% by default)
    - Keyword match (10% by default)
    
    Custom weights can be provided to adjust the scoring algorithm.
    
    Args:
        request: Ranking request with job ID, resume IDs, and optional weights
        
    Returns:
        Ranked resumes with detailed score breakdown
        
    Raises:
        HTTPException: If ranking fails
    """
    try:
        logger.info(
            f"Ranking resumes",
            extra={
                "job_id": request.job_id,
                "resume_count": len(request.resume_ids)
            }
        )
        
        result = resume_service.rank_resumes(
            job_id=request.job_id,
            resume_ids=request.resume_ids,
            weights=request.weights,
            top_n=request.top_n
        )
        
        return result
        
    except JobNotFoundError as e:
        logger.error(f"Job not found: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error_code": e.error_code.value,
                "message": e.message,
                "details": e.details
            }
        )
    except ResumeNotFoundError as e:
        logger.error(f"Resume not found: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error_code": e.error_code.value,
                "message": e.message,
                "details": e.details
            }
        )
    except ScoringEngineError as e:
        logger.error(f"Scoring failed: {e.message}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error_code": e.error_code.value,
                "message": e.message,
                "details": e.details
            }
        )
    except Exception as e:
        logger.error(f"Unexpected error during ranking: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )

