import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.db.database import Base, get_db
from src.main import app

# Setup in-memory SQLite database for test isolation
from sqlalchemy.pool import StaticPool
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Recreate tables in-memory
Base.metadata.create_all(bind=engine)

# Override get_db dependency
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    # Make sure tables are fresh for each test
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["database"] == "healthy"

def test_resume_upload():
    resume_content = "John Doe\nExperienced Python backend developer."
    files = {"file": ("resume.txt", resume_content, "text/plain")}
    
    response = client.post("/resume/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["resume_id"] == 1
    assert data["filename"] == "resume.txt"
    assert data["status"] == "uploaded"

def test_job_description_upload():
    payload = {
        "title": "Python Developer",
        "content": "Looking for Python, FastAPI, and PostgreSQL developer."
    }
    
    response = client.post("/job-description/upload", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["jd_id"] == 1
    assert data["title"] == "Python Developer"
    assert data["status"] == "uploaded"

def test_run_analysis():
    # 1. Upload resume
    res = client.post("/resume/upload", files={"file": ("r.txt", "Developer with Python and FastAPI skills.", "text/plain")})
    resume_id = res.json()["resume_id"]
    
    # 2. Upload JD
    res = client.post("/job-description/upload", json={"title": "Python Dev", "content": "FastAPI developer required."})
    jd_id = res.json()["jd_id"]
    
    # 3. Run Analysis
    payload = {"resume_id": resume_id, "jd_id": jd_id}
    response = client.post("/analysis/run", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["resume_id"] == resume_id
    assert data["jd_id"] == jd_id
    assert "match_score" in data
    assert isinstance(data["skills"], dict)
    assert isinstance(data["required_skills"], dict)
    assert len(data["questions"]) > 0

def test_analysis_history_and_report():
    # Upload resume
    res = client.post("/resume/upload", files={"file": ("resume_v1.txt", "skills: Python, Java", "text/plain")})
    resume_id = res.json()["resume_id"]
    
    # Upload JD
    res = client.post("/job-description/upload", json={"title": "Dev", "content": "needs Python, Java"})
    jd_id = res.json()["jd_id"]
    
    # Run analysis
    res_run = client.post("/analysis/run", json={"resume_id": resume_id, "jd_id": jd_id})
    analysis_id = res_run.json()["analysis_id"]
    
    # Fetch history
    res_history = client.get(f"/analysis/history?resume_id={resume_id}")
    assert res_history.status_code == 200
    history_data = res_history.json()
    assert len(history_data) >= 1
    assert history_data[0]["analysis_id"] == analysis_id
    
    # Fetch report
    res_report = client.get(f"/analysis/report/{analysis_id}")
    assert res_report.status_code == 200
    report_data = res_report.json()
    assert report_data["analysis_id"] == analysis_id
    assert report_data["resume_summary"]["version"] == 1
    assert "skills_score" in report_data["match_score_breakdown"]
    assert "resume_strength_score" in report_data["analytics_metrics"]

def test_interview_session_flow():
    # 1. Upload resume and JD
    res_upload = client.post("/resume/upload", files={"file": ("r.txt", "skills: python", "text/plain")})
    resume_id = res_upload.json()["resume_id"]
    jd_upload = client.post("/job-description/upload", json={"title": "Job", "content": "reqs: postgres, fastapi"})
    jd_id = jd_upload.json()["jd_id"]

    # 2. Start session
    start_payload = {"resume_id": resume_id, "jd_id": jd_id}
    res_start = client.post("/interview/start", json=start_payload)
    assert res_start.status_code == 200
    start_data = res_start.json()
    session_id = start_data["session_id"]
    assert session_id is not None
    assert start_data["status"] == "started"
    assert "first_question" in start_data

    # 3. Submit answer to first question
    answer_payload = {"session_id": session_id, "answer": "I have used Python extensively for backend development."}
    res_answer = client.post("/interview/answer", json=answer_payload)
    assert res_answer.status_code == 200
    answer_data = res_answer.json()
    assert answer_data["session_id"] == session_id
    
    # Submit additional answers to complete the session
    # Loop until is_completed is True
    attempts = 0
    while not answer_data["is_completed"] and attempts < 25:
        answer_payload = {"session_id": session_id, "answer": "This is a detailed placeholder answer to complete the process."}
        res_answer = client.post("/interview/answer", json=answer_payload)
        answer_data = res_answer.json()
        attempts += 1
        
    assert answer_data["is_completed"] is True

    # 4. Fetch results
    res_results = client.get(f"/interview/results/{session_id}")
    assert res_results.status_code == 200
    results_data = res_results.json()
    assert results_data["session_id"] == session_id
    assert results_data["is_completed"] is True
    assert results_data["overall_score"] is not None
    assert "communication_score" in results_data["evaluation_scores"]
    assert len(results_data["interview_history"]) > 0
