# Resume Analyzer (FastAPI + SBERT)

A portfolio project focused on semantic resume-to-role matching.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## What this app does
- Uploads a resume (`.txt`, `.pdf`, `.docx`)
- Accepts pasted job description text
- Converts both into SBERT embeddings (`all-MiniLM-L6-v2`)
- Returns:
  - one overall fit score
  - top requirement-to-evidence matches

## Why I designed it this way
- Single page + single API endpoint keeps the demo clear and fast to review.
- SBERT catches meaning similarity (for example, "built APIs" and "developed backend services") better than exact keyword checks.
- I return top matched evidence so the score is explainable, not just a black-box number.

## Known limitations
- PDF extraction quality depends on source formatting.
- This is semantic matching, not hiring advice or candidate ranking.
- First analysis can be slower while the model is loading.
