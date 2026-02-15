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

## Deploy (GitHub Pages + FastAPI)
- GitHub Pages can host only the static frontend.
- FastAPI backend must be deployed separately (Render, Railway, etc.).
- This repo includes a Pages-ready frontend in `docs/`.

### GitHub Pages steps
1. Create repo: `https://github.com/greeshmanthsrireddy09-dev/Resume-Analyzer`
2. Push local code:
```bash
git push -u origin main
```
3. In GitHub repo settings: `Settings -> Pages`
4. Source: `Deploy from a branch`
5. Branch: `main` and folder: `/docs`
6. Open published site URL from the Pages section.

### Connect to backend
- In the published page, set `Backend API URL` to your deployed FastAPI URL.
- Example: `https://your-fastapi-service.onrender.com`
