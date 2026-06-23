import pytest
from src.analysis.scoring import calculate_match_score, run_gap_analysis

def test_calculate_match_score_perfect():
    # Identical skills, experience, and education matches
    scores = calculate_match_score(
        candidate_skills=["Python", "FastAPI", "AWS"],
        candidate_exp=5,
        candidate_edu="Masters",
        jd_skills=["Python", "FastAPI", "AWS"],
        jd_exp=5,
        jd_edu="Masters"
    )
    assert scores["skills_score"] == 100.0
    assert scores["experience_score"] == 100.0
    assert scores["education_score"] == 100.0
    assert scores["overall_match_score"] == 100.0

def test_calculate_match_score_partial():
    # 2 out of 4 skills matched = 50% skills score
    # Candidate experience 3, required 6 = 50% experience score
    # Candidate education Bachelors, required Masters = 50% education score (rank 1 vs 2)
    scores = calculate_match_score(
        candidate_skills=["Python", "FastAPI"],
        candidate_exp=3,
        candidate_edu="Bachelors",
        jd_skills=["Python", "FastAPI", "PostgreSQL", "AWS"],
        jd_exp=6,
        jd_edu="Masters"
    )
    assert scores["skills_score"] == 50.0
    assert scores["experience_score"] == 50.0
    assert scores["education_score"] == 50.0
    # Weighted: (50 * 0.70) + (50 * 0.20) + (50 * 0.10) = 35 + 10 + 5 = 50.0
    assert scores["overall_match_score"] == 50.0

def test_run_gap_analysis():
    res = run_gap_analysis(
        candidate_skills=["Python", "FastAPI"],
        jd_skills=["Python", "FastAPI", "LangGraph", "PostgreSQL"]
    )
    assert set(res["strengths"]) == {"Python", "FastAPI"}
    assert set(res["missing_skills"]) == {"LangGraph", "PostgreSQL"}
    assert len(res["recommended_learning"]) == 2
