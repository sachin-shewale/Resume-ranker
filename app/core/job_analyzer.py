import re
from typing import Dict, List, Set, Tuple, Any
import spacy
from .config import settings

class JobAnalyzer:
    def __init__(self):
        self.nlp = spacy.load(settings.SPACY_MODEL)
        self.required_skills: Set[str] = set()
        self.preferred_skills: Set[str] = set()
        self.experience_years: int = 0
        self.education_levels: Set[str] = set()
        self.responsibilities: List[str] = []

    def analyze_job_description(self, job_description: str) -> Dict[str, Any]:
        """Analyze job description and extract requirements."""
        # Reset state
        self.required_skills = set()
        self.preferred_skills = set()
        self.experience_years = 0
        self.education_levels = set()
        self.responsibilities = []

        # Process the entire job description for skills and experience
        self._extract_skills(job_description)
        self._extract_experience(job_description.lower())
        self._extract_education(job_description.lower())
        
        # Process sections for responsibilities
        sections = self._extract_sections(job_description)
        
        # Analyze each section
        for section_name, section_text in sections.items():
            section_text_lower = section_text.lower()
            
            if 'experience' in section_name.lower():
                self._extract_experience(section_text_lower)
            elif 'education' in section_name.lower():
                self._extract_education(section_text_lower)
            elif any(term in section_name.lower() for term in ['skill', 'qualification', 'requirement']):
                self._extract_skills(section_text)
            elif 'responsibilities' in section_name.lower():
                self._extract_responsibilities(section_text)

        return self._get_structured_output()

    def _extract_sections(self, text: str) -> Dict[str, str]:
        """Extract sections from job description text."""
        sections = {}
        current_section = "introduction"
        sections[current_section] = ""
        
        # Common section headers - more comprehensive
        section_headers = [
            r'responsibilities:',
            r'requirements:',
            r'qualifications:',
            r'skills:',
            r'experience:',
            r'education:',
            r'preferred:',
            r'about the role:',
            r'what you\'ll do:',
            r'what we\'re looking for:'
        ]
        
        # Create a combined pattern
        section_pattern = '|'.join(section_headers)
        
        # Split text into sections
        parts = re.split(f'({section_pattern})', text, flags=re.IGNORECASE)
        
        if len(parts) > 1:
            # The first part is the introduction
            sections[current_section] = parts[0].strip()
            
            # Process remaining sections
            for i in range(1, len(parts), 2):
                if i + 1 < len(parts):
                    section_name = parts[i].strip(' :').lower()
                    section_content = parts[i + 1].strip()
                    
                    # Map section names to standard names
                    if 'responsibilit' in section_name or 'what you\'ll do' in section_name:
                        section_name = 'responsibilities'
                    elif 'requirement' in section_name or 'qualification' in section_name or 'what we\'re looking for' in section_name:
                        section_name = 'requirements'
                    elif 'skill' in section_name:
                        section_name = 'skills'
                    elif 'experience' in section_name:
                        section_name = 'experience'
                    elif 'education' in section_name:
                        section_name = 'education'
                    elif 'preferred' in section_name:
                        section_name = 'preferred'
                    
                    sections[section_name] = section_content
        else:
            # No sections found, treat as a single section
            sections[current_section] = text.strip()
            
        return sections

    def _extract_experience(self, text: str) -> None:
        """Extract years of experience from text."""
        # Look for patterns like "X+ years of experience" or "X years' experience"
        patterns = [
            r'(\d+)\s*[+]*\s*(?:years?|yrs?)(?:\s+of)?\s+experience',
            r'experience\s+of\s+(\d+)\s*[+]*\s*(?:years?|yrs?)',
            r'(\d+)\s*-\s*\d+\s*(?:years?|yrs?)(?:\s+of)?\s+experience'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                try:
                    years = max(int(match) for match in matches if match.isdigit())
                    if years > self.experience_years:
                        self.experience_years = years
                except (ValueError, TypeError):
                    continue

    def _extract_education(self, text: str) -> None:
        """Extract education requirements."""
        education_terms = {
            'phd': ['phd', 'ph.d', 'doctorate'],
            'masters': ['master', 'msc', 'ms', 'm.tech', 'm.eng', 'mba'],
            'bachelors': ['bachelor', 'bsc', 'bs', 'b.tech', 'b.eng', 'ba', 'b.com'],
            'associate': ['associate', 'aas', 'aa', 'as'],
            'high school': ['high school', 'hs diploma', 'ged']
        }
        
        for level, terms in education_terms.items():
            if any(term in text.lower() for term in terms):
                self.education_levels.add(level)

    def _extract_skills(self, text: str) -> None:
        """Extract skills from text."""
        text_lower = text.lower()
        
        # Check for skills in the text
        for skill in settings.SKILLS_KEYWORDS:
            if skill.lower() in text_lower:
                self.required_skills.add(skill.lower())
        
        # Also check for compound skills and variations
        compound_skills = {
            'machine learning': ['ml', 'machine learning'],
            'deep learning': ['dl', 'deep learning'],
            'data analysis': ['data analysis', 'analyze data', 'data analytics'],
            'web development': ['web development', 'web dev', 'web applications'],
            'computer vision': ['computer vision', 'cv'],
        }
        
        for canonical, variations in compound_skills.items():
            for variation in variations:
                if variation in text_lower:
                    self.required_skills.add(canonical)
        
        # Check for preferred skills (usually marked with "preferred" or "nice to have")
        if "preferred" in text_lower or "nice to have" in text_lower:
            # Extract the preferred section
            preferred_match = re.search(r'preferred:?\s*(.*?)(?:\n\n|\n[a-z]|$)', text_lower, re.IGNORECASE | re.DOTALL)
            if preferred_match:
                preferred_text = preferred_match.group(1)
                for skill in settings.SKILLS_KEYWORDS:
                    if skill.lower() in preferred_text:
                        self.preferred_skills.add(skill.lower())

    def _extract_responsibilities(self, text: str) -> None:
        """Extract responsibilities from text."""
        # Split by bullet points or newlines
        lines = re.split(r'[\n•\-\*]', text)
        self.responsibilities = [
            line.strip() for line in lines 
            if line.strip() and len(line.strip().split()) > 3
        ]

    def _normalize_skills(self, skills: Set[str]) -> List[str]:
        """Normalize skill names using aliases."""
        normalized = set()
        
        for skill in skills:
            skill_lower = skill.lower()
            found = False
            
            # Check if this skill matches any alias
            for canonical, aliases in settings.SKILL_ALIASES.items():
                if skill_lower in aliases or skill_lower == canonical:
                    normalized.add(canonical)
                    found = True
                    break
            
            # If no alias found, add the original skill
            if not found:
                normalized.add(skill)
        
        return sorted(normalized)

    def _get_structured_output(self) -> Dict[str, Any]:
        """Return structured job requirements with normalized skills."""
        # Normalize skills before returning
        self.required_skills = set(self._normalize_skills(self.required_skills))
        self.preferred_skills = set(self._normalize_skills(self.preferred_skills)) - self.required_skills
        
        return {
            'required_skills': sorted(list(self.required_skills)),
            'preferred_skills': sorted(list(self.preferred_skills)),
            'experience_years': self.experience_years,
            'education_levels': sorted(list(self.education_levels)),
            'responsibilities': self.responsibilities
        }
