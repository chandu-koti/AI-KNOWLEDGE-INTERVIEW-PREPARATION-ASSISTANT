import uuid
import json
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from src.db.models import InterviewSession, InterviewAnswer
from src.interview.evaluator import evaluate_candidate_answer
from src.interview.followup import generate_followup_question as make_followup
from src.interview.question_selector import adjust_difficulty, select_next_question
from src.core.audit import log_audit
from src.analytics.metrics import (
    calculate_interview_performance, calculate_confidence_score,
    calculate_problem_solving_score
)

logger = logging.getLogger("ai_interview_assistant.interview.interview_engine")

class InterviewEngine:
    @staticmethod
    def start_interview(db: Session, resume_id: int, jd_id: int, total_questions: int = 5) -> InterviewSession:
        logger.info(f"Starting adaptive interview for resume {resume_id} and JD {jd_id}.")
        session_id = str(uuid.uuid4())

        # Select first question
        first_q_data = select_next_question(
            db=db,
            resume_id=resume_id,
            jd_id=jd_id,
            current_difficulty="easy",
            answered_questions=[]
        )
        first_question = first_q_data["question"]

        session = InterviewSession(
            id=session_id,
            resume_id=resume_id,
            jd_id=jd_id,
            current_question_index=0,
            is_completed=False,
            current_question=first_question,
            current_difficulty="easy",
            total_questions=total_questions,
            completed_questions=0,
            interview_history=json.dumps([]),
            candidate_answers=json.dumps({}),
            evaluation_scores=json.dumps({}),
            overall_score=0.0
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        
        log_audit(db, "interview_start", f"Started adaptive interview session (ID: {session_id})")
        return session

    @staticmethod
    def process_candidate_answer(db: Session, session_id: str, answer_text: str) -> Dict[str, Any]:
        logger.info(f"Processing answer for session {session_id}.")
        session = db.query(InterviewSession).filter(InterviewSession.id == session_id).first()
        if not session:
            raise ValueError(f"Session with ID {session_id} not found.")

        if session.is_completed:
            return {"is_completed": True, "message": "Interview session already completed."}

        current_question = session.current_question
        current_difficulty = session.current_difficulty

        # 1. Evaluate answer deterministically
        eval_result = evaluate_candidate_answer(current_question, answer_text)
        score = eval_result["score"]
        feedback = eval_result["feedback"]

        # 2. Persist individual answer record
        answer_record = InterviewAnswer(
            session_id=session_id,
            question=current_question,
            answer=answer_text,
            score=score,
            feedback=feedback,
            difficulty=current_difficulty
        )
        db.add(answer_record)

        # 3. Update history list
        try:
            history = json.loads(session.interview_history) if session.interview_history else []
        except Exception:
            history = []
        history.append({
            "question": current_question,
            "answer": answer_text,
            "score": score,
            "feedback": feedback,
            "difficulty": current_difficulty,
            "timestamp": datetime.utcnow().isoformat()
        })
        session.interview_history = json.dumps(history)

        # Update candidate answers dictionary (legacy support)
        try:
            candidate_answers = json.loads(session.candidate_answers) if session.candidate_answers else {}
        except Exception:
            candidate_answers = {}
        candidate_answers[current_question] = answer_text
        session.candidate_answers = json.dumps(candidate_answers)

        # 4. Increment completed questions count
        session.completed_questions += 1

        # 5. Check if total questions target met
        if session.completed_questions >= session.total_questions:
            session.is_completed = True
            db.commit()
            # Run ending assessments
            report = InterviewEngine.end_interview(db, session_id)
            return {
                "is_completed": True,
                "score": score,
                "feedback": feedback,
                "next_question": None,
                "report": report
            }

        # 6. Check for follow-up question (score < 60%)
        followup_q = make_followup(current_question, answer_text, score)
        
        # Determine next question and difficulty adjustments
        next_question = None
        
        if followup_q:
            # Inject follow-up question; difficulty remains unchanged
            next_question = followup_q
            session.current_question = followup_q
            logger.info(f"Follow-up question generated: '{followup_q}'")
        else:
            # Compute new difficulty based on threshold
            next_difficulty = adjust_difficulty(current_difficulty, score)
            session.current_difficulty = next_difficulty
            
            # Find all previously asked questions to avoid duplication
            asked_questions = [item["question"] for item in history]
            next_q_data = select_next_question(
                db=db,
                resume_id=session.resume_id,
                jd_id=session.jd_id,
                current_difficulty=next_difficulty,
                answered_questions=asked_questions
            )
            next_question = next_q_data["question"]
            session.current_question = next_question

        db.commit()
        db.refresh(session)
        
        return {
            "is_completed": False,
            "score": score,
            "feedback": feedback,
            "next_question": next_question,
            "current_difficulty": session.current_difficulty
        }

    @staticmethod
    def end_interview(db: Session, session_id: str) -> Dict[str, Any]:
        logger.info(f"Ending interview and compiling report for session {session_id}.")
        session = db.query(InterviewSession).filter(InterviewSession.id == session_id).first()
        if not session:
            raise ValueError(f"Session with ID {session_id} not found.")

        session.is_completed = True
        
        # Load answers list
        answers = db.query(InterviewAnswer).filter(InterviewAnswer.session_id == session_id).all()
        answers_list = [
            {"score": a.score, "question": a.question, "difficulty": a.difficulty, "answer": a.answer}
            for a in answers
        ]

        # Calculate final analytics metrics
        overall_score = calculate_interview_performance(answers_list)
        communication_score = sum(evaluate_candidate_answer(a.question, a.answer)["score"] for a in answers) / max(1, len(answers))
        
        # Adjust scores specifically to mimic metrics
        technical_score = sum(a.score for a in answers) / max(1, len(answers))
        confidence_score = calculate_confidence_score(answers_list)
        problem_solving_score = calculate_problem_solving_score(answers_list)

        # Topic evaluations (strengths & weaknesses based on difficulty level / score thresholds)
        # Scan questions keywords to deduce topics
        strong_topics = set()
        weak_topics = set()
        
        for ans in answers:
            # Heuristic to deduce topic
            topic = "General"
            for kw in ["decorator", "thread", "concurrency", "depends", "async", "index", "transaction", "graph", "learn", "lambda"]:
                if kw in ans.question.lower():
                    topic = kw.capitalize()
                    break
            
            if ans.score >= 75.0:
                strong_topics.add(topic)
            elif ans.score < 50.0:
                weak_topics.add(topic)

        strong_topics_list = list(strong_topics)
        weak_topics_list = list(weak_topics)

        # Recommended topics based on weak topics
        from src.analysis.recommendations import RECOMMENDATION_DATABASE
        recommended_topics = []
        for t in weak_topics_list:
            rec = RECOMMENDATION_DATABASE.get(t)
            if rec:
                recommended_topics.append(f"{t}: {rec}")

        # Hiring recommendation logic
        if overall_score >= 80.0:
            hiring_rec = "Strong Hire"
        elif overall_score >= 65.0:
            hiring_rec = "Hire"
        elif overall_score >= 50.0:
            hiring_rec = "Potential Hire"
        else:
            hiring_rec = "Do Not Hire"

        # Interview Level
        # Heuristics: if mostly hard questions -> Senior, if medium -> Mid-Level, else Junior
        diffs = [a.difficulty for a in answers]
        if diffs.count("hard") >= 2:
            interview_level = "Senior/Lead"
        elif diffs.count("medium") >= 2:
            interview_level = "Mid-Level"
        else:
            interview_level = "Junior/Entry"

        # Update Session model fields
        session.final_score = overall_score
        session.overall_score = overall_score
        session.strong_topics = json.dumps(strong_topics_list)
        session.weak_topics = json.dumps(weak_topics_list)

        # Structure final evaluation scores dictionary
        eval_scores = {
            "communication_score": round(communication_score, 1),
            "technical_score": round(technical_score, 1),
            "confidence_score": round(confidence_score, 1),
            "problem_solving_score": round(problem_solving_score, 1)
        }
        session.evaluation_scores = json.dumps(eval_scores)
        
        db.commit()
        log_audit(db, "interview_complete", f"Completed interview session (ID: {session_id}) with final score {overall_score}")

        return {
            "overall_score": round(overall_score, 1),
            "interview_level": interview_level,
            "hiring_recommendation": hiring_rec,
            "strong_topics": strong_topics_list,
            "weak_topics": weak_topics_list,
            "recommended_topics": recommended_topics,
            "evaluation_scores": eval_scores
        }
