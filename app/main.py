"""FastAPI app with the two endpoints: upload and list documents."""

import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from sqlalchemy import select

from app import chunking, config, database, embeddings, extract, vector_store

# Reject anything that is not one of these two strategies.
CHUNKING_STRATEGIES: set[str] = {"fixed", "paragraph"}


# Prepare the database, Qdrant collection and embedding model at startup.
@asynccontextmanager
async def lifespan(app: FastAPI):
    config.make_data_dir()
    database.init_db()
    vector_store.ensure_collection()
    embeddings.load_model()
    yield


app = FastAPI(title="Document Ingestion API", lifespan=lifespan)


@app.get("/")
def home():
    return {"message": "Welcome to the Document Ingestion API"}


# Accept a file, process it, and save the chunks and metadata.
@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    chunking_strategy: str = Form(...),
) -> dict:
    filename = file.filename or ""
    if not extract.is_allowed(filename):
        raise HTTPException(
            status_code=400, detail="Only .pdf and .txt files are allowed."
        )
    if chunking_strategy not in CHUNKING_STRATEGIES:
        raise HTTPException(
            status_code=400, detail="chunking_strategy must be 'fixed' or 'paragraph'."
        )

    data = await file.read()
    text = extract.extract_text(filename, data)
    chunks = chunking.chunk_text(
        text,
        chunking_strategy,
        size=config.CHUNK_SIZE,
        overlap=config.CHUNK_OVERLAP,
    )
    if not chunks:
        raise HTTPException(
            status_code=400, detail="No text could be extracted from the file."
        )

    vectors = embeddings.embed_texts(chunks)
    document_id = uuid.uuid4().hex
    vector_store.store_chunks(document_id, filename, chunks, vectors)

    session = database.get_db()
    try:
        session.add(
            database.Document(
                id=document_id,
                filename=filename,
                file_type=filename.rsplit(".", 1)[-1].lower(),
                chunking_strategy=chunking_strategy,
                chunk_count=len(chunks),
            )
        )
        session.commit()
    finally:
        session.close()

    return {
        "document_id": document_id,
        "filename": filename,
        "chunking_strategy": chunking_strategy,
        "chunk_count": len(chunks),
    }


# Return every saved document's metadata.
@app.get("/documents")
def list_documents() -> list[dict]:
    session = database.get_db()
    try:
        rows = session.scalars(
            select(database.Document).order_by(database.Document.created_at)
        ).all()
        return [
            {
                "document_id": row.id,
                "filename": row.filename,
                "file_type": row.file_type,
                "chunking_strategy": row.chunking_strategy,
                "chunk_count": row.chunk_count,
                "created_at": row.created_at.isoformat(),
            }
            for row in rows
        ]
    finally:
        session.close()
