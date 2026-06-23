import logging
from typing import Any, Dict
from src.analysis.jd_parser import (
    extract_jd_title, extract_jd_skills, extract_jd_preferred_skills,
    extract_jd_experience, extract_jd_education
)
from src.resume.skills import flatten_skills

logger = logging.getLogger("ai_interview_assistant.agents.jd_analyzer")

class JDAnalyzerAgent:
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("JDAnalyzerAgent: Analyzing job description text.")
        jd_text = state.get("job_description", "")
        
        # Parse job details using independent JD parser
        jd_title = extract_jd_title(jd_text)
        jd_categorized_skills = extract_jd_skills(jd_text)
        required_skills = flatten_skills(jd_categorized_skills)
        jd_preferred_skills = extract_jd_preferred_skills(jd_text)
        required_experience = extract_jd_experience(jd_text)
        required_education = extract_jd_education(jd_text)
        
        logger.info(
            f"JDAnalyzerAgent: Title: '{jd_title}', Reqs: {len(required_skills)} skills, "
            f"{required_experience} years, degree: {required_education}."
        )
        
        return {
            "jd_title": jd_title,
            "jd_categorized_skills": jd_categorized_skills,
            "required_skills": required_skills,
            "jd_preferred_skills": jd_preferred_skills,
            "required_experience": required_experience,
            "required_education": required_education
        }
