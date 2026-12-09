import pytest

from app import extract


def test_is_allowed_accepts_pdf_and_txt() -> None:
    assert extract.is_allowed("paper.PDF")
    assert extract.is_allowed("notes.txt")
    assert not extract.is_allowed("image.png")


def test_extract_txt_decodes_bytes() -> None:
    assert extract.extract_text("notes.txt", b"hello") == "hello"


def test_extract_text_rejects_bad_encoding_gracefully() -> None:
    # Bad UTF-8 is replaced instead of raising.
    assert extract.extract_text("notes.txt", b"\xff") == "\ufffd"


def test_extract_text_unknown_extension_raises() -> None:
    with pytest.raises(ValueError):
        extract.extract_text("photo.png", b"x")
