from pathlib import Path

import pytest

from app.ingestion.document_loader import load_document
from app.ingestion.text_splitter import split_text


def test_split_text_basic():
    text = " ".join(f"word{i}" for i in range(25))
    chunks = split_text(text, chunk_size=10, chunk_overlap=2)

    assert len(chunks) == 3
    assert chunks[0].split()[0] == "word0"
    assert chunks[1].split()[0] == "word8"


def test_split_text_invalid_params():
    with pytest.raises(ValueError):
        split_text("hello world", chunk_size=0)

    with pytest.raises(ValueError):
        split_text("hello world", chunk_size=5, chunk_overlap=5)


def test_load_txt_document(tmp_path: Path):
    sample = tmp_path / "sample.txt"
    sample.write_text("Artificial intelligence is transforming software.", encoding="utf-8")

    doc = load_document(str(sample))
    assert doc["file_type"] == ".txt"
    assert "Artificial intelligence" in doc["text"]
    assert doc["character_count"] > 0


def test_load_document_unsupported(tmp_path: Path):
    bad = tmp_path / "sample.csv"
    bad.write_text("a,b,c", encoding="utf-8")

    with pytest.raises(ValueError):
        load_document(str(bad))
