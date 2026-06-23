DEGREE_RANKS = {
    "None": 0,
    "Bachelors": 1,
    "Masters": 2,
    "PhD": 3
}

def calculate_skill_coverage(candidate_skills: list, required_skills: list) -> float:
    """Calculates percentage of required skills possessed by the candidate (0.0 to 100.0)."""
    if not required_skills:
        return 100.0
    matching = set(candidate_skills).intersection(set(required_skills))
    return round((len(matching) / len(required_skills)) * 100.0, 1)

def calculate_gap_percentage(candidate_skills: list, required_skills: list) -> float:
    """Calculates percentage of required skills missing from the candidate (0.0 to 100.0)."""
    if not required_skills:
        return 0.0
    missing = set(required_skills) - set(candidate_skills)
    return round((len(missing) / len(required_skills)) * 100.0, 1)

def calculate_interview_readiness(overall_match_score: float, gap_pct: float) -> float:
    """Computes a readiness score based on match score and gap size (0.0 to 100.0)."""
    readiness = (overall_match_score * 0.8) + ((100.0 - gap_pct) * 0.2)
    return round(max(0.0, min(100.0, readiness)), 1)

def calculate_resume_strength_score(candidate_skills: list, candidate_exp: int, candidate_edu: str) -> float:
    """Computes absolute candidate resume strength from skills diversity, years of experience, and degrees."""
    skills_points = min(10, len(candidate_skills)) * 5.0
    exp_points = min(10, candidate_exp) * 3.5
    edu_rank = DEGREE_RANKS.get(candidate_edu, 0)
    edu_points = edu_rank * 5.0
    
    strength = skills_points + exp_points + edu_points
    return round(max(0.0, min(100.0, strength)), 1)

# Extended analytics for Adaptive Interview Sessions

def calculate_interview_performance(answers: list) -> float:
    """Calculates average candidate performance across all interview responses."""
    if not answers:
        return 0.0
    scores = [a.get("score", 0.0) for a in answers]
    return round(sum(scores) / len(scores), 1)

def calculate_confidence_score(answers: list) -> float:
    """Heuristically estimates candidate confidence from response length and speech pattern matches."""
    if not answers:
        return 0.0
    scores = []
    for a in answers:
        ans_text = a.get("answer", "")
        length = len(ans_text.strip())
        base = 70.0
        
        # Length check
        if length > 150:
            base += 15.0
        elif length < 40:
            base -= 20.0
            
        # Check hesitation patterns
        hesitations = ["um", "uh", "maybe", "probably", "i think", "sort of"]
        h_count = sum(1 for h in hesitations if h in ans_text.lower())
        base -= h_count * 5.0
        
        scores.append(max(0.0, min(100.0, base)))
    return round(sum(scores) / len(scores), 1)

def calculate_problem_solving_score(answers: list) -> float:
    """Estimates analytical problem-solving skills based on structural and logical keywords."""
    if not answers:
        return 0.0
    scores = []
    for a in answers:
        ans_text = a.get("answer", "").lower()
        base = 65.0
        
        # Logical reasoning indicators
        markers = ["first", "then", "solve", "approach", "bottleneck", "optimize", "structure", "design", "result", "impact", "because"]
        matched = sum(2.5 for m in markers if m in ans_text)
        base += matched
        
        if len(ans_text) > 100:
            base += 10.0
            
        scores.append(max(0.0, min(100.0, base)))
    return round(sum(scores) / len(scores), 1)
