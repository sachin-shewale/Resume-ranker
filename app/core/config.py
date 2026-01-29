from pydantic_settings import BaseSettings
from typing import Dict, List, Optional
from functools import lru_cache
import os
from dotenv import load_dotenv
from enum import Enum

load_dotenv()


class Environment(str, Enum):
    """Application environment."""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    # Application
    PROJECT_NAME: str = "Resume Ranker API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: Environment = Environment(
        os.getenv("ENVIRONMENT", Environment.DEVELOPMENT.value)
    )
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here-change-in-production")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["*"]
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./resume_ranker.db")
    
    # File Uploads
    MAX_FILE_SIZE: int = 5 * 1024 * 1024  # 5MB
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./data/uploads")
    ALLOWED_FILE_TYPES: List[str] = [
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain"
    ]
    
    # AI/ML Models
    SPACY_MODEL: str = "en_core_web_sm"
    SENTENCE_TRANSFORMER_MODEL: str = "all-MiniLM-L6-v2"
    SIMILARITY_THRESHOLD: float = 0.35
    
    # Scoring Weights
    SCORE_WEIGHTS: Dict[str, float] = {
        "skills": 0.4,
        "experience": 0.3,
        "education": 0.2,
        "keywords": 0.1
    }
    
    # Keywords and Skills
    RELEVANT_KEYWORDS: List[str] = [
        "machine learning", "python", "data analysis", "AI", "deep learning",
        "NLP", "computer vision", "pandas", "numpy", "tensorflow", "pytorch"
    ]
    
    SKILLS_KEYWORDS: List[str] = [
        "python", "sql", "tensorflow", "pytorch", "machine learning",
        "data science", "nlp", "deep learning", "statistics",
        "docker", "aws", "pandas", "numpy", "django", "fastapi",
        "gcp", "devops", "web development", "data analysis"
    ]
    
    SKILL_ALIASES: Dict[str, List[str]] = {
        "python": ["python", "strong python skills", "python programming"],
        "fastapi": ["fastapi", "familiarity with fastapi", "apis using fastapi"],
        "data analysis": ["data analysis", "analyze data", "data analytics"],
        "machine learning": ["machine learning", "ml", "deep learning"],
        "sql": ["sql", "database", "postgresql", "mysql"],
    }
    
    CANONICAL_SKILLS: List[str] = [
        "Python",
        "SQL",
        "Machine Learning",
        "Deep Learning",
        "TensorFlow",
        "PyTorch",
        "Data Science",
        "NLP",
        "FastAPI",
        "Django",
        "Docker",
        "AWS",
        "GCP",
        "Statistics",
        "Data Analysis",
        "Pandas",
        "NumPy",
    ]
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO" if ENVIRONMENT != Environment.DEVELOPMENT else "DEBUG")
    LOG_FILE: Optional[str] = os.getenv("LOG_FILE", None)
    LOG_JSON_FORMAT: bool = ENVIRONMENT == Environment.PRODUCTION
    
    # Cache
    CACHE_ENABLED: bool = True
    CACHE_TTL: int = 3600  # 1 hour
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = ENVIRONMENT == Environment.PRODUCTION
    RATE_LIMIT_PER_MINUTE: int = 60
    
    model_config = {"case_sensitive": True, "env_file": ".env"}


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

