import re
from typing import Dict, List

SKILL_MAP = {
    "programming": {
        "Python": [r"\bpython\b"],
        "Java": [r"\bjava\b"],
        "C++": [r"\bc\+\+\b", r"\bcpp\b"],
        "JavaScript": [r"\bjavascript\b", r"\bjs\b"]
    },
    "aiml": {
        "Machine Learning": [r"\bmachine\s+learning\b", r"\bml\b"],
        "Deep Learning": [r"\bdeep\s+learning\b", r"\bdl\b"],
        "NLP": [r"\bnlp\b", r"\bnatural\s+language\s+processing\b"],
        "Computer Vision": [r"\bcomputer\s+vision\b", r"\bcv\b"],
        "TensorFlow": [r"\btensorflow\b", r"\btf\b"],
        "PyTorch": [r"\bpytorch\b"],
        "Scikit-learn": [r"\bscikit-learn\b", r"\bsklearn\b"]
    },
    "genai": {
        "LangChain": [r"\blangchain\b"],
        "LangGraph": [r"\blanggraph\b"],
        "ChromaDB": [r"\bchromadb\b", r"\bchroma\b"],
        "FAISS": [r"\bfaiss\b"],
        "OpenAI": [r"\bopenai\b"],
        "Gemini": [r"\bgemini\b"],
        "CrewAI": [r"\bcrewai\b"],
        "RAG": [r"\brag\b", r"\bretrieval-augmented\s+generation\b", r"\bretrieval\s+augmented\s+generation\b"]
    },
    "cloud": {
        "AWS": [r"\baws\b", r"\bamazon\s+web\s+services\b"],
        "Azure": [r"\bazure\b"],
        "GCP": [r"\bgcp\b", r"\bgoogle\s+cloud\b", r"\bgoogle\s+cloud\s+platform\b"]
    },
    "database": {
        "PostgreSQL": [r"\bpostgresql\b", r"\bpostgres\b"],
        "MySQL": [r"\bmysql\b"],
        "MongoDB": [r"\bmongodb\b", r"\bmongo\b"]
    }
}

def extract_categorized_skills(text: str) -> Dict[str, List[str]]:
    """Analyzes text and returns a dict mapping categories to lists of matched skills."""
    if not text:
        return {cat: [] for cat in SKILL_MAP}

    text_lower = text.lower()
    extracted = {}

    for category, skills in SKILL_MAP.items():
        extracted[category] = []
        for skill_name, patterns in skills.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    extracted[category].append(skill_name)
                    break  # Found match for this skill, move to next skill
                    
    return extracted

def flatten_skills(categorized: Dict[str, List[str]]) -> List[str]:
    """Flattens a categorized skill dict into a flat list of string names."""
    flat = []
    for skills in categorized.values():
        flat.extend(skills)
    return flat
