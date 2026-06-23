import pytest
from src.interview.followup import generate_followup_question

def test_no_followup_for_strong_score():
    q = "Explain lists and dictionaries in Python."
    ans = "Lists are ordered sequences while dictionaries are key-value pairs."
    res = generate_followup_question(q, ans, 80.0)
    assert res is None

def test_followup_for_weak_score_matched():
    q = "What is a decorator in Python?"
    ans = "It helps change functions."
    res = generate_followup_question(q, ans, 40.0)
    # Check that nested closure follow-up is mapped
    assert "closure" in res.lower()

def test_followup_for_weak_score_fallback():
    q = "Explain this custom code pattern."
    ans = "I do not know."
    res = generate_followup_question(q, ans, 20.0)
    # Check fallback message is returned
    assert "concrete, real-world example" in res.lower()
