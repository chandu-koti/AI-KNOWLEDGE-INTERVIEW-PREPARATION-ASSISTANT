import logging
from typing import Any, Dict
from src.analysis.scoring import calculate_match_score, run_gap_analysis
from src.analytics.metrics import (
    calculate_resume_strength_score, calculate_skill_coverage,
    calculate_gap_percentage, calculate_interview_readiness
)

logger = logging.getLogger("ai_interview_assistant.agents.gap_analyzer")

class GapAnalyzerAgent:
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("GapAnalyzerAgent: Running gap analysis and score calculations.")
        
        # Inputs from previous nodes
        candidate_skills = state.get("skills", [])
        candidate_exp = state.get("candidate_experience", 0)
        candidate_edu = state.get("candidate_education", "None")
        
        required_skills = state.get("required_skills", [])
        required_exp = state.get("required_experience", 0)
        required_edu = state.get("required_education", "None")

        # 1. Match Scoring
        score_breakdown = calculate_match_score(
            candidate_skills=candidate_skills,
            candidate_exp=candidate_exp,
            candidate_edu=candidate_edu,
            jd_skills=required_skills,
            jd_exp=required_exp,
            jd_edu=required_edu
        )
        overall_match_score = score_breakdown["overall_match_score"]

        # 2. Gap analysis
        gap_results = run_gap_analysis(candidate_skills, required_skills)
        strengths = gap_results["strengths"]
        missing_skills = gap_results["missing_skills"]
        recommended_learning = gap_results["recommended_learning"]

        # 3. Analytics Heuristics
        resume_strength_score = calculate_resume_strength_score(
            candidate_skills=candidate_skills,
            candidate_exp=candidate_exp,
            candidate_edu=candidate_edu
        )
        skill_coverage = calculate_skill_coverage(candidate_skills, required_skills)
        gap_percentage = calculate_gap_percentage(candidate_skills, required_skills)
        interview_readiness = calculate_interview_readiness(overall_match_score, gap_percentage)

        # Generate a textual summary for feedback
        feedback = (
            f"Candidate Match Score: {overall_match_score}%\n"
            f"Skills Score: {score_breakdown['skills_score']}%, "
            f"Experience Score: {score_breakdown['experience_score']}%, "
            f"Education Score: {score_breakdown['education_score']}%\n"
            f"Resume Strength: {resume_strength_score}%, Readiness: {interview_readiness}%"
        )

        logger.info(f"GapAnalyzerAgent: Execution complete. Match score is {overall_match_score}%.")
        return {
            "match_score": overall_match_score,
            "match_score_breakdown": score_breakdown,
            "strengths": strengths,
            "missing_skills": missing_skills,
            "recommended_learning": recommended_learning,
            "resume_strength_score": resume_strength_score,
            "skill_coverage": skill_coverage,
            "gap_percentage": gap_percentage,
            "interview_readiness": interview_readiness,
            "feedback": feedback
        }
