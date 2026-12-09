"""Split long text into smaller chunks."""

import re


# Split text into fixed-size character chunks, with a little overlap.
def chunk_fixed(text: str, size: int = 500, overlap: int = 50) -> list[str]:
    """Split text every `size` characters, repeating `overlap` characters."""
    text = text.strip()
    if not text:
        return []
    if overlap >= size:
        overlap = 0
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = end - overlap
    return chunks


# Group paragraphs into chunks of about `max_chars` characters.
def chunk_by_paragraph(text: str, max_chars: int = 800) -> list[str]:
    """Split on blank lines, then merge small paragraphs up to `max_chars`."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if not current:
            current = paragraph
        elif len(current) + 2 + len(paragraph) <= max_chars:
            current = current + "\n\n" + paragraph
        else:
            chunks.append(current)
            current = paragraph
    if current:
        chunks.append(current)
    return chunks


# Run the chunker the caller asked for.
def chunk_text(text: str, strategy: str, size: int = 500, overlap: int = 50) -> list[str]:
    """Choose fixed or paragraph chunking and return the chunks."""
    if strategy == "fixed":
        return chunk_fixed(text, size=size, overlap=overlap)
    return chunk_by_paragraph(text)
