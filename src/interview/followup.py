import re
from typing import Optional

# Follow-up templates based on keywords in the original question
FOLLOWUP_TEMPLATES = [
    (r"\blanggraph\b", "Explain the role of state management and reducer functions in LangGraph."),
    (r"\bdecorator\b", "How does Python manage function closures and variables inside nested scopes when using decorators?"),
    (r"\b(?:threading|concurrency|gil)\b", "Describe how the GIL affects thread contention in Python when executing multi-threaded CPU-heavy workloads."),
    (r"\bfastapi\b", "What are the performance differences between using 'async def' and standard 'def' path handlers in FastAPI?"),
    (r"\b(?:index|postgresql|sql)\b", "Explain why the PostgreSQL query planner might perform a sequential scan instead of using an index on a queried column."),
    (r"\b(?:transaction|isolation)\b", "How does PostgreSQL implement Multiversion Concurrency Control (MVCC) to support concurrent transactions without blocking?"),
    (r"\b(?:machine learning|overfitting|model)\b", "What regularization techniques (e.g. L1/L2, dropout) would you implement to mitigate model overfitting?"),
    (r"\b(?:lambda|serverless)\b", "How do you handle cold starts, scaling limits, and state persistence in serverless functions like AWS Lambda?"),
    (r"\b(?:deadline|conflict|collaborate)\b", "Can you explain the concrete communication plan or tools you utilized to keep stakeholders aligned during this time?")
]

def generate_followup_question(question: str, answer: str, score: float) -> Optional[str]:
    """
    Generates a contextual follow-up question if the answer is weak (score < 60).
    Returns None if the answer is strong enough or no matching template is found.
    """
    # Trigger follow-up only for weak answers
    if score >= 60.0:
        return None

    q_lower = question.lower()
    
    # Check matching keyword patterns in the original question to map templates
    for pattern, followup_q in FOLLOWUP_TEMPLATES:
        if re.search(pattern, q_lower):
            return followup_q

    # Fallback contextual follow-up if no keyword matched
    return "Can you elaborate on a concrete, real-world example where you implemented this pattern in a past project?"
