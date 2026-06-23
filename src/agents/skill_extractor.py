import logging
from typing import Any, Dict
from src.resume.skills import extract_categorized_skills, flatten_skills
from src.resume.extractor import extract_experience, extract_education

logger = logging.getLogger("ai_interview_assistant.agents.skill_extractor")

class SkillExtractorAgent:
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("SkillExtractorAgent: Analyzing resume text to extract skills and metadata.")
        resume_text = state.get("resume_text", "")
        
        # 1. Deterministic skill matching
        categorized_skills = extract_categorized_skills(resume_text)
        skills = flatten_skills(categorized_skills)
        
        # 2. Extract experience
        candidate_experience = extract_experience(resume_text)
        
        # 3. Extract education
        candidate_education = extract_education(resume_text)
        
        logger.info(f"SkillExtractorAgent: Extracted {len(skills)} skills, {candidate_experience} years, degree: {candidate_education}.")
        return {
            "skills": skills,
            "categorized_skills": categorized_skills,
            "candidate_experience": candidate_experience,
            "candidate_education": candidate_education
        }
