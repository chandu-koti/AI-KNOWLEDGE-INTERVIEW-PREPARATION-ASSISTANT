import pytest
from src.analysis.question_generator import generate_questions

def test_generate_questions():
    candidate_skills = ["Python", "FastAPI"]
    missing_skills = ["LangGraph"]
    
    questions = generate_questions(candidate_skills, missing_skills)
    
    assert len(questions) > 0
    
    # Assert question schema structure
    for q in questions:
        assert "question" in q
        assert "category" in q
        assert "difficulty" in q
        assert q["category"] in ["technical", "project", "behavioral", "gap_based"]
        assert q["difficulty"] in ["easy", "medium", "hard"]

    # Verify gap-based questions are generated for LangGraph
    gap_questions = [q for q in questions if q["category"] == "gap_based"]
    assert len(gap_questions) > 0
    assert any("LangGraph" in q["question"] for q in gap_questions)
