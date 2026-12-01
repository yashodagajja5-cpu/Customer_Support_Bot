
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.config import UPLOAD_DIR
from app.services.parser import parse_file
from app.services.chunker import chunk_documents
from app.services.vector_store import vector_store

router = APIRouter(prefix="/api", tags=["Documents"])

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".txt"}


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    file_path = UPLOAD_DIR / Path(file.filename).name

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        file_path.write_bytes(content)

        documents = parse_file(str(file_path))
        chunks = chunk_documents(documents)

        stored_count = vector_store.add_documents(chunks)

        return {
            "message": "Document uploaded successfully!",
            "filename": file.filename,
            "chunks_created": len(chunks),
            "chunks_stored": stored_count
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )

    finally:
        await file.close()
