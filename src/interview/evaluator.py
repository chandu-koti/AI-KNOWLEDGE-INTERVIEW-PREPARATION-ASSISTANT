import re
from typing import Dict, List, Any

# Map topic keywords to scan for during evaluations
KEYWORD_MAPPINGS = {
    "list": ["list", "dict", "map", "sequence", "hash", "complexity", "lookup"],
    "decorator": ["decorator", "wrap", "function", "inner", "nested", "call", "parameter", "@"],
    "thread": ["thread", "concurrency", "gil", "multiprocessing", "lock", "process", "cpu", "parallel"],
    "depends": ["depends", "dependency", "injection", "parameter", "fixture", "inject", "reuse"],
    "async": ["async", "await", "coroutine", "event", "loop", "concurrency", "non-blocking"],
    "index": ["index", "scan", "btree", "gin", "query", "optim", "speed", "search", "table"],
    "transaction": ["transaction", "isolation", "serializable", "committed", "lock", "acid", "conflict"],
    "graph": ["state", "node", "edge", "graph", "compile", "cycle", "loop", "reducer"],
    "learn": ["supervised", "unsupervised", "regression", "classif", "training", "feature", "data"],
    "lambda": ["lambda", "serverless", "ec2", "s3", "compute", "scale", "event"],
    "deadline": ["deadline", "collaborate", "team", "task", "priority", "timeline", "manage"],
    "conflict": ["conflict", "disagree", "resolve", "listen", "communication", "compromise"]
}

def evaluate_candidate_answer(question: str, answer: str) -> Dict[str, Any]:
    """
    Evaluates a candidate's answer string deterministically.
    Metrics calculated:
      - keyword_score (40%)
      - relevance_score (30%)
      - completeness_score (20%)
      - communication_score (10%)
    Returns:
      {"score": float, "feedback": str, "strengths": list, "improvements": list}
    """
    if not answer or len(answer.strip()) < 5:
        return {
            "score": 0.0,
            "feedback": "No substantial answer was provided. Please attempt the question with more detail.",
            "strengths": [],
            "improvements": ["Provide a detailed, technical response to the question."]
        }

    q_lower = question.lower()
    a_lower = answer.lower()

    # 1. Keyword Score
    # Find matching keywords list based on question contents
    target_keywords = []
    for key, kw_list in KEYWORD_MAPPINGS.items():
        if key in q_lower:
            target_keywords.extend(kw_list)
            
    # Fallback to general programming/technical terms if no specific match
    if not target_keywords:
        target_keywords = ["experience", "design", "system", "code", "implement", "process", "practice"]

    matched_keywords = [kw for kw in target_keywords if re.search(r"\b" + re.escape(kw), a_lower)]
    keyword_score = min(100.0, (len(matched_keywords) / max(1, min(len(target_keywords), 3))) * 100.0)

    # 2. Relevance Score
    # Overlap of words (excluding tiny stopwords) from the question present in the answer
    q_words = set(re.findall(r"\b[a-z]{4,}\b", q_lower)) - {"what", "how", "why", "explain", "describe", "difference", "differ"}
    matched_q_words = q_words.intersection(set(re.findall(r"\b[a-z]{4,}\b", a_lower)))
    
    if q_words:
        relevance_score = (len(matched_q_words) / len(q_words)) * 100.0
        # Add buffer for answering the topic generally
        relevance_score = min(100.0, relevance_score + 30.0)
    else:
        relevance_score = 100.0

    # 3. Completeness Score (Length based)
    length = len(answer.strip())
    if length >= 200:
        completeness_score = 100.0
    elif length >= 120:
        completeness_score = 85.0
    elif length >= 60:
        completeness_score = 60.0
    elif length >= 20:
        completeness_score = 30.0
    else:
        completeness_score = 10.0

    # 4. Communication Score (Grammar & Structure heuristics)
    communication_score = 50.0
    # Sentence capitalization check
    if answer[0].isupper():
        communication_score += 20.0
    # Sentence ending punctuation check
    if answer.rstrip()[-1] in [".", "!", "?"]:
        communication_score += 15.0
    # Vocabulary structure check
    words_count = len(answer.split())
    if words_count > 10:
        communication_score += 15.0
        
    # Cap communication score
    communication_score = min(100.0, communication_score)

    # Calculate overall weighted score
    overall_score = (keyword_score * 0.4) + (relevance_score * 0.3) + (completeness_score * 0.2) + (communication_score * 0.1)
    overall_score = round(overall_score, 1)

    # Strengths and improvements selection
    strengths = []
    improvements = []

    if keyword_score >= 70:
        strengths.append("Demonstrated solid domain terminology and technical keyword density.")
    else:
        improvements.append("Incorporate more technical keywords and framework-specific terms in your response.")

    if completeness_score >= 80:
        strengths.append("Answer was detailed and structurally complete.")
    else:
        improvements.append("Elaborate further by providing code examples, architecture contexts, or project details.")

    if relevance_score >= 75:
        strengths.append("Maintained strict alignment with the question criteria.")
    else:
        improvements.append("Ensure your response directly addresses all components of the prompt.")

    if communication_score >= 85:
        strengths.append("Clear grammar and sentence formatting.")

    # Feedback message compilation
    feedback = f"Your answer received a score of {overall_score}%. "
    if overall_score >= 75:
        feedback += "Great explanation with good technical depth."
    elif overall_score >= 50:
        feedback += "A solid start, but could benefit from deeper examples and technical context."
    else:
        feedback += "The response is too brief or lacks the necessary technical keywords to fully address the question."

    return {
        "score": overall_score,
        "feedback": feedback,
        "strengths": strengths,
        "improvements": improvements
    }
