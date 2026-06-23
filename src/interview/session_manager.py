import uuid
import json
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from src.db.models import InterviewSession, AnalysisResult
from src.interview.scoring import evaluate_candidate_answer, calculate_overall_score
from src.graph.workflow import run_interview_analysis

logger = logging.getLogger("ai_interview_assistant.interview.session_manager")

DEFAULT_QUESTIONS = [
    "Tell me about your experience building web applications with Python.",
    "How do you design database models for performance and scalability?",
    "Explain how you identify and fix performance bottlenecks in your code."
]

def get_questions_for_session(db: Session, resume_id: int, jd_id: int) -> List[str]:
    """Helper to get questions from analysis result, running analysis if not present."""
    analysis = db.query(AnalysisResult).filter(
        AnalysisResult.resume_id == resume_id,
        AnalysisResult.jd_id == jd_id
    ).first()
    
    if analysis and analysis.questions:
        try:
            return json.loads(analysis.questions)
        except Exception:
            pass

    # If no questions found, attempt a workflow analysis run using database text
    from src.db.models import Resume, JobDescription
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    jd = db.query(JobDescription).filter(JobDescription.id == jd_id).first()
    
    if resume and jd:
        try:
            logger.info("No questions in DB. Triggering workflow run to populate questions.")
            wf_result = run_interview_analysis(resume.parsed_text or resume.content, jd.content)
            
            # Save the analysis result in DB
            new_analysis = AnalysisResult(
                resume_id=resume_id,
                jd_id=jd_id,
                skills=json.dumps(wf_result.get("skills", [])),
                required_skills=json.dumps(wf_result.get("required_skills", [])),
                missing_skills=json.dumps(wf_result.get("missing_skills", [])),
                match_score=wf_result.get("match_score", 0.0),
                questions=json.dumps(wf_result.get("questions", [])),
                feedback=wf_result.get("feedback", "")
            )
            db.add(new_analysis)
            db.commit()
            return wf_result.get("questions", DEFAULT_QUESTIONS)
        except Exception as e:
            logger.error(f"Error executing fallback analysis run: {e}")
            
    return DEFAULT_QUESTIONS

class SessionManager:
    @staticmethod
    def start_session(db: Session, resume_id: int, jd_id: int) -> InterviewSession:
        logger.info(f"Starting interview session for resume {resume_id} and JD {jd_id}.")
        session_id = str(uuid.uuid4())
        
        # Make sure questions exist
        questions = get_questions_for_session(db, resume_id, jd_id)
        
        session = InterviewSession(
            id=session_id,
            resume_id=resume_id,
            jd_id=jd_id,
            current_question_index=0,
            is_completed=False,
            interview_history=json.dumps([]),
            candidate_answers=json.dumps({}),
            evaluation_scores=json.dumps({}),
            overall_score=0.0
        )
        
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def submit_answer(db: Session, session_id: str, answer: str) -> InterviewSession:
        logger.info(f"Submitting answer for session {session_id}.")
        session = db.query(InterviewSession).filter(InterviewSession.id == session_id).first()
        if not session:
            raise ValueError(f"Session with ID {session_id} not found.")
            
        if session.is_completed:
            logger.warning(f"Session {session_id} is already completed.")
            return session

        questions = get_questions_for_session(db, session.resume_id, session.jd_id)
        current_idx = session.current_question_index
        
        if current_idx >= len(questions):
            session.is_completed = True
            db.commit()
            return session

        question_item = questions[current_idx]
        current_question = question_item["question"] if isinstance(question_item, dict) else question_item
        
        # Load answers and history
        try:
            candidate_answers = json.loads(session.candidate_answers) if session.candidate_answers else {}
        except Exception:
            candidate_answers = {}
            
        try:
            interview_history = json.loads(session.interview_history) if session.interview_history else []
        except Exception:
            interview_history = []

        # Record answer
        candidate_answers[current_question] = answer
        interview_history.append({
            "question": current_question,
            "answer": answer,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Advance index
        next_idx = current_idx + 1
        session.current_question_index = next_idx
        session.candidate_answers = json.dumps(candidate_answers)
        session.interview_history = json.dumps(interview_history)

        # Check if complete
        if next_idx >= len(questions):
            session.is_completed = True
            
            # Evaluate all answers
            accumulated_scores = {
                "communication_score": 0.0,
                "technical_score": 0.0,
                "confidence_score": 0.0,
                "problem_solving_score": 0.0
            }
            
            for q, ans in candidate_answers.items():
                ans_scores = evaluate_candidate_answer(q, ans)
                for score_key in accumulated_scores:
                    accumulated_scores[score_key] += ans_scores[score_key]
            
            # Take average of individual question scores
            count = len(candidate_answers) or 1
            final_scores = {
                k: round(v / count, 2) for k, v in accumulated_scores.items()
            }
            overall = calculate_overall_score(final_scores)
            
            session.evaluation_scores = json.dumps(final_scores)
            session.overall_score = overall
            logger.info(f"Session {session_id} completed. Overall Score: {overall}.")

        db.commit()
        db.refresh(session)
        return session
