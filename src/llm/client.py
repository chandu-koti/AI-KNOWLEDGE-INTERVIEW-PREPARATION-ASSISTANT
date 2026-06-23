from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Type
import json
import logging
from pydantic import BaseModel

logger = logging.getLogger("ai_interview_assistant.llm")

class BaseLLMClient(ABC):
    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate a plain text response for a given prompt."""
        pass

    @abstractmethod
    def generate_structured(self, prompt: str, response_model: Type[BaseModel], system_prompt: Optional[str] = None, **kwargs) -> Any:
        """Generate a structured response adhering to a Pydantic model."""
        pass

class MockLLMClient(BaseLLMClient):
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        logger.info(f"MockLLMClient: Generating text response. Prompt preview: '{prompt[:60]}...'")
        prompt_lower = prompt.lower()
        
        if "feedback" in prompt_lower or "gap" in prompt_lower:
            return "The candidate has a solid foundation in Python and FastAPI. However, there are gaps in PostgreSQL and LangChain. Recommended to prepare on system architecture."
        elif "question" in prompt_lower:
            return "1. Describe a time you deployed a FastAPI application to production. 2. What is your experience with ORMs like SQLAlchemy?"
        return "This is a mock LLM response."

    def generate_structured(self, prompt: str, response_model: Type[BaseModel], system_prompt: Optional[str] = None, **kwargs) -> Any:
        logger.info(f"MockLLMClient: Generating structured response for {response_model.__name__}.")
        prompt_lower = prompt.lower()

        # We will check the response model and return a mock instance populated with relevant mock data.
        
        # Determine the target model and build simulated response
        model_name = response_model.__name__.lower()
        
        # Define mock outputs mapping to model structures
        mock_data: Dict[str, Any] = {}

        if "required" in model_name:
            mock_data = {
                "required_skills": ["Python", "FastAPI", "PostgreSQL", "LangChain", "Kubernetes", "Docker"]
            }
        elif "skill" in model_name or "extractor" in model_name:
            mock_data = {
                "skills": ["Python", "FastAPI", "SQLAlchemy", "Git", "Docker", "REST APIs"]
            }
        elif "jd" in model_name or "job_description" in model_name or "requirement" in model_name:
            mock_data = {
                "required_skills": ["Python", "FastAPI", "PostgreSQL", "LangChain", "Kubernetes", "Docker"]
            }
        elif "gap" in model_name or "match" in model_name:
            mock_data = {
                "missing_skills": ["PostgreSQL", "LangChain", "Kubernetes"],
                "match_score": 66.7,
                "feedback": "The candidate matches 4 out of 6 required skills. Essential database (PostgreSQL) and orchestration (LangChain, Kubernetes) skills are missing."
            }
        elif "question" in model_name:
            mock_data = {
                "questions": [
                    "Can you explain your experience with relational databases and how you would migrate from SQLite to PostgreSQL?",
                    "How have you utilized LangChain or other LLM orchestrators in a production environment?",
                    "Describe your deployment workflow when using Kubernetes and Docker."
                ]
            }
        elif "evaluation" in model_name or "score" in model_name:
            mock_data = {
                "communication_score": 8.5,
                "technical_score": 7.0,
                "confidence_score": 8.0,
                "problem_solving_score": 7.5,
                "overall_score": 7.75,
                "feedback": "Strong communication and solid confidence. Technical depth can be improved, particularly regarding distributed systems design."
            }
        else:
            # Fallback mock object creation
            # Introspect fields to populate basic defaults
            for field_name, field in response_model.model_fields.items():
                annotation = field.annotation
                if annotation == str:
                    mock_data[field_name] = "Mock String Value"
                elif annotation == int:
                    mock_data[field_name] = 1
                elif annotation == float:
                    mock_data[field_name] = 1.0
                elif annotation == bool:
                    mock_data[field_name] = True
                elif getattr(annotation, "__origin__", None) is list:
                    mock_data[field_name] = ["Mock Item 1", "Mock Item 2"]
                elif getattr(annotation, "__origin__", None) is dict:
                    mock_data[field_name] = {"mock_key": "mock_value"}
                else:
                    mock_data[field_name] = None
        
        return response_model(**mock_data)
