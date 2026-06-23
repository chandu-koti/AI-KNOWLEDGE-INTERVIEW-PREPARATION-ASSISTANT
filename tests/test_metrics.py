import pytest
from src.analytics.metrics import (
    calculate_skill_coverage, calculate_gap_percentage,
    calculate_interview_readiness, calculate_resume_strength_score
)

def test_calculate_skill_coverage():
    # 3 out of 5 possessed
    cov = calculate_skill_coverage(
        candidate_skills=["Python", "FastAPI", "AWS"],
        required_skills=["Python", "FastAPI", "AWS", "PostgreSQL", "Docker"]
    )
    assert cov == 60.0

def test_calculate_gap_percentage():
    # 2 out of 5 missing
    gap = calculate_gap_percentage(
        candidate_skills=["Python", "FastAPI", "AWS"],
        required_skills=["Python", "FastAPI", "AWS", "PostgreSQL", "Docker"]
    )
    assert gap == 40.0

def test_calculate_interview_readiness():
    # overall_match_score = 75, gap_pct = 30
    # Formula: (75 * 0.8) + ((100 - 30) * 0.2) = 60 + 14 = 74
    readiness = calculate_interview_readiness(75.0, 30.0)
    assert readiness == 74.0

def test_calculate_resume_strength_score():
    # 5 skills * 5 = 25
    # 6 years exp * 3.5 = 21
    # Masters degree rank 2 * 5 = 10
    # Total = 56
    strength = calculate_resume_strength_score(
        candidate_skills=["A", "B", "C", "D", "E"],
        candidate_exp=6,
        candidate_edu="Masters"
    )
    assert strength == 56.0
