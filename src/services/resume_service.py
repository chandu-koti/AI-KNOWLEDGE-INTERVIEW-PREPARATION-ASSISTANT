import json
import logging
from typing import Optional, List
from sqlalchemy.orm import Session
from src.db.models import Resume, JobDescription, AnalysisResult
from src.graph.workflow import run_interview_analysis

logger = logging.getLogger("ai_interview_assistant.services.resume_service")

class ResumeService:
    @staticmethod
    def create_resume(
        db: Session,
        filename: str,
        content: str,
        file_path: Optional[str] = None,
        user_id: str = "default_user"
    ) -> Resume:
        logger.info(f"Creating resume entry: {filename} for user {user_id}")
        
        # Calculate version number
        latest = db.query(Resume).filter(
            Resume.filename == filename,
            Resume.user_id == user_id
        ).order_by(Resume.version_number.desc()).first()
        
        version_number = 1
        if latest:
            version_number = latest.version_number + 1
            
        resume = Resume(
            filename=filename,
            file_path=file_path,
            content=content,
            parsed_text=content,
            version_number=version_number,
            user_id=user_id
        )
        db.add(resume)
        db.commit()
        db.refresh(resume)
        return resume

    @staticmethod
    def create_job_description(db: Session, title: str, content: str) -> JobDescription:
        logger.info(f"Creating job description entry: {title}")
        jd = JobDescription(
            title=title,
            content=content,
            parsed_skills=json.dumps([])
        )
        db.add(jd)
        db.commit()
        db.refresh(jd)
        return jd

    @staticmethod
    def run_analysis(db: Session, resume_id: int, jd_id: int) -> AnalysisResult:
        logger.info(f"Running analysis pipeline for resume {resume_id} and JD {jd_id}.")
        
        # Check existing analysis
        existing = db.query(AnalysisResult).filter(
            AnalysisResult.resume_id == resume_id,
            AnalysisResult.jd_id == jd_id
        ).first()
        if existing:
            logger.info("Found existing analysis. Returning cached copy.")
            return existing

        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise ValueError(f"Resume with ID {resume_id} not found.")

        jd = db.query(JobDescription).filter(JobDescription.id == jd_id).first()
        if not jd:
            raise ValueError(f"Job Description with ID {jd_id} not found.")

        # Trigger compiled LangGraph workflow
        wf_result = run_interview_analysis(
            resume_text=resume.parsed_text or resume.content or "",
            job_description=jd.content or "",
            resume_name=resume.filename
        )

        # Build analysis record
        analysis = AnalysisResult(
            resume_id=resume_id,
            jd_id=jd_id,
            
            # Categorizations & matching
            skills=json.dumps(wf_result.get("categorized_skills", {})),
            required_skills=json.dumps(wf_result.get("jd_categorized_skills", {})),
            missing_skills=json.dumps(wf_result.get("missing_skills", [])),
            strengths=json.dumps(wf_result.get("strengths", [])),
            recommended_learning=json.dumps(wf_result.get("recommended_learning", [])),
            
            # Scores & breakdown
            match_score=wf_result.get("match_score", 0.0),
            skills_score=wf_result.get("match_score_breakdown", {}).get("skills_score", 0.0),
            experience_score=wf_result.get("match_score_breakdown", {}).get("experience_score", 0.0),
            education_score=wf_result.get("match_score_breakdown", {}).get("education_score", 0.0),
            
            # Experiences & degrees
            candidate_experience=wf_result.get("candidate_experience", 0),
            required_experience=wf_result.get("required_experience", 0),
            candidate_education=wf_result.get("candidate_education", "None"),
            required_education=wf_result.get("required_education", "None"),
            
            # Analytics metrics
            resume_strength_score=wf_result.get("resume_strength_score", 0.0),
            skill_coverage=wf_result.get("skill_coverage", 0.0),
            gap_percentage=wf_result.get("gap_percentage", 0.0),
            interview_readiness=wf_result.get("interview_readiness", 0.0),
            
            # Questions & feedback
            questions=json.dumps(wf_result.get("questions", [])),
            feedback=wf_result.get("feedback", "")
        )
        
        # Update job description skills cache
        jd.parsed_skills = json.dumps(wf_result.get("required_skills", []))
        
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        return analysis
