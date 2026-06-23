from typing import List, Dict, Optional

QUESTION_BANK: List[Dict[str, str]] = [
    # PYTHON
    {
        "question": "What are lists and dictionaries in Python, and how do they differ in terms of lookup complexity?",
        "topic": "Python",
        "category": "technical",
        "difficulty": "easy"
    },
    {
        "question": "What is a decorator in Python, and how do you implement a custom one with parameters?",
        "topic": "Python",
        "category": "technical",
        "difficulty": "medium"
    },
    {
        "question": "Explain the Python Global Interpreter Lock (GIL) and how it impacts CPU-bound vs I/O-bound concurrency.",
        "topic": "Python",
        "category": "technical",
        "difficulty": "hard"
    },
    
    # FASTAPI
    {
        "question": "What is FastAPI, and how does Dependency Injection work using its Depends system?",
        "topic": "FastAPI",
        "category": "technical",
        "difficulty": "easy"
    },
    {
        "question": "How do you handle background tasks and asynchronous request handling in FastAPI?",
        "topic": "FastAPI",
        "category": "technical",
        "difficulty": "medium"
    },
    {
        "question": "Explain how you would optimize database session pooling and concurrency bottlenecks in a FastAPI server under high load.",
        "topic": "FastAPI",
        "category": "technical",
        "difficulty": "hard"
    },

    # POSTGRESQL
    {
        "question": "What is a primary key, and how does it differ from a foreign key in PostgreSQL?",
        "topic": "PostgreSQL",
        "category": "technical",
        "difficulty": "easy"
    },
    {
        "question": "Explain indexes in PostgreSQL and how B-Tree indexes differ from GIN indexes for query optimization.",
        "topic": "PostgreSQL",
        "category": "technical",
        "difficulty": "medium"
    },
    {
        "question": "Explain database transaction isolation levels (e.g., Read Committed vs Serializable) and how PostgreSQL resolves write conflicts.",
        "topic": "PostgreSQL",
        "category": "technical",
        "difficulty": "hard"
    },

    # LANGGRAPH
    {
        "question": "What is LangGraph and what is it used for in LLM pipelines?",
        "topic": "LangGraph",
        "category": "technical",
        "difficulty": "easy"
    },
    {
        "question": "Explain the role of state management, nodes, and edges in a LangGraph workflow.",
        "topic": "LangGraph",
        "category": "technical",
        "difficulty": "medium"
    },
    {
        "question": "How do you build a multi-agent cyclical workflow in LangGraph that supports human-in-the-loop validation and checkpointers?",
        "topic": "LangGraph",
        "category": "technical",
        "difficulty": "hard"
    },

    # AI / MACHINE LEARNING
    {
        "question": "What is supervised learning and how does it differ from unsupervised learning?",
        "topic": "Machine Learning",
        "category": "technical",
        "difficulty": "easy"
    },
    {
        "question": "Explain overfitting in machine learning and three strategies to prevent it.",
        "topic": "Machine Learning",
        "category": "technical",
        "difficulty": "medium"
    },
    {
        "question": "How do backpropagation and gradient descent work in deep neural networks? Explain vanishing gradient issues.",
        "topic": "Deep Learning",
        "category": "technical",
        "difficulty": "hard"
    },

    # CLOUD
    {
        "question": "What is AWS S3 and how is it used to store static files?",
        "topic": "AWS",
        "category": "technical",
        "difficulty": "easy"
    },
    {
        "question": "How does AWS Lambda work, and what are the main benefits of serverless architectures?",
        "topic": "AWS",
        "category": "technical",
        "difficulty": "medium"
    },
    {
        "question": "Explain multi-region deployment configurations on AWS to ensure high availability and disaster recovery.",
        "topic": "AWS",
        "category": "technical",
        "difficulty": "hard"
    },

    # BEHAVIORAL
    {
        "question": "Describe a project deadline you had to hit. How did you organize your tasks?",
        "topic": "Behavioral",
        "category": "behavioral",
        "difficulty": "easy"
    },
    {
        "question": "Describe a conflict you had with a team member about technical implementation. How did you resolve it?",
        "topic": "Behavioral",
        "category": "behavioral",
        "difficulty": "medium"
    },
    {
        "question": "Tell me about a time you made a major engineering mistake that caused a production outage. How did you communicate and fix it?",
        "topic": "Behavioral",
        "category": "behavioral",
        "difficulty": "hard"
    }
]

def get_questions_by_criteria(
    topic: Optional[str] = None,
    category: Optional[str] = None,
    difficulty: Optional[str] = None
) -> List[Dict[str, str]]:
    """Filters the static question bank based on topic, category, or difficulty criteria."""
    results = QUESTION_BANK
    if topic:
        results = [q for q in results if q["topic"].lower() == topic.lower()]
    if category:
        results = [q for q in results if q["category"].lower() == category.lower()]
    if difficulty:
        results = [q for q in results if q["difficulty"].lower() == difficulty.lower()]
    return results
