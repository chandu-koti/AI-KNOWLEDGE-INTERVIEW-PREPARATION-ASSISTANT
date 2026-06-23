import pytest
from src.graph.workflow import run_interview_analysis

def test_langgraph_workflow_success():
    """Verify that the LangGraph analysis pipeline runs successfully and updates state."""
    resume_text = "John Doe, Software Engineer with skills in Python, FastAPI, and Git."
    job_description = "We are seeking a FastAPI backend developer experienced in Python, PostgreSQL, and Kubernetes."
    
    # Run the compiled workflow
    result = run_interview_analysis(resume_text, job_description)
    
    # Assert state updates propagate correctly through agents
    assert "resume_text" in result
    assert "job_description" in result
    assert "skills" in result
    assert "required_skills" in result
    assert "missing_skills" in result
    assert "match_score" in result
    assert "questions" in result
    assert "feedback" in result
    
    # Check that skills list contains items extracted by MockLLM
    assert isinstance(result["skills"], list)
    assert len(result["skills"]) > 0
    
    # Check required skills are identified
    assert isinstance(result["required_skills"], list)
    assert len(result["required_skills"]) > 0
    
    # Check gap analysis
    assert isinstance(result["missing_skills"], list)
    assert isinstance(result["match_score"], float)
    
    # Check questions list
    assert isinstance(result["questions"], list)
    assert len(result["questions"]) > 0
