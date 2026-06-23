from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime

# Resume Upload Response
class ResumeUploadResponse(BaseModel):
    resume_id: int
    filename: str
    version_number: int
    status: str
    user_id: str
    created_at: datetime

# Job Description Schemas
class JobDescriptionCreate(BaseModel):
    title: str
    content: str

class JobDescriptionResponse(BaseModel):
    jd_id: int
    title: str
    status: str
    created_at: datetime

# Question Structure Schema
class QuestionSchema(BaseModel):
    question: str
    category: str
    difficulty: str

# Match Score Breakdown Schema
class MatchScoreBreakdownSchema(BaseModel):
    overall_match_score: float
    skills_score: float
    experience_score: float
    education_score: float

# Run Analysis Schemas
class AnalysisRequest(BaseModel):
    resume_id: int
    jd_id: int

class AnalysisResponse(BaseModel):
    analysis_id: int
    resume_id: int
    jd_id: int
    match_score: float
    match_score_breakdown: MatchScoreBreakdownSchema
    skills: Dict[str, List[str]]
    required_skills: Dict[str, List[str]]
    missing_skills: List[str]
    strengths: List[str]
    recommended_learning: List[str]
    questions: List[QuestionSchema]
    resume_strength_score: float
    skill_coverage: float
    gap_percentage: float
    interview_readiness: float
    feedback: str
    created_at: datetime

# Health Check Response
class HealthResponse(BaseModel):
    status: str
    database: str
    timestamp: datetime

# Future Analytics Scores Schema
class EvaluationScoresSchema(BaseModel):
    communication_score: float = Field(..., description="Communication score from 0.0 to 100.0")
    technical_score: float = Field(..., description="Technical depth/accuracy score from 0.0 to 100.0")
    confidence_score: float = Field(..., description="Confidence/delivery score from 0.0 to 100.0")
    problem_solving_score: float = Field(..., description="Problem solving/reasoning score from 0.0 to 100.0")

# Interview Session Schemas
class InterviewStartRequest(BaseModel):
    resume_id: int
    jd_id: int
    total_questions: Optional[int] = 5

class InterviewStartResponse(BaseModel):
    session_id: str
    first_question: Optional[str]
    difficulty: str
    total_questions: int
    status: str

class InterviewAnswerRequest(BaseModel):
    session_id: str
    answer: str

# Structured final report assessment
class FinalAssessmentReportSchema(BaseModel):
    overall_score: float
    interview_level: str
    hiring_recommendation: str
    strong_topics: List[str] = []
    weak_topics: List[str] = []
    recommended_topics: List[str] = []
    evaluation_scores: EvaluationScoresSchema

class InterviewAnswerResponse(BaseModel):
    session_id: str
    score: float
    feedback: str
    next_question: Optional[str] = None
    current_difficulty: str
    is_completed: bool
    status: str
    report: Optional[FinalAssessmentReportSchema] = None

class InterviewQuestionResponse(BaseModel):
    session_id: str
    question: Optional[str]
    difficulty: str
    completed_questions: int
    total_questions: int

class InterviewResultsResponse(BaseModel):
    session_id: str
    is_completed: bool
    overall_score: Optional[float] = None
    interview_level: Optional[str] = None
    hiring_recommendation: Optional[str] = None
    strong_topics: List[str] = []
    weak_topics: List[str] = []
    recommended_topics: List[str] = []
    evaluation_scores: Optional[EvaluationScoresSchema] = None
    interview_history: List[Dict[str, Any]] = []

# Structured Report Export Schema
class ReportSummaryItem(BaseModel):
    experience: int
    education: str
    skills: List[str]

class ResumeReportSummary(ReportSummaryItem):
    filename: str
    version: int

class JDReportSummary(ReportSummaryItem):
    title: str

class ReportAnalyticsMetrics(BaseModel):
    resume_strength_score: float
    skill_coverage: float
    gap_percentage: float
    interview_readiness: float

class AnalysisReportResponse(BaseModel):
    analysis_id: int
    resume_summary: ResumeReportSummary
    jd_summary: JDReportSummary
    match_score: float
    match_score_breakdown: MatchScoreBreakdownSchema
    strengths: List[str]
    missing_skills: List[str]
    recommendations: List[str]
    interview_questions: List[QuestionSchema]
    analytics_metrics: ReportAnalyticsMetrics
    timestamp: datetime
