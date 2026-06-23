import pytest
from src.resume.skills import extract_categorized_skills, flatten_skills

def test_skills_extraction_empty():
    res = extract_categorized_skills("")
    for cat, items in res.items():
        assert len(items) == 0

def test_skills_extraction_exact_and_case():
    text = "We write code in PYTHON and use postgresql with django. Our systems run on GCP and azure."
    res = extract_categorized_skills(text)
    
    assert "Python" in res["programming"]
    assert "PostgreSQL" in res["database"]
    assert "GCP" in res["cloud"]
    assert "Azure" in res["cloud"]
    
    # Assert missing are not present
    assert "Java" not in res["programming"]

def test_flatten_skills():
    categorized = {
        "programming": ["Python", "JavaScript"],
        "database": ["PostgreSQL"],
        "cloud": ["AWS"],
        "aiml": [],
        "genai": []
    }
    flat = flatten_skills(categorized)
    assert set(flat) == {"Python", "JavaScript", "PostgreSQL", "AWS"}
