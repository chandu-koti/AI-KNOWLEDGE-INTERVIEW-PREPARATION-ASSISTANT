import json
import logging
from datetime import datetime
from typing import List, Dict, Optional, Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from src.db.database import get_db
from src.db.models import Resume, JobDescription, AnalysisResult, InterviewSession
from src.models.schemas import (
    ResumeUploadResponse, JobDescriptionCreate, JobDescriptionResponse,
    AnalysisRequest, AnalysisResponse, HealthResponse,
    InterviewStartRequest, InterviewStartResponse,
    InterviewAnswerRequest, InterviewAnswerResponse,
    InterviewResultsResponse, EvaluationScoresSchema,
    QuestionSchema, MatchScoreBreakdownSchema,
    AnalysisReportResponse, ResumeReportSummary, JDReportSummary, ReportAnalyticsMetrics
)
from src.services.resume_service import ResumeService
from src.interview.session_manager import SessionManager
from src.core.audit import log_audit
from src.resume.parser import parse_resume

logger = logging.getLogger("ai_interview_assistant.api.routes")
router = APIRouter()

@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)):
    db_status = "healthy"
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"

    return HealthResponse(
        status="healthy",
        database=db_status,
        timestamp=datetime.utcnow()
    )

@router.post("/resume/upload", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    user_id: str = Form("default_user"),
    db: Session = Depends(get_db)
):
    try:
        content_bytes = await file.read()
        text_content = parse_resume(file.filename, content_bytes)
    except Exception as e:
        logger.error(f"Resume parsing failed: {e}")
        raise HTTPException(status_code=400, detail=f"Failed to parse resume: {e}")

    resume = ResumeService.create_resume(db, filename=file.filename, content=text_content, user_id=user_id)
    
    # Audit log
    log_audit(db, "resume_upload", f"Uploaded resume '{resume.filename}' (v{resume.version_number}) for user '{user_id}' (ID: {resume.id})")
    
    return ResumeUploadResponse(
        resume_id=resume.id,
        filename=resume.filename,
        version_number=resume.version_number,
        status="uploaded",
        user_id=resume.user_id,
        created_at=resume.created_at
    )

@router.post("/job-description/upload", response_model=JobDescriptionResponse)
def upload_job_description(
    jd: JobDescriptionCreate,
    db: Session = Depends(get_db)
):
    job_desc = ResumeService.create_job_description(db, title=jd.title, content=jd.content)
    
    # Audit log
    log_audit(db, "jd_upload", f"Uploaded JD '{job_desc.title}' (ID: {job_desc.id})")
    
    return JobDescriptionResponse(
        jd_id=job_desc.id,
        title=job_desc.title,
        status="uploaded",
        created_at=job_desc.created_at
    )

@router.post("/analysis/run", response_model=AnalysisResponse)
def run_analysis(
    req: AnalysisRequest,
    db: Session = Depends(get_db)
):
    try:
        analysis = ResumeService.run_analysis(db, resume_id=req.resume_id, jd_id=req.jd_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis pipeline error: {e}")

    # Audit log
    log_audit(db, "analysis_run", f"Executed analysis for resume ID {req.resume_id} and JD ID {req.jd_id} (Analysis ID: {analysis.id})")

    # Safe deserialization
    try:
        skills = json.loads(analysis.skills) if analysis.skills else {}
        req_skills = json.loads(analysis.required_skills) if analysis.required_skills else {}
        missing_skills = json.loads(analysis.missing_skills) if analysis.missing_skills else []
        strengths = json.loads(analysis.strengths) if analysis.strengths else []
        recs = json.loads(analysis.recommended_learning) if analysis.recommended_learning else []
        questions_raw = json.loads(analysis.questions) if analysis.questions else []
    except Exception as e:
        logger.error(f"Error parsing analysis JSON columns: {e}")
        skills, req_skills, missing_skills, strengths, recs, questions_raw = {}, {}, [], [], [], []

    questions = [QuestionSchema(**q) for q in questions_raw]
    
    breakdown = MatchScoreBreakdownSchema(
        overall_match_score=analysis.match_score,
        skills_score=analysis.skills_score or 0.0,
        experience_score=analysis.experience_score or 0.0,
        education_score=analysis.education_score or 0.0
    )

    return AnalysisResponse(
        analysis_id=analysis.id,
        resume_id=analysis.resume_id,
        jd_id=analysis.jd_id,
        match_score=analysis.match_score,
        match_score_breakdown=breakdown,
        skills=skills,
        required_skills=req_skills,
        missing_skills=missing_skills,
        strengths=strengths,
        recommended_learning=recs,
        questions=questions,
        resume_strength_score=analysis.resume_strength_score or 0.0,
        skill_coverage=analysis.skill_coverage or 0.0,
        gap_percentage=analysis.gap_percentage or 0.0,
        interview_readiness=analysis.interview_readiness or 0.0,
        feedback=analysis.feedback or "",
        created_at=analysis.created_at
    )

@router.get("/analysis/history", response_model=List[AnalysisResponse])
def get_analysis_history(
    resume_id: int,
    db: Session = Depends(get_db)
):
    analyses = db.query(AnalysisResult).filter(AnalysisResult.resume_id == resume_id).all()
    
    results = []
    for a in analyses:
        try:
            skills = json.loads(a.skills) if a.skills else {}
            req_skills = json.loads(a.required_skills) if a.required_skills else {}
            missing_skills = json.loads(a.missing_skills) if a.missing_skills else []
            strengths = json.loads(a.strengths) if a.strengths else []
            recs = json.loads(a.recommended_learning) if a.recommended_learning else []
            q_raw = json.loads(a.questions) if a.questions else []
        except Exception:
            skills, req_skills, missing_skills, strengths, recs, q_raw = {}, {}, [], [], [], []
            
        questions = [QuestionSchema(**q) for q in q_raw]
        breakdown = MatchScoreBreakdownSchema(
            overall_match_score=a.match_score,
            skills_score=a.skills_score or 0.0,
            experience_score=a.experience_score or 0.0,
            education_score=a.education_score or 0.0
        )
        
        results.append(AnalysisResponse(
            analysis_id=a.id,
            resume_id=a.resume_id,
            jd_id=a.jd_id,
            match_score=a.match_score,
            match_score_breakdown=breakdown,
            skills=skills,
            required_skills=req_skills,
            missing_skills=missing_skills,
            strengths=strengths,
            recommended_learning=recs,
            questions=questions,
            resume_strength_score=a.resume_strength_score or 0.0,
            skill_coverage=a.skill_coverage or 0.0,
            gap_percentage=a.gap_percentage or 0.0,
            interview_readiness=a.interview_readiness or 0.0,
            feedback=a.feedback or "",
            created_at=a.created_at
        ))
        
    return results

@router.get("/analysis/report/{analysis_id}", response_model=AnalysisReportResponse)
def get_analysis_report(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis report not found.")

    resume = db.query(Resume).filter(Resume.id == analysis.resume_id).first()
    jd = db.query(JobDescription).filter(JobDescription.id == analysis.jd_id).first()

    if not resume or not jd:
        raise HTTPException(status_code=404, detail="Associated resume or job description missing.")

    try:
        flat_skills = []
        if analysis.skills:
            skills_dict = json.loads(analysis.skills)
            for items in skills_dict.values():
                flat_skills.extend(items)
        
        flat_jd_skills = []
        if analysis.required_skills:
            jd_skills_dict = json.loads(analysis.required_skills)
            for items in jd_skills_dict.values():
                flat_jd_skills.extend(items)
                
        strengths = json.loads(analysis.strengths) if analysis.strengths else []
        missing_skills = json.loads(analysis.missing_skills) if analysis.missing_skills else []
        recs = json.loads(analysis.recommended_learning) if analysis.recommended_learning else []
        q_raw = json.loads(analysis.questions) if analysis.questions else []
    except Exception as e:
        logger.error(f"Error parsing report data: {e}")
        flat_skills, flat_jd_skills, strengths, missing_skills, recs, q_raw = [], [], [], [], [], []

    questions = [QuestionSchema(**q) for q in q_raw]

    resume_summary = ResumeReportSummary(
        filename=resume.filename,
        version=resume.version_number or 1,
        experience=analysis.candidate_experience or 0,
        education=analysis.candidate_education or "None",
        skills=flat_skills
    )

    jd_summary = JDReportSummary(
        title=jd.title,
        experience=analysis.required_experience or 0,
        education=analysis.required_education or "None",
        skills=flat_jd_skills
    )

    breakdown = MatchScoreBreakdownSchema(
        overall_match_score=analysis.match_score,
        skills_score=analysis.skills_score or 0.0,
        experience_score=analysis.experience_score or 0.0,
        education_score=analysis.education_score or 0.0
    )

    metrics = ReportAnalyticsMetrics(
        resume_strength_score=analysis.resume_strength_score or 0.0,
        skill_coverage=analysis.skill_coverage or 0.0,
        gap_percentage=analysis.gap_percentage or 0.0,
        interview_readiness=analysis.interview_readiness or 0.0
    )

    return AnalysisReportResponse(
        analysis_id=analysis.id,
        resume_summary=resume_summary,
        jd_summary=jd_summary,
        match_score=analysis.match_score,
        match_score_breakdown=breakdown,
        strengths=strengths,
        missing_skills=missing_skills,
        recommendations=recs,
        interview_questions=questions,
        analytics_metrics=metrics,
        timestamp=analysis.analysis_timestamp or datetime.utcnow()
    )

# --- Interview Session Endpoints ---

from src.interview.interview_engine import InterviewEngine
from src.models.schemas import FinalAssessmentReportSchema, InterviewQuestionResponse

@router.post("/interview/start", response_model=InterviewStartResponse)
def start_interview(
    req: InterviewStartRequest,
    db: Session = Depends(get_db)
):
    try:
        session = InterviewEngine.start_interview(
            db=db,
            resume_id=req.resume_id,
            jd_id=req.jd_id,
            total_questions=req.total_questions or 5
        )
    except Exception as e:
        logger.error(f"Failed to start session: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start interview: {e}")

    return InterviewStartResponse(
        session_id=session.id,
        first_question=session.current_question,
        difficulty=session.current_difficulty,
        total_questions=session.total_questions,
        status="started"
    )

@router.post("/interview/answer", response_model=InterviewAnswerResponse)
def submit_answer(
    req: InterviewAnswerRequest,
    db: Session = Depends(get_db)
):
    try:
        res = InterviewEngine.process_candidate_answer(
            db=db,
            session_id=req.session_id,
            answer_text=req.answer
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to submit answer: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    # Check if complete to populate report schema
    report = None
    if res.get("is_completed"):
        rep_data = res.get("report", {})
        eval_scores = None
        if "evaluation_scores" in rep_data:
            eval_scores = EvaluationScoresSchema(**rep_data["evaluation_scores"])
        report = FinalAssessmentReportSchema(
            overall_score=rep_data.get("overall_score", 0.0),
            interview_level=rep_data.get("interview_level", "Junior/Entry"),
            hiring_recommendation=rep_data.get("hiring_recommendation", "Do Not Hire"),
            strong_topics=rep_data.get("strong_topics", []),
            weak_topics=rep_data.get("weak_topics", []),
            recommended_topics=rep_data.get("recommended_topics", []),
            evaluation_scores=eval_scores
        )

    return InterviewAnswerResponse(
        session_id=req.session_id,
        score=res.get("score", 0.0),
        feedback=res.get("feedback", ""),
        next_question=res.get("next_question"),
        current_difficulty=res.get("current_difficulty", "easy"),
        is_completed=res.get("is_completed", False),
        status="completed" if res.get("is_completed") else "active",
        report=report
    )

@router.get("/interview/question/{session_id}", response_model=InterviewQuestionResponse)
def get_interview_question(
    session_id: str,
    db: Session = Depends(get_db)
):
    session = db.query(InterviewSession).filter(InterviewSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found.")
        
    return InterviewQuestionResponse(
        session_id=session.id,
        question=session.current_question,
        difficulty=session.current_difficulty,
        completed_questions=session.completed_questions,
        total_questions=session.total_questions
    )

@router.get("/interview/results/{session_id}", response_model=InterviewResultsResponse)
def get_interview_results(
    session_id: str,
    db: Session = Depends(get_db)
):
    session = db.query(InterviewSession).filter(InterviewSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found.")

    try:
        history = json.loads(session.interview_history) if session.interview_history else []
    except Exception:
        history = []

    evaluation_scores = None
    if session.evaluation_scores:
        try:
            scores_dict = json.loads(session.evaluation_scores)
            evaluation_scores = EvaluationScoresSchema(**scores_dict)
        except Exception:
            pass

    try:
        strong_topics = json.loads(session.strong_topics) if session.strong_topics else []
        weak_topics = json.loads(session.weak_topics) if session.weak_topics else []
    except Exception:
        strong_topics = []
        weak_topics = []

    # Map weak topics to recommendations
    from src.analysis.recommendations import RECOMMENDATION_DATABASE
    recommended_topics = []
    for t in weak_topics:
        rec = RECOMMENDATION_DATABASE.get(t)
        if rec:
            recommended_topics.append(f"{t}: {rec}")

    # Deduce level & recommendation from db score if session complete
    hiring_rec = None
    interview_level = None
    if session.is_completed:
        score = session.overall_score or 0.0
        if score >= 80.0:
            hiring_rec = "Strong Hire"
        elif score >= 65.0:
            hiring_rec = "Hire"
        elif score >= 50.0:
            hiring_rec = "Potential Hire"
        else:
            hiring_rec = "Do Not Hire"
            
        # level heuristic
        from src.db.models import InterviewAnswer
        answers = db.query(InterviewAnswer).filter(InterviewAnswer.session_id == session_id).all()
        diffs = [a.difficulty for a in answers]
        if diffs.count("hard") >= 2:
            interview_level = "Senior/Lead"
        elif diffs.count("medium") >= 2:
            interview_level = "Mid-Level"
        else:
            interview_level = "Junior/Entry"

    return InterviewResultsResponse(
        session_id=session.id,
        is_completed=session.is_completed,
        overall_score=session.overall_score,
        interview_level=interview_level,
        hiring_recommendation=hiring_rec,
        strong_topics=strong_topics,
        weak_topics=weak_topics,
        recommended_topics=recommended_topics,
        evaluation_scores=evaluation_scores,
        interview_history=history
    )
