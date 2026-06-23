import pytest
from src.interview.question_bank import get_questions_by_criteria

def test_question_bank_all():
    res = get_questions_by_criteria()
    assert len(res) > 0
    for q in res:
        assert "question" in q
        assert "topic" in q
        assert "category" in q
        assert "difficulty" in q

def test_question_bank_filters():
    # Filter by topic
    python_qs = get_questions_by_criteria(topic="Python")
    assert len(python_qs) > 0
    for q in python_qs:
        assert q["topic"] == "Python"

    # Filter by difficulty
    hard_qs = get_questions_by_criteria(difficulty="hard")
    assert len(hard_qs) > 0
    for q in hard_qs:
        assert q["difficulty"] == "hard"
        
    # Filter by topic and difficulty
    hard_python = get_questions_by_criteria(topic="Python", difficulty="hard")
    assert len(hard_python) > 0
    assert hard_python[0]["topic"] == "Python"
    assert hard_python[0]["difficulty"] == "hard"
