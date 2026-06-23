from typing import List, Dict

def generate_questions(candidate_skills: List[str], missing_skills: List[str]) -> List[Dict[str, str]]:
    """
    Generates structured interview questions categorized by difficulty and type:
    - Categories: technical, project, behavioral, gap_based
    - Difficulty levels: easy, medium, hard
    Returns a list of dictionaries with structure:
      {"question": str, "category": str, "difficulty": str}
    """
    questions = []

    # 1. Technical Questions (from candidate's matching skills)
    tech_skills = candidate_skills[:2] if candidate_skills else ["Python"]
    for skill in tech_skills:
        questions.append({
            "question": f"What are the core features and design patterns associated with {skill}?",
            "category": "technical",
            "difficulty": "easy"
        })
        questions.append({
            "question": f"How do you handle error handling, testing, and performance optimization in {skill} applications?",
            "category": "technical",
            "difficulty": "medium"
        })
        questions.append({
            "question": f"Describe a complex, high-throughput systems design challenge you solved using {skill} in production.",
            "category": "technical",
            "difficulty": "hard"
        })

    # 2. Project Questions (generic but structural)
    questions.append({
        "question": "Can you describe the overall architecture and data flow of a recent project you worked on?",
        "category": "project",
        "difficulty": "easy"
    })
    questions.append({
        "question": "What design trade-offs did you make in your last project between write speed and read performance?",
        "category": "project",
        "difficulty": "medium"
    })
    questions.append({
        "question": "If you had to redesign your recent project to support 100x the load, where are the bottlenecks and how would you resolve them?",
        "category": "project",
        "difficulty": "hard"
    })

    # 3. Behavioral Questions
    questions.append({
        "question": "Describe a time you collaborated with cross-functional teams to deliver a feature under a tight deadline.",
        "category": "behavioral",
        "difficulty": "easy"
    })
    questions.append({
        "question": "How do you handle technical disagreements or pushback on your implementation choices from your team lead?",
        "category": "behavioral",
        "difficulty": "medium"
    })
    questions.append({
        "question": "Tell me about a time a project phase failed or got delayed. What did you learn and how did you manage stakeholder expectations?",
        "category": "behavioral",
        "difficulty": "hard"
    })

    # 4. Gap-Based Questions (from missing skills)
    gaps = missing_skills[:2] if missing_skills else ["LangGraph"]
    for skill in gaps:
        questions.append({
            "question": f"Explain the basic architecture and purpose of {skill}.",
            "category": "gap_based",
            "difficulty": "easy"
        })
        questions.append({
            "question": f"Explain {skill} state management, nodes, edges, or structural options compared to alternatives you have used.",
            "category": "gap_based",
            "difficulty": "medium"
        })
        questions.append({
            "question": f"How would you integrate {skill} into a distributed microservices pipeline to ensure reliability and scalability?",
            "category": "gap_based",
            "difficulty": "hard"
        })

    return questions
