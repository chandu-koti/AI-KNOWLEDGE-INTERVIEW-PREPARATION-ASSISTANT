from typing import TypedDict, List, Dict, Any, Optional

class InterviewState(TypedDict):
    # Documents and Metadata
    resume_name: str
    resume_bytes: Optional[bytes]
    resume_text: str
    job_description: str
    
    # Heuristics - Resume side
    skills: List[str]
    categorized_skills: Dict[str, List[str]]
    candidate_experience: int
    candidate_education: str
    
    # Heuristics - JD side
    jd_title: str
    required_skills: List[str]
    jd_categorized_skills: Dict[str, List[str]]
    jd_preferred_skills: List[str]
    required_experience: int
    required_education: str

    # Scoring & Gap analysis
    match_score: float
    match_score_breakdown: Dict[str, float]
    strengths: List[str]
    missing_skills: List[str]
    recommended_learning: List[str]
    feedback: str
    
    # Analytics Metrics
    resume_strength_score: float
    skill_coverage: float
    gap_percentage: float
    interview_readiness: float

    # Question generation (list of question dicts containing difficulty/category)
    questions: List[Dict[str, str]]

    # Interview session state (Extended)
    current_question: str
    current_question_index: int
    interview_status: str             # e.g., "started", "active", "completed"
    answer_history: List[Dict[str, Any]]
    followup_questions: List[str]
    session_scores: Dict[str, float]
    interview_summary: str

    # Legacy variables
    interview_history: List[Dict[str, Any]]
    candidate_answers: Dict[str, str]
    evaluation_scores: Dict[str, float]
    overall_score: float
