from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.rag import build_or_rebuild_index, index_exists
from src.agent import ask_agent

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

DATA_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="Agentic RAG Insurance Assistant (Groq)",
    description="Ask questions about your uploaded insurance PDF documents.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)


@app.get("/")
def home():
    return FileResponse(str(TEMPLATES_DIR / "index.html"))


@app.get("/health")
def health():
    return {"status": "ok", "vector_index_exists": index_exists()}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    filename = Path(file.filename or "").name

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    # 20 MB upload limit for this learning project.
    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="PDF must be 20 MB or smaller.")

    destination = DATA_DIR / filename
    destination.write_bytes(content)

    try:
        stats = build_or_rebuild_index()
        return {
            "message": "PDF saved and vector index rebuilt successfully.",
            "filename": filename,
            **stats,
        }
    except Exception as exc:
        # Keep the uploaded file for inspection, but return a useful error.
        raise HTTPException(
            status_code=500,
            detail=f"PDF was saved, but indexing failed: {exc}",
        )


@app.post("/reindex")
def reindex():
    try:
        return {
            "message": "Vector index rebuilt successfully.",
            **build_or_rebuild_index(),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/chat")
def chat(request: ChatRequest):
    if not index_exists():
        raise HTTPException(
            status_code=400,
            detail="No indexed PDFs found. Upload PDF documents first.",
        )
    try:
        return ask_agent(request.question.strip())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Agent error: {exc}")
