import pytest
from unittest.mock import MagicMock, patch
from src.resume.parser import parse_txt, parse_resume

def test_parse_txt_success():
    content = b"John Doe resume text"
    result = parse_txt(content)
    assert result == "John Doe resume text"

def test_parse_resume_txt_dispatcher():
    content = b"Candidate details"
    result = parse_resume("test_resume.txt", content)
    assert result == "Candidate details"

@patch("src.resume.parser.PdfReader")
def test_parse_pdf_success(mock_pdf_reader):
    # Mocking PdfReader to simulate reading a PDF document
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "Extracted PDF resume details"
    
    mock_reader_instance = MagicMock()
    mock_reader_instance.pages = [mock_page]
    mock_pdf_reader.return_value = mock_reader_instance
    
    result = parse_resume("test.pdf", b"mock pdf bytes")
    assert result == "Extracted PDF resume details\n"

@patch("src.resume.parser.Document")
def test_parse_docx_success(mock_document_class):
    # Mocking docx Document reading paragraph text
    mock_paragraph = MagicMock()
    mock_paragraph.text = "Extracted DOCX resume details"
    
    mock_doc_instance = MagicMock()
    mock_doc_instance.paragraphs = [mock_paragraph]
    mock_document_class.return_value = mock_doc_instance
    
    result = parse_resume("test.docx", b"mock docx bytes")
    assert result == "Extracted DOCX resume details"
