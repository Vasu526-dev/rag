
from pathlib import Path
import os
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(ROOT_DIR / ".env")
load_dotenv(Path(__file__).resolve().parent / ".env")

DATA_DIR = ROOT_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
POLICY_DIR = DATA_DIR / "policies"
VECTORSTORE_DIR = ROOT_DIR / "vectorstore"

for folder in [UPLOAD_DIR, POLICY_DIR, VECTORSTORE_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# Groq API configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

# HuggingFace embedding configuration
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)

# RAG configuration
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 900))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 150))
RETRIEVAL_K = int(os.getenv("RETRIEVAL_K", 5))
