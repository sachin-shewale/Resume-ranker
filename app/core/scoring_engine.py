from typing import Dict, List, Any, Optional
import re

import numpy as np
import spacy
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from .config import settings


class ScoringEngine:
    def __init__(self):
        self.model = SentenceTransformer(settings.SENTENCE_TRANSFORMER_MODEL)
        self.nlp = spacy.load(settings.SPACY_MODEL)
        self.similarity_threshold = settings.SIMILARITY_THRESHOLD

    # =========================================================
    # MAIN ENTRY
    # =========================================================
    def calculate_overall_score(
        self,
        resume_text: str,
        job_requirements: Dict[str, Any],
        weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:

        if weights is None:
            weights = settings.SCORE_WEIGHTS

        required_skills = job_requirements.get("required_skills", [])
        preferred_skills = job_requirements.get("preferred_skills", [])

        required_skill_score = self.calculate_skill_match(
            resume_text, required_skills
        )
        preferred_skill_score = self.calculate_skill_match(
            resume_text, preferred_skills
        )

        # Required skills matter more
        skill_score = (
            required_skill_score * 0.75 +
            preferred_skill_score * 0.25
        )

        # Penalize if required skills are weak
        if required_skills and required_skill_score < 0.4:
            skill_score *= 0.5

        experience_score = self.calculate_experience_match(
            resume_text,
            job_requirements.get("experience_years", 0)
        )

        education_score = self.calculate_education_match(
            resume_text,
            job_requirements.get("education_levels", [])
        )

        keyword_score = self.calculate_keyword_match(
            resume_text,
            settings.RELEVANT_KEYWORDS
        )

        overall_score = (
            skill_score * weights["skills"] +
            experience_score * weights["experience"] +
            education_score * weights["education"] +
            keyword_score * weights["keywords"]
        )

        # Global penalties
        if experience_score < 0.3:
            overall_score *= 0.7

        overall_score = max(0.0, min(1.0, overall_score))

        return {
            "overall_score": round(overall_score, 3),
            "skill_score": round(skill_score, 3),
            "required_skill_score": round(required_skill_score, 3),
            "preferred_skill_score": round(preferred_skill_score, 3),
            "experience_score": round(experience_score, 3),
            "education_score": round(education_score, 3),
            "keyword_score": round(keyword_score, 3),
            "weights": weights
        }

    # =========================================================
    # SKILLS (semantic, weighted)
    # =========================================================
    def calculate_skill_match(self, resume_text: str, skills: List[str]) -> float:
        if not skills:
            return 0.0

        skill_embeddings = self.model.encode(
            skills, normalize_embeddings=True
        )
        resume_embedding = self.model.encode(
            [resume_text], normalize_embeddings=True
        )

        similarities = cosine_similarity(
            resume_embedding, skill_embeddings
        )[0]

        valid_scores = [
            sim for sim in similarities if sim >= self.similarity_threshold
        ]

        if not valid_scores:
            return 0.0

        return float(min(1.0, np.mean(valid_scores)))

    # =========================================================
    # EXPERIENCE (capped curve)
    # =========================================================
    def calculate_experience_match(self, resume_text: str, required_years: int) -> float:
        if required_years <= 0:
            return 1.0

        resume_years = self._extract_experience_years(resume_text)

        if resume_years <= 0:
            return 0.0

        ratio = resume_years / required_years

        if ratio >= 1.0:
            return 1.0
        elif ratio >= 0.7:
            return 0.8
        elif ratio >= 0.5:
            return 0.6
        else:
            return 0.3

    # =========================================================
    # EDUCATION (rank-based)
    # =========================================================
    def calculate_education_match(
        self, resume_text: str, required_education: List[str]
    ) -> float:

        if not required_education:
            return 1.0

        resume_levels = self._extract_education_levels(resume_text)
        if not resume_levels:
            return 0.0

        EDU_RANK = {
            "high school": 1,
            "associate": 2,
            "bachelors": 3,
            "masters": 4,
            "phd": 5
        }

        resume_rank = max(EDU_RANK.get(l, 0) for l in resume_levels)
        required_rank = max(
            EDU_RANK.get(l.lower(), 0) for l in required_education
        )

        if resume_rank >= required_rank:
            return 1.0

        return resume_rank / required_rank

    # =========================================================
    # KEYWORDS (low influence)
    # =========================================================
    def calculate_keyword_match(self, resume_text: str, keywords: List[str]) -> float:
        if not keywords:
            return 0.0

        text = resume_text.lower()
        matches = sum(1 for k in keywords if k.lower() in text)

        # Cap keyword influence
        return min(0.3, matches / len(keywords))

    # =========================================================
    # HELPERS
    # =========================================================
    def _extract_experience_years(self, text: str) -> int:
        patterns = [
            r'(\d+)\s*\+?\s*(?:years?|yrs?)\s+of\s+experience',
            r'(\d+)\s*\+?\s*(?:years?|yrs?)',
            r'experience\s+of\s+(\d+)\s*(?:years?|yrs?)'
        ]

        max_years = 0
        for pattern in patterns:
            for match in re.findall(pattern, text, re.IGNORECASE):
                try:
                    max_years = max(max_years, int(match))
                except ValueError:
                    pass

        return max_years

    def _extract_education_levels(self, text: str) -> List[str]:
        education_terms = {
            "phd": ["phd", "ph.d", "doctorate"],
            "masters": ["master", "msc", "ms", "mba", "m.tech"],
            "bachelors": ["bachelor", "bsc", "bs", "b.tech", "ba"],
            "associate": ["associate", "aas"],
            "high school": ["high school", "hs diploma", "ged"]
        }

        found = set()
        text_lower = text.lower()

        for level, terms in education_terms.items():
            if any(term in text_lower for term in terms):
                found.add(level)

        return list(found)
