from typing import Dict, Any

def evaluate_candidate_answer(question: str, answer: str) -> Dict[str, float]:
    """
    Computes mock scoring metrics for a single answer.
    Includes:
      - communication_score
      - technical_score
      - confidence_score
      - problem_solving_score
    """
    # Create simple mock scores based on answer characteristics
    length = len(answer.strip())
    
    # Base scores, adjusted dynamically
    base = 7.0
    if length > 100:
        base += 1.5
    elif length < 20:
        base -= 2.0

    # Ensure scores remain within [0.0, 10.0]
    comm = min(max(base + 0.5, 0.0), 10.0)
    tech = min(max(base - 0.2, 0.0), 10.0)
    conf = min(max(base + 0.3, 0.0), 10.0)
    prob = min(max(base, 0.0), 10.0)

    return {
        "communication_score": round(comm, 2),
        "technical_score": round(tech, 2),
        "confidence_score": round(conf, 2),
        "problem_solving_score": round(prob, 2),
    }

def calculate_overall_score(scores: Dict[str, float]) -> float:
    """Calculates average overall score from the constituent metrics."""
    if not scores:
        return 0.0
    total = sum(scores.values())
    return round(total / len(scores), 2)
