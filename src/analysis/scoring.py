import logging
from typing import Dict, List, Any
from src.analysis.recommendations import generate_learning_recommendations

logger = logging.getLogger("ai_interview_assistant.analysis.scoring")

# Degree rank mapping
DEGREE_RANKS = {
    "None": 0,
    "Bachelors": 1,
    "Masters": 2,
    "PhD": 3
}

def calculate_match_score(
    candidate_skills: List[str],
    candidate_exp: int,
    candidate_edu: str,
    jd_skills: List[str],
    jd_exp: int,
    jd_edu: str
) -> Dict[str, float]:
    """
    Computes overall match score and breakdowns:
      - overall_match_score (70% skills + 20% experience + 10% education)
      - skills_score
      - experience_score
      - education_score
    """
    # 1. Skills Score (ratio of candidate skills matching required jd_skills)
    if jd_skills:
        matching_skills = set(candidate_skills).intersection(set(jd_skills))
        skills_score = (len(matching_skills) / len(jd_skills)) * 100.0
    else:
        skills_score = 100.0

    # 2. Experience Score
    if jd_exp > 0:
        experience_score = min(100.0, (candidate_exp / jd_exp) * 100.0)
    else:
        experience_score = 100.0

    # 3. Education Score
    candidate_rank = DEGREE_RANKS.get(candidate_edu, 0)
    jd_rank = DEGREE_RANKS.get(jd_edu, 0)
    
    if jd_rank > 0:
        if candidate_rank >= jd_rank:
            education_score = 100.0
        else:
            education_score = (candidate_rank / jd_rank) * 100.0
    else:
        education_score = 100.0

    # 4. Overall Match Score
    overall_match_score = (skills_score * 0.70) + (experience_score * 0.20) + (education_score * 0.10)

    scores = {
        "overall_match_score": round(overall_match_score, 1),
        "skills_score": round(skills_score, 1),
        "experience_score": round(experience_score, 1),
        "education_score": round(education_score, 1)
    }
    
    logger.info(f"Match Score calculated: {scores}")
    return scores

def run_gap_analysis(candidate_skills: List[str], jd_skills: List[str]) -> Dict[str, Any]:
    """Identifies candidate strengths and skill gaps, producing recommended learning paths."""
    candidate_set = set(candidate_skills)
    jd_set = set(jd_skills)
    
    strengths = list(candidate_set.intersection(jd_set))
    missing_skills = list(jd_set - candidate_set)
    
    recommendations = generate_learning_recommendations(missing_skills)
    
    return {
        "strengths": strengths,
        "missing_skills": missing_skills,
        "recommended_learning": recommendations
    }
