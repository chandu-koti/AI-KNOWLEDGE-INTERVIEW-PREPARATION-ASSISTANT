# AI Interview Preparation Assistant Foundation

The AI Interview Preparation Assistant is designed to parse candidate resumes, analyze job requirements, run gap analyses, and conduct adaptive mock interview sessions. This project features a fully offline, deterministic parsing and scoring framework, backed by a FastAPI server, SQLAlchemy persistence, and a LangGraph workflow.

---

## Architecture Overview

```mermaid
graph TD
    A[FastAPI Client] -->|Upload Resume / JD / Sessions| B(API Routes)
    B -->|Database Sessions| C[(SQLAlchemy DB)]
    B -->|Run Analysis| D[Resume Service]
    D -->|Executes Workflow| E[LangGraph state_graph]
    
    subgraph LangGraph Workflow
        E --> START
        START --> ResumeParserAgent
        ResumeParserAgent --> SkillExtractorAgent
        SkillExtractorAgent --> JDAnalyzerAgent
        JDAnalyzerAgent --> GapAnalyzerAgent
        GapAnalyzerAgent --> QuestionGeneratorAgent
        QuestionGeneratorAgent --> END
    end
    
    subgraph Adaptive Interview Engine
        B -->|Progress Session| F[InterviewEngine]
        F -->|Evaluate Answers| G[evaluator.py]
        F -->|Progression Rules| H[question_selector.py]
        F -->|Check Gaps| I[followup.py]
        H -.->|Retrieve templates| J[question_bank.py]
    end
```

---

## Resume & JD Intelligence Pipelines

- **Resume Parsing (`parser.py`)**: Utilizes `PyPDF2` (PDFs), `python-docx` (DOCX), and UTF-8 decoder (plain text) to extract clean document texts.
- **Skill Extraction (`skills.py`)**: Deterministically matches programming, database, AI/ML, GenAI, and cloud platforms case-insensitively using regex boundary patterns.
- **Metadata Extractors (`extractor.py`)**: Regular expressions extract candidate experience years and highest degree level (PhD, Masters, Bachelors, or None).
- **JD Parser (`jd_parser.py`)**: Scans job descriptions to discover titles, required experience years, required degrees, matching required skills, and preferred nice-to-haves.

---

## Match Scoring Formula

The match score is computed using the following weights:
- **Skills Match (`70%`)**: The ratio of candidate skills matching required JD skills.
- **Experience Match (`20%`)**: The ratio of candidate experience to required experience (capped at 100.0).
- **Education Match (`10%`)**: Comparison of candidate degree rank to required degree rank.

$$\text{Overall Score} = (\text{Skills Score} \times 0.70) + (\text{Experience Score} \times 0.20) + (\text{Education Score} \times 0.10)$$

---

## Question Bank Architecture

The Question Bank (`question_bank.py`) is structured as a static dataset containing multi-difficulty questions mapped to:
- **Topic**: Python, FastAPI, PostgreSQL, LangGraph, Machine Learning, Deep Learning, Cloud, and Behavioral.
- **Category**: technical, project, behavioral, and gap_based.
- **Difficulty**: easy, medium, and hard.

It provides querying utilities to retrieve targeted prompts based on the candidate's custom resume requirements or general topics.

---

## Difficulty Progression Logic

Candidate difficulty adapts in real-time based on the score of their last answer:
- **Score $\ge$ 75%**: Escalates difficulty level (Easy $\to$ Medium $\to$ Hard).
- **Score < 50%**: De-escalates difficulty level (Hard $\to$ Medium $\to$ Easy).
- **Otherwise**: Maintained at the current difficulty level.

This adaptation allows the engine to evaluate candidate depth and accurately classify their technical seniority.

---

## Answer Evaluation Engine

The Evaluator (`evaluator.py`) scores candidate answer texts deterministically without external API calls:
1. **Keyword Score (`40%`)**: Verifies presence and density of topic-specific technical terminology.
2. **Relevance Score (`30%`)**: Overlap between non-stopwords in the prompt and candidate answers.
3. **Completeness Score (`20%`)**: Length checks to verify details.
4. **Communication Score (`10%`)**: Heuristic check for spelling structure, capitalization, and punctuation.

If the score of any response falls below **60%**, a contextual follow-up question is injected to probe the candidate's understanding further.

---

## Interview Recommendation Logic

At the end of the session, the engine generates a structured report containing:
- **Senority level classification**: Junior/Entry, Mid-Level, or Senior/Lead based on the difficulty patterns of the answers.
- **Hiring Recommendation**:
  - **Overall Score $\ge$ 80%**: `Strong Hire`
  - **Overall Score $\ge$ 65%**: `Hire`
  - **Overall Score $\ge$ 50%**: `Potential Hire`
  - **Otherwise**: `Do Not Hire`
- **Strong & Weak Topics**: Identifies topics scoring $\ge$ 75% as strengths, and topics scoring < 50% as gaps.
- **Actionable recommendations**: Mapped study recommendations targeting weak skills.

---

## Database Architecture

### Tables Schema

1. **`resumes`**: Stores document raw text, version numbers, upload datetime, user reference, and rolling analytics averages.
2. **`job_descriptions`**: Stores target jobs.
3. **`analysis_results`**: Persists match scores, gap analysis, recommendations, and analytics metrics.
4. **`interview_sessions`**: Tracks active interview questionnaires, overall metrics, level classification, and hiring recommendations.
5. **`interview_answers`**: Stores individual candidate answers, difficulty levels, evaluation scores, and feedback comments.
6. **`audit_logs`**: Chronologically tracks occurrences of `resume_upload`, `jd_upload`, `analysis_run`, `interview_start`, and `interview_complete`.

---

## Setup & Installation

### 1. Requirements

Install core dependencies:
```bash
pip install -r requirements.txt
```

### 2. Run Application

```bash
python src/main.py
```
Uvicorn binds to `http://127.0.0.1:8000`. Swagger documentation is available at `http://127.0.0.1:8000/docs`.

### 3. Verification & Tests

```bash
python -m pytest -v
```
