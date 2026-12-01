
from pathlib import Path
import pymupdf


def parse_file(file_path: str) -> list[dict]:
    """
    Read PDF or TXT files and return their text with source metadata.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    extension = path.suffix.lower()
    documents = []

    if extension == ".pdf":
        pdf = pymupdf.open(path)

        try:
            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text("text").strip()

                if text:
                    documents.append({
                        "text": text,
                        "metadata": {
                            "source": path.name,
                            "page": page_number,
                            "file_type": "pdf"
                        }
                    })
        finally:
            pdf.close()

    elif extension == ".txt":
        text = path.read_text(encoding="utf-8", errors="replace").strip()

        if text:
            documents.append({
                "text": text,
                "metadata": {
                    "source": path.name,
                    "page": 1,
                    "file_type": "txt"
                }
            })

    else:
        raise ValueError("Only PDF and TXT files are supported.")

    if not documents:
        raise ValueError("No readable text found in this file.")

    return documents
