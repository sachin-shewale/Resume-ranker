import os
import magic
import pdfplumber
from docx import Document
from typing import Dict, Any, Optional
import re

class ResumeParser:
    def __init__(self):
        self.mime = magic.Magic(mime=True)
    
    def parse_resume(self, file_path: str) -> Dict[str, Any]:
        """Parse resume file and return structured data."""
        file_type = self._get_file_type(file_path)
        text = self._extract_text(file_path, file_type)
        clean_text = self._clean_text(text)
        
        return {
            "file_name": os.path.basename(file_path),
            "file_type": file_type,
            "text": clean_text,
            "file_size": os.path.getsize(file_path)
        }
    
    def _get_file_type(self, file_path: str) -> str:
        """Determine the file type using python-magic."""
        return self.mime.from_file(file_path)
    
    def _extract_text(self, file_path: str, file_type: str) -> str:
        """Extract text based on file type."""
        if file_type == "application/pdf":
            return self._extract_text_from_pdf(file_path)
        elif file_type in ["application/msword", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
            return self._extract_text_from_docx(file_path)
        elif file_type == "text/plain":
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def _extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        text = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text.append(page.extract_text() or "")
        return "\n".join(text)
    
    def _extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        doc = Document(file_path)
        return "\n".join([paragraph.text for paragraph in doc.paragraphs])
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text
