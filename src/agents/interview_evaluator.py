import logging
from typing import Any, Dict
from pydantic import BaseModel, Field
from src.llm.client import MockLLMClient

logger = logging.getLogger("ai_interview_assistant.agents.interview_evaluator")

class EvaluationResult(BaseModel):
    communication_score: float = Field(..., description="0 to 10")
    technical_score: float = Field(..., description="0 to 10")
    confidence_score: float = Field(..., description="0 to 10")
    problem_solving_score: float = Field(..., description="0 to 10")
    overall_score: float = Field(..., description="0 to 10")
    feedback: str

class InterviewEvaluatorAgent:
    def __init__(self, llm_client: MockLLMClient = None):
        self.llm_client = llm_client or MockLLMClient()

    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("InterviewEvaluatorAgent: Evaluating candidate responses.")
        
        # This evaluator is structured for future workflow expansion or standalone execution.
        candidate_answers = state.get("candidate_answers", {})
        
        prompt = f"Evaluate the following interview responses: {candidate_answers}."
        result = self.llm_client.generate_structured(prompt, EvaluationResult)
        
        return {
            "evaluation_scores": {
                "communication_score": result.communication_score,
                "technical_score": result.technical_score,
                "confidence_score": result.confidence_score,
                "problem_solving_score": result.problem_solving_score,
            },
            "overall_score": result.overall_score,
            "feedback": result.feedback
        }
