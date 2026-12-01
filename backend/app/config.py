
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

CHROMA_DB_PATH = PROJECT_ROOT / "backend" / "data" / "chroma_db"

UPLOAD_DIR = PROJECT_ROOT / "backend" / "data" / "uploads"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

CHROMA_COLLECTION_NAME = "customer_support_docs"
