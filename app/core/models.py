"""
Database models for the resume ranker application.
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

from app.schemas.enums import JobStatus, ResumeStatus

Base = declarative_base()


class Job(Base):
    """Job description model."""
    
    __tablename__ = "jobs"
    
    id = Column(String(50), primary_key=True, index=True)
    raw_description = Column(Text, nullable=False)
    
    # Extracted requirements stored as JSON
    required_skills = Column(JSON, default=list)
    preferred_skills = Column(JSON, default=list)
    experience_years = Column(Integer, nullable=True)
    education_levels = Column(JSON, default=list)
    responsibilities = Column(JSON, default=list)
    
    # Metadata
    status = Column(SQLEnum(JobStatus), default=JobStatus.ACTIVE, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "job_id": self.id,
            "raw_description": self.raw_description,
            "requirements": {
                "required_skills": self.required_skills or [],
                "preferred_skills": self.preferred_skills or [],
                "experience_years": self.experience_years,
                "education_levels": self.education_levels or [],
                "responsibilities": self.responsibilities or []
            },
            "status": self.status.value,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }


class Resume(Base):
    """Resume model."""
    
    __tablename__ = "resumes"
    
    id = Column(String(50), primary_key=True, index=True)
    file_name = Column(String(255), nullable=False)
    
    # Extracted content
    raw_text = Column(Text, nullable=True)
    clean_text = Column(Text, nullable=True)
    
    # Metadata
    status = Column(SQLEnum(ResumeStatus), default=ResumeStatus.PROCESSED, nullable=False)
    file_size = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "resume_id": self.id,
            "file_name": self.file_name,
            "raw_text": self.raw_text,
            "clean_text": self.clean_text,
            "status": self.status.value,
            "file_size": self.file_size,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
