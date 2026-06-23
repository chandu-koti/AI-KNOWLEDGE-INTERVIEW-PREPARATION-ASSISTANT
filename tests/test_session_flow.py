import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.db.database import Base
from src.db.models import Resume, JobDescription, AuditLog
from src.interview.interview_engine import InterviewEngine

def test_adaptive_difficulty_progression_flow():
    # 1. Setup in-memory db
    engine = create_engine("sqlite:///:memory:")
    Session = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = Session()
    
    try:
        # 2. Add mock objects
        resume = Resume(filename="res.txt", parsed_text="Python development.")
        jd = JobDescription(title="Python Dev", content="We need a Python developer who uses decorators.")
        db.add(resume)
        db.add(jd)
        db.commit()
        
        # 3. Start session (total questions = 3)
        session = InterviewEngine.start_interview(db, resume_id=resume.id, jd_id=jd.id, total_questions=3)
        session_id = session.id
        assert session.current_difficulty == "easy"
        
        # 4. Answer poorly (score < 50) -> should stay easy (cannot go lower than easy)
        poor_ans = "nothing"
        res1 = InterviewEngine.process_candidate_answer(db, session_id, poor_ans)
        assert res1["score"] < 50.0
        assert res1["current_difficulty"] == "easy"
        
        # 5. Answer strongly (score >= 75) -> should escalate to medium
        strong_ans = "In my past system design experience, I implemented this code pattern inside a production database optimization process."
        res2 = InterviewEngine.process_candidate_answer(db, session_id, strong_ans)
        assert res2["score"] >= 75.0
        assert res2["current_difficulty"] == "medium"
        
        # 6. Answer strongly again -> should complete (since 3 questions total, 3rd answer ends it)
        strong_ans2 = "A decorator wraps function calls. We write nested functions inside it and use closure properties."
        res3 = InterviewEngine.process_candidate_answer(db, session_id, strong_ans2)
        assert res3["is_completed"] is True
        
        # 7. Check audit logs were written
        audits = db.query(AuditLog).all()
        actions = [a.action for a in audits]
        assert "interview_start" in actions
        assert "interview_complete" in actions
    finally:
        db.close()
