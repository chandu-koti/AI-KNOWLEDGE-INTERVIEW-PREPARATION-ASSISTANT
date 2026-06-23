import json
import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from src.db.models import AnalysisResult, Resume
from src.interview.question_bank import get_questions_by_criteria

logger = logging.getLogger("ai_interview_assistant.interview.question_selector")

DIFFICULTY_ORDER = ["easy", "medium", "hard"]

def adjust_difficulty(current_diff: str, last_score: float) -> str:
    """Computes next difficulty level based on candidate performance score."""
    if last_score >= 75.0:
        # Escalate difficulty
        if current_diff == "easy":
            return "medium"
        elif current_diff == "medium":
            return "hard"
    elif last_score < 50.0:
        # De-escalate difficulty
        if current_diff == "hard":
            return "medium"
        elif current_diff == "medium":
            return "easy"
            
    return current_diff

def select_next_question(
    db: Session,
    resume_id: int,
    jd_id: int,
    current_difficulty: str,
    answered_questions: List[str]
) -> Dict[str, str]:
    """
    Selects the next question matching target difficulty.
    Precedence:
      1. Customized gap questions from AnalysisResult.
      2. Static Question Bank matching candidate extracted skills.
      3. General static Question Bank questions.
    Returns:
      {"question": str, "difficulty": str, "topic": str, "category": str}
    """
    # 1. Try to fetch from custom AnalysisResult questions
    analysis = db.query(AnalysisResult).filter(
        AnalysisResult.resume_id == resume_id,
        AnalysisResult.jd_id == jd_id
    ).first()

    if analysis and analysis.questions:
        try:
            custom_questions = json.loads(analysis.questions)
            # Custom questions are stored as: [{"question": "...", "category": "...", "difficulty": "..."}]
            for q in custom_questions:
                q_text = q["question"]
                q_diff = q.get("difficulty", "easy").lower()
                if q_text not in answered_questions and q_diff == current_difficulty:
                    logger.info(f"Selected customized question: '{q_text}'")
                    return {
                        "question": q_text,
                        "difficulty": q_diff,
                        "topic": "Gap Analysis",
                        "category": q.get("category", "gap_based")
                    }
        except Exception as e:
            logger.error(f"Error parsing custom questions: {e}")

    # 2. Try static Question Bank matching candidate's extracted skills
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    candidate_skills = []
    if resume and resume.parsed_text:
        # Simple extraction or fallback to DB skills mapping in AnalysisResult
        if analysis and analysis.skills:
            try:
                skills_dict = json.loads(analysis.skills)
                for items in skills_dict.values():
                    candidate_skills.extend(items)
            except Exception:
                pass
                
    # If no skills fetched, default to generic topics
    if not candidate_skills:
        candidate_skills = ["Python", "FastAPI", "PostgreSQL", "LangGraph"]

    for skill in candidate_skills:
        options = get_questions_by_criteria(topic=skill, difficulty=current_difficulty)
        for opt in options:
            if opt["question"] not in answered_questions:
                logger.info(f"Selected skill match question: '{opt['question']}'")
                return opt

    # 3. Fallback to any unanswered question in the Question Bank matching target difficulty
    options = get_questions_by_criteria(difficulty=current_difficulty)
    for opt in options:
        if opt["question"] not in answered_questions:
            logger.info(f"Selected general bank question: '{opt['question']}'")
            return opt

    # 4. Final safety backup: return any unanswered question regardless of difficulty
    for opt in get_questions_by_criteria():
        if opt["question"] not in answered_questions:
            logger.info(f"Selected general backup question: '{opt['question']}'")
            return opt

    # absolute fallback
    return {
        "question": "Describe a difficult system integration challenge you solved.",
        "difficulty": "medium",
        "topic": "General",
        "category": "project"
    }
