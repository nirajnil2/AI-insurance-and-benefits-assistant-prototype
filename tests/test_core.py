from core.ingest import chunk_file
from core.retriever import Retriever
from core.validator import unsupported_numbers, validate


def test_retrieval_finds_maternity():
    chunks = chunk_file("p.txt", b"Maternity is covered after 24 months.")
    assert Retriever(chunks).search("maternity cover")


def test_unrelated_question_returns_nothing():
    chunks = chunk_file("p.txt", b"Maternity is covered after 24 months.")
    assert Retriever(chunks).search("car engine") == []


def test_validator():
    assert validate("Covered after 24 months.", 1)
    assert validate("Covered after 24 months [1].", 1) == []
    assert unsupported_numbers("Limit is 90,000 [1].", "Limit is 50,000") == ["90000"]
