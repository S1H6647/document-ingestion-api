"""Settings loaded from the .env file."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Where the SQLite file lives.
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./data/app.db")

# Where Qdrant is running.
QDRANT_URL: str = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY: str = os.getenv("QDRANT_API_KEY", "")
QDRANT_COLLECTION: str = os.getenv("QDRANT_COLLECTION", "documents")

# Embedding model and its vector size.
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
EMBEDDING_DIMENSION: int = int(os.getenv("EMBEDDING_DIMENSION", "384"))

# Chunking defaults.
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))
PARAGRAPH_MAX_CHARS: int = int(os.getenv("PARAGRAPH_MAX_CHARS", "800"))


# Make the data folder so SQLite can create its file.
def make_data_dir() -> None:
    """Create the ./data folder if it does not exist."""
    Path("data").mkdir(parents=True, exist_ok=True)
