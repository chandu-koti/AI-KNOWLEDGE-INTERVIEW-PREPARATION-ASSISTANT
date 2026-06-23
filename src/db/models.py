from sqlalchemy import Column, Integer, String, Text, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from src.db.database import Base

class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=True)
    content = Column(Text, nullable=True)
    parsed_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Versioning & user correlation
    version_number = Column(Integer, default=1)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    user_id = Column(String(100), default="default_user")

    # Analytics Prep Fields
    total_interviews = Column(Integer, default=0)
    average_score = Column(Float, default=0.0)
    best_score = Column(Float, default=0.0)
    latest_score = Column(Float, default=0.0)

    # Relationships
    analyses = relationship("AnalysisResult", back_populates="resume", cascade="all, delete-orphan")
    sessions = relationship("InterviewSession", back_populates="resume", cascade="all, delete-orphan")

class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    parsed_skills = Column(Text, nullable=True)  # JSON-serialized list of skills
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    analyses = relationship("AnalysisResult", back_populates="job_description", cascade="all, delete-orphan")
    sessions = relationship("InterviewSession", back_populates="job_description", cascade="all, delete-orphan")

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    jd_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False)
    skills = Column(Text, nullable=True)             # JSON-serialized categorized skills
    required_skills = Column(Text, nullable=True)    # JSON-serialized required skills
    missing_skills = Column(Text, nullable=True)     # JSON-serialized missing skills list
    match_score = Column(Float, default=0.0)         # Overall match score (0-100)
    questions = Column(Text, nullable=True)          # JSON-serialized list of question dicts
    feedback = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Enhancements for Resume Intelligence
    strengths = Column(Text, nullable=True)                  # JSON-serialized strengths list
    recommended_learning = Column(Text, nullable=True)       # JSON-serialized recommendations list
    candidate_experience = Column(Integer, default=0)
    required_experience = Column(Integer, default=0)
    candidate_education = Column(String(100), nullable=True)
    required_education = Column(String(100), nullable=True)
    analysis_timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Score Breakdown
    skills_score = Column(Float, default=0.0)
    experience_score = Column(Float, default=0.0)
    education_score = Column(Float, default=0.0)

    # Analytics Metrics
    resume_strength_score = Column(Float, default=0.0)
    skill_coverage = Column(Float, default=0.0)
    gap_percentage = Column(Float, default=0.0)
    interview_readiness = Column(Float, default=0.0)

    # Relationships
    resume = relationship("Resume", back_populates="analyses")
    job_description = relationship("JobDescription", back_populates="analyses")

class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(String(100), primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    jd_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False)
    current_question_index = Column(Integer, default=0)
    is_completed = Column(Boolean, default=False)
    interview_history = Column(Text, nullable=True)  # JSON-serialized list of dict
    candidate_answers = Column(Text, nullable=True)  # JSON-serialized dict (question -> answer)
    evaluation_scores = Column(Text, nullable=True)  # JSON-serialized dict
    overall_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Extensions for Adaptive Mock Interview Engine
    current_question = Column(Text, nullable=True)
    current_difficulty = Column(String(50), default="easy")
    total_questions = Column(Integer, default=5)
    completed_questions = Column(Integer, default=0)
    final_score = Column(Float, default=0.0)
    strong_topics = Column(Text, nullable=True)      # JSON-serialized list of strings
    weak_topics = Column(Text, nullable=True)        # JSON-serialized list of strings

    # Relationships
    resume = relationship("Resume", back_populates="sessions")
    job_description = relationship("JobDescription", back_populates="sessions")
    answers = relationship("InterviewAnswer", back_populates="session", cascade="all, delete-orphan")

class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), ForeignKey("interview_sessions.id", ondelete="CASCADE"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    score = Column(Float, default=0.0)
    feedback = Column(Text, nullable=True)
    difficulty = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    session = relationship("InterviewSession", back_populates="answers")

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(100), nullable=False)
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
