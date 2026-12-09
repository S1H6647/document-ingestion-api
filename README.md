# Document Ingestion API

Upload a PDF or TXT file. The app pulls out the text, cuts it into chunks,
turns each chunk into an embedding vector, stores the vectors in Qdrant, and
saves document metadata in SQLite.

## What each file does

| File | Purpose |
| --- | --- |
| `app/main.py` | Creates the FastAPI app and the two endpoints: `POST /upload` and `GET /documents`. |
| `app/config.py` | Reads settings from `.env` (database URL, Qdrant URL, model name, chunk sizes). |
| `app/extract.py` | Gets plain text out of a file. PDFs use `pypdf`; TXT is read directly. |
| `app/chunking.py` | Two chunkers: `chunk_fixed` (fixed characters with overlap) and `chunk_by_paragraph` (split on blank lines, merge small ones). |
| `app/embeddings.py` | Loads the `all-MiniLM-L6-v2` model once and turns text into 384-number vectors. |
| `app/vector_db.py` | Creates the Qdrant collection (size 384, cosine) and stores each chunk as a point. |
| `app/database.py` | The SQLAlchemy `documents` table and the SQLite session. |
| `docker-compose.yml` | Runs Qdrant locally. |
| `tests/` | Small tests for chunking and text extraction. |

## Run it

1. Start Qdrant:

   ```bash
   docker compose up -d
   ```

2. Create a virtual environment and install packages:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

   The first run downloads the embedding model, so it may take a minute.

3. Copy the example settings:

   ```bash
   cp .env.example .env
   ```

4. Start the API:

   ```bash
   uvicorn app.main:app --reload
   ```

5. Open http://localhost:8000/docs for the interactive API page.

## Example curl

```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@sample.pdf" \
  -F "chunking_strategy=fixed"
```

Response:

```json
{
  "document_id": "0f8c2c1a9b4d4c3e8a7f6d5e4c3b2a1f",
  "filename": "sample.pdf",
  "chunking_strategy": "fixed",
  "chunk_count": 12
}
```

## List saved documents

```bash
curl http://localhost:8000/documents
```

## Tests

```bash
pytest
```
