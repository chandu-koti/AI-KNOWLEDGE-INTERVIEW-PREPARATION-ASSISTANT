import io
import logging
from PyPDF2 import PdfReader
from docx import Document

logger = logging.getLogger("ai_interview_assistant.resume.parser")

def parse_pdf(file_bytes: bytes) -> str:
    """Extracts text from PDF file bytes."""
    logger.info("Parsing PDF file content.")
    try:
        pdf_file = io.BytesIO(file_bytes)
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception as e:
        logger.error(f"Error parsing PDF resume: {e}")
        raise ValueError(f"Failed to parse PDF: {e}")

def parse_docx(file_bytes: bytes) -> str:
    """Extracts text from DOCX file bytes."""
    logger.info("Parsing DOCX file content.")
    try:
        docx_file = io.BytesIO(file_bytes)
        doc = Document(docx_file)
        text = []
        for paragraph in doc.paragraphs:
            text.append(paragraph.text)
        return "\n".join(text)
    except Exception as e:
        logger.error(f"Error parsing DOCX resume: {e}")
        raise ValueError(f"Failed to parse DOCX: {e}")

def parse_txt(file_bytes: bytes) -> str:
    """Extracts text from plain text file bytes."""
    logger.info("Parsing plain text content.")
    try:
        return file_bytes.decode("utf-8", errors="ignore")
    except Exception as e:
        logger.error(f"Error decoding TXT resume: {e}")
        raise ValueError(f"Failed to parse TXT: {e}")

def parse_resume(file_name: str, file_bytes: bytes) -> str:
    """Dispatches parsing to correct helper based on file extension."""
    ext = file_name.lower().split(".")[-1]
    if ext == "pdf":
        return parse_pdf(file_bytes)
    elif ext in ("docx", "doc"):
        return parse_docx(file_bytes)
    elif ext in ("txt", "md"):
        return parse_txt(file_bytes)
    else:
        logger.warning(f"Unsupported extension '.{ext}'. Defaulting to UTF-8 text decode.")
        return parse_txt(file_bytes)
