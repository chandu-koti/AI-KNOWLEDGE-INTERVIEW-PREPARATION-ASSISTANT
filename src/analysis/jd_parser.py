import re
import logging
from typing import Dict, List
from src.resume.skills import extract_categorized_skills, flatten_skills

logger = logging.getLogger("ai_interview_assistant.analysis.jd_parser")

def extract_jd_title(text: str) -> str:
    """Heuristically extracts job title from JD text."""
    if not text:
        return "Unknown Role"
        
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if lines:
        # Check first line. If short enough, it is likely the title.
        first_line = lines[0]
        if len(first_line) < 100 and not any(kw in first_line.lower() for kw in ["description", "summary", "responsibilities"]):
            return first_line
            
    # Look for patterns like "title: Software Engineer"
    match = re.search(r"\bjob\s+title\s*:\s*(.*)", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
        
    return "Software Engineer"

def extract_jd_skills(text: str) -> Dict[str, List[str]]:
    """Extracts categorized required skills from the job description text."""
    return extract_categorized_skills(text)

def extract_jd_preferred_skills(text: str) -> List[str]:
    """Extracts preferred/nice-to-have skills from the JD text."""
    if not text:
        return []

    # Simple heuristic: find sentences containing nice-to-have keywords, and extract skills from them
    sentences = re.split(r"[.!?\n]", text)
    preferred_keywords = ["preferred", "nice to have", "plus", "desired", "bonus", "advantage"]
    
    preferred_sentences = []
    for s in sentences:
        if any(kw in s.lower() for kw in preferred_keywords):
            preferred_sentences.append(s)

    combined_preferred_text = " ".join(preferred_sentences)
    categorized = extract_categorized_skills(combined_preferred_text)
    return flatten_skills(categorized)

def extract_jd_experience(text: str) -> int:
    """Extracts required years of experience from JD text."""
    if not text:
        return 0

    text_lower = text.lower()
    patterns = [
        r"(\d+)\s*(?:\+|-)?\s*years?\s+(?:of\s+)?experience",
        r"(\d+)\s*(?:\+|-)?\s*yrs?\s+(?:of\s+)?experience",
        r"experience\s*(?::|-)?\s*(\d+)\s*years?",
        r"(\d+)\s*(?:\+|-)?\s*years?\s+required"
    ]
    
    found = []
    for pattern in patterns:
        matches = re.findall(pattern, text_lower)
        for m in matches:
            try:
                val = int(m)
                if 0 < val < 25:
                    found.append(val)
            except ValueError:
                pass
                
    return min(found) if found else 0

def extract_jd_education(text: str) -> str:
    """Extracts minimum required education level from JD text."""
    if not text:
        return "None"

    text_lower = text.lower()
    
    # Ordered from lowest to highest. We return the lowest degree mentioned as the minimum requirement.
    degrees = [
        ("Bachelors", [r"\bbachelors?\b", r"\bbs\b", r"\bb\.s\b", r"\bbtech\b", r"\bb\.tech\b", r"\bbe\b", r"\bb\.e\b"]),
        ("Masters", [r"\bmasters?\b", r"\bms\b", r"\bm\.s\b", r"\bmba\b", r"\bmtech\b", r"\bm\.tech\b"]),
        ("PhD", [r"\bphd\b", r"\bph\.d\b", r"\bdoctorate\b"])
    ]
    
    for degree_name, patterns in degrees:
        for pattern in patterns:
            if re.search(pattern, text_lower):
                return degree_name
                
    return "None"
