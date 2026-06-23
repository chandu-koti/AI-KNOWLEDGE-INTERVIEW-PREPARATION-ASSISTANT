from langgraph.graph import StateGraph, START, END
from src.graph.state import InterviewState
from src.agents.resume_parser import ResumeParserAgent
from src.agents.skill_extractor import SkillExtractorAgent
from src.agents.jd_analyzer import JDAnalyzerAgent
from src.agents.gap_analyzer import GapAnalyzerAgent
from src.agents.question_generator import QuestionGeneratorAgent

# Instantiate agents
resume_parser_agent = ResumeParserAgent()
skill_extractor_agent = SkillExtractorAgent()
jd_analyzer_agent = JDAnalyzerAgent()
gap_analyzer_agent = GapAnalyzerAgent()
question_generator_agent = QuestionGeneratorAgent()

# Define the StateGraph with the typed schema
workflow = StateGraph(InterviewState)

# Add nodes to graph
workflow.add_node("resume_parser", resume_parser_agent)
workflow.add_node("skill_extractor", skill_extractor_agent)
workflow.add_node("jd_analyzer", jd_analyzer_agent)
workflow.add_node("gap_analyzer", gap_analyzer_agent)
workflow.add_node("question_generator", question_generator_agent)

# Set up simple linear path
workflow.add_edge(START, "resume_parser")
workflow.add_edge("resume_parser", "skill_extractor")
workflow.add_edge("skill_extractor", "jd_analyzer")
workflow.add_edge("jd_analyzer", "gap_analyzer")
workflow.add_edge("gap_analyzer", "question_generator")
workflow.add_edge("question_generator", END)

# Compile the workflow
compiled_workflow = workflow.compile()

def run_interview_analysis(resume_text: str, job_description: str, resume_name: str = "", resume_bytes: bytes = None) -> dict:
    """Convenience function to run the full workflow for a candidate/job description pair."""
    initial_state = {
        "resume_name": resume_name,
        "resume_bytes": resume_bytes,
        "resume_text": resume_text,
        "job_description": job_description,
        
        "skills": [],
        "categorized_skills": {},
        "candidate_experience": 0,
        "candidate_education": "None",
        
        "jd_title": "",
        "required_skills": [],
        "jd_categorized_skills": {},
        "jd_preferred_skills": [],
        "required_experience": 0,
        "required_education": "None",
        
        "match_score": 0.0,
        "match_score_breakdown": {},
        "strengths": [],
        "missing_skills": [],
        "recommended_learning": [],
        "feedback": "",
        
        "resume_strength_score": 0.0,
        "skill_coverage": 0.0,
        "gap_percentage": 0.0,
        "interview_readiness": 0.0,
        
        "questions": [],
        
        "interview_history": [],
        "candidate_answers": {},
        "evaluation_scores": {},
        "overall_score": 0.0
    }
    
    # Run graph synchronously
    result = compiled_workflow.invoke(initial_state)
    return result
