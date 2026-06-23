import logging
from typing import Any, Dict
from src.analysis.question_generator import generate_questions

logger = logging.getLogger("ai_interview_assistant.agents.question_generator")

class QuestionGeneratorAgent:
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("QuestionGeneratorAgent: Generating structured interview questions.")
        
        candidate_skills = state.get("skills", [])
        missing_skills = state.get("missing_skills", [])
        
        # Call the deterministic question generation module
        questions = generate_questions(candidate_skills, missing_skills)
        
        logger.info(f"QuestionGeneratorAgent: Generated {len(questions)} categorized questions.")
        return {"questions": questions}
