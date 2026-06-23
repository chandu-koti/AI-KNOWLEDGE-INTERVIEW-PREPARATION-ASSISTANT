import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.db.database import Base
from src.db.models import Resume, JobDescription
from src.interview.interview_engine import InterviewEngine

@pytest.fixture
def db_session():
    # Setup test isolated database
    engine = create_engine("sqlite:///:memory:")
    Session = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = Session()
    
    # Insert mock resume & JD
    resume = Resume(filename="r.txt", parsed_text="Python developer.")
    jd = JobDescription(title="Dev", content="Needs Python developer.")
    db.add(resume)
    db.add(jd)
    db.commit()
    
    yield db
    db.close()

def test_start_interview(db_session):
    session = InterviewEngine.start_interview(db_session, resume_id=1, jd_id=1, total_questions=3)
    
    assert session.id is not None
    assert session.total_questions == 3
    assert session.completed_questions == 0
    assert session.current_difficulty == "easy"
    assert session.current_question is not None

def test_interview_progression_and_end(db_session):
    session = InterviewEngine.start_interview(db_session, resume_id=1, jd_id=1, total_questions=2)
    session_id = session.id
    
    # 1. Answer first question strongly (escalate difficulty to medium)
    ans1 = "A list is an ordered mutable sequence in Python. A dictionary is a hash map with key value lookups. It provides fast O(1) average lookup complexity which differs from list O(n) search time."
    res1 = InterviewEngine.process_candidate_answer(db_session, session_id, ans1)
    
    assert res1["is_completed"] is False
    assert res1["score"] >= 70.0
    assert res1["current_difficulty"] == "medium"
    assert res1["next_question"] is not None
    
    # 2. Answer second question to complete session
    ans2 = "This is a standard technical explanation containing the key design patterns."
    res2 = InterviewEngine.process_candidate_answer(db_session, session_id, ans2)
    
    assert res2["is_completed"] is True
    assert "report" in res2
    assert res2["report"]["overall_score"] > 0.0
    assert "hiring_recommendation" in res2["report"]
