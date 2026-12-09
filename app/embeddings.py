"""Load the sentence-transformers model once and make embeddings."""

from sentence_transformers import SentenceTransformer

from app import config

# The model is loaded once and kept in this variable.
_model: SentenceTransformer | None = None


# Load the embedding model into memory (called at startup).
def load_model() -> None:
    """Load EMBEDDING_MODEL once for the whole app."""
    global _model
    if _model is None:
        _model = SentenceTransformer(config.EMBEDDING_MODEL)


# Turn a list of texts into a list of vectors.
def embed_texts(texts: list[str]) -> list[list[float]]:
    """Return one 384-number vector for each text."""
    if _model is None:
        load_model()
    assert _model is not None
    vectors = _model.encode(texts, normalize_embeddings=True)
    return [vector.tolist() for vector in vectors]


# Turn a single search query into a vector.
def embed_query(text: str) -> list[float]:
    """Return one vector for a search query."""
    return embed_texts([text])[0]
