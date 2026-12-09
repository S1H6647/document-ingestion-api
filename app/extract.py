"""Turn an uploaded file into plain text."""

import io
from pathlib import Path

from pypdf import PdfReader

ALLOWED_EXTENSIONS: set[str] = {".pdf", ".txt"}


# Check that the uploaded file has a name we support.
def is_allowed(filename: str) -> bool:
    """Return True if the file ends in .pdf or .txt."""
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


# Read all pages of a PDF and join their text.
def extract_pdf(data: bytes) -> str:
    """Extract text from PDF bytes using pypdf."""
    reader = PdfReader(io.BytesIO(data))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


# Read a plain text file and decode it.
def extract_txt(data: bytes) -> str:
    """Decode TXT bytes into a string."""
    return data.decode("utf-8", errors="replace")


# Pick the right extractor based on the file extension.
def extract_text(filename: str, data: bytes) -> str:
    """Extract text from a file, choosing PDF or TXT by extension."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        return extract_pdf(data)
    if suffix == ".txt":
        return extract_txt(data)
    raise ValueError(f"Unsupported file type: {suffix}")
