from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import List, Tuple

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="Resume Analyzer")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def _get_sbert_model():
    try:
        from sentence_transformers import SentenceTransformer
    except ModuleNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Missing dependency: sentence-transformers. Install dependencies with: pip install -r requirements.txt",
        ) from exc

    # Lazy-load to keep app startup reliable on fresh environments.
    if not hasattr(_get_sbert_model, "_model"):
        _get_sbert_model._model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _get_sbert_model._model


def _extract_text_from_pdf(data: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ModuleNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Missing dependency: pypdf. Install dependencies with: pip install -r requirements.txt",
        ) from exc

    reader = PdfReader(BytesIO(data))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def _extract_text_from_docx(data: bytes) -> str:
    try:
        from docx import Document
    except ModuleNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Missing dependency: python-docx. Install dependencies with: pip install -r requirements.txt",
        ) from exc

    document = Document(BytesIO(data))
    return "\n".join(paragraph.text for paragraph in document.paragraphs)


def _extract_text(file_name: str, data: bytes) -> str:
    suffix = Path(file_name).suffix.lower()
    if suffix == ".txt":
        return data.decode("utf-8", errors="ignore")
    if suffix == ".pdf":
        return _extract_text_from_pdf(data)
    if suffix == ".docx":
        return _extract_text_from_docx(data)
    raise HTTPException(
        status_code=400,
        detail=f"Unsupported file format '{suffix}'. Use .txt, .pdf, or .docx.",
    )


def _split_sentences(text: str) -> List[str]:
    candidates = [line.strip() for line in text.replace("\r", "").split("\n")]
    return [line for line in candidates if len(line) > 20]


def _top_matches(job_text: str, resume_text: str, k: int = 5) -> List[Tuple[str, str, float]]:
    try:
        from sentence_transformers import util
    except ModuleNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Missing dependency: sentence-transformers. Install dependencies with: pip install -r requirements.txt",
        ) from exc

    job_lines = _split_sentences(job_text)
    resume_lines = _split_sentences(resume_text)
    if not job_lines or not resume_lines:
        return []

    model = _get_sbert_model()
    job_embeddings = model.encode(job_lines, convert_to_tensor=True)
    resume_embeddings = model.encode(resume_lines, convert_to_tensor=True)
    similarity_matrix = util.cos_sim(job_embeddings, resume_embeddings)

    pairs: List[Tuple[str, str, float]] = []
    for i, job_line in enumerate(job_lines):
        best_index = int(similarity_matrix[i].argmax().item())
        score = float(similarity_matrix[i][best_index].item())
        pairs.append((job_line, resume_lines[best_index], score))

    pairs.sort(key=lambda item: item[2], reverse=True)
    return pairs[:k]


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/analyze")
async def analyze(resume: UploadFile = File(...), job_description_text: str = Form(...)):
    try:
        from sentence_transformers import util
    except ModuleNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Missing dependency: sentence-transformers. Install dependencies with: pip install -r requirements.txt",
        ) from exc

    resume_bytes = await resume.read()
    resume_text = _extract_text(resume.filename or "resume.txt", resume_bytes).strip()
    jd_text = job_description_text.strip()

    if len(resume_text) < 30 or len(jd_text) < 30:
        raise HTTPException(status_code=400, detail="Please provide meaningful resume text and job description text.")

    model = _get_sbert_model()
    resume_embedding = model.encode(resume_text, convert_to_tensor=True)
    jd_embedding = model.encode(jd_text, convert_to_tensor=True)
    overall_score = float(util.cos_sim(jd_embedding, resume_embedding).item())

    matches = _top_matches(jd_text, resume_text, k=5)
    return {
        "score": round(overall_score * 100, 2),
        "top_matches": [
            {
                "job_requirement": job_line,
                "resume_evidence": resume_line,
                "similarity": round(score * 100, 2),
            }
            for job_line, resume_line, score in matches
        ],
    }
