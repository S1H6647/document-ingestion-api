from app import chunking


def test_chunk_fixed_respects_size_and_overlap() -> None:
    text = "a" * 1200
    chunks = chunking.chunk_fixed(text, size=500, overlap=50)
    assert [len(c) for c in chunks] == [500, 500, 300]
    # Each chunk starts 450 characters after the previous one (size - overlap).
    assert chunks[1] == text[450:950]


def test_chunk_by_paragraph_merges_under_limit() -> None:
    text = "first\n\nsecond\n\nthird"
    chunks = chunking.chunk_by_paragraph(text, max_chars=800)
    assert chunks == ["first\n\nsecond\n\nthird"]


def test_chunk_by_paragraph_splits_when_over_limit() -> None:
    text = "x" * 600 + "\n\n" + "y" * 600
    chunks = chunking.chunk_by_paragraph(text, max_chars=800)
    assert len(chunks) == 2


def test_chunk_text_picks_strategy() -> None:
    text = "one\n\ntwo"
    assert chunking.chunk_text(text, "paragraph") == ["one\n\ntwo"]
    assert len(chunking.chunk_text(text, "fixed", size=3, overlap=0)) > 1
