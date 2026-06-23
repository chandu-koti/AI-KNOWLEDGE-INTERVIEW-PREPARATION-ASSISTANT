import re
import logging

logger = logging.getLogger("ai_interview_assistant.resume.extractor")

def extract_experience(text: str) -> int:
    """Heuristically extracts years of experience from resume text."""
    if not text:
        return 0

    text_lower = text.lower()
    
    # Common patterns:
    # "5+ years of experience", "3 years", "8 yrs", "experience: 10 years"
    patterns = [
        r"(\d+)\s*(?:\+|-)?\s*years?\s+(?:of\s+)?experience",
        r"(\d+)\s*(?:\+|-)?\s*yrs?\s+(?:of\s+)?experience",
        r"experience\s*(?::|-)?\s*(\d+)\s*years?",
        r"(\d+)\s*(?:\+|-)?\s*years?\s+in\b",
        r"\b(\d+)\s*years?\b"
    ]
    
    found_years = []
    for pattern in patterns:
        matches = re.findall(pattern, text_lower)
        for m in matches:
            try:
                val = int(m)
                if 0 < val < 50:  # Exclude unrealistic numbers
                    found_years.append(val)
            except ValueError:
                pass
                
    if found_years:
        # Choose the maximum value found as it usually indicates total experience
        total_exp = max(found_years)
        logger.info(f"Extracted experience: {total_exp} years.")
        return total_exp
        
    logger.info("Could not extract experience, defaulting to 0.")
    return 0

def extract_education(text: str) -> str:
    """Heuristically extracts highest education level from resume text."""
    if not text:
        return "None"

    text_lower = text.lower()
    
    # Define degree levels and corresponding regex patterns (ordered highest to lowest)
    degrees = [
        ("PhD", [r"\bphd\b", r"\bph\.d\b", r"\bdoctorate\b", r"\bdoctor of philosophy\b"]),
        ("Masters", [r"\bmasters?\b", r"\bms\b", r"\bm\.s\b", r"\bmba\b", r"\bmtech\b", r"\bm\.tech\b", r"\bme\b", r"\bm\.e\b"]),
        ("Bachelors", [r"\bbachelors?\b", r"\bbs\b", r"\bb\.s\b", r"\bbtech\b", r"\bb\.tech\b", r"\bbe\b", r"\bb\.e\b", r"\bundergraduate\b"])
    ]
    
    for degree_name, patterns in degrees:
        for pattern in patterns:
            if re.search(pattern, text_lower):
                logger.info(f"Extracted education: {degree_name}.")
                return degree_name
                
    logger.info("Could not extract education, defaulting to None.")
    return "None"
