import logging
from typing import Any, Dict
from src.resume.parser import parse_resume

logger = logging.getLogger("ai_interview_assistant.agents.resume_parser")

class ResumeParserAgent:
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("ResumeParserAgent: Parsing resume content.")
        
        resume_name = state.get("resume_name", "")
        resume_bytes = state.get("resume_bytes")
        resume_text = state.get("resume_text", "")
        
        # If we have file bytes and file name, parse them deterministically
        if resume_bytes and resume_name:
            try:
                parsed_text = parse_resume(resume_name, resume_bytes)
                logger.info(f"ResumeParserAgent: Successfully parsed {resume_name}.")
                return {"resume_text": parsed_text}
            except Exception as e:
                logger.error(f"ResumeParserAgent: Failed to parse file {resume_name}: {e}")
        
        # Fallback to existing text or default
        if not resume_text:
            resume_text = "John Doe. Software Engineer with skills in Python, FastAPI, PostgreSQL, and AWS. 5 years of experience. Bachelor of Science."
            logger.info("ResumeParserAgent: Using fallback resume text.")
            
        return {"resume_text": resume_text}
