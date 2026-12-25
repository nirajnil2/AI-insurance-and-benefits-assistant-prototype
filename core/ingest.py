"""Load PDF/DOCX/TXT files and split them into chunks that keep their source."""
import io
from dataclasses import dataclass

from docx import Document
from pypdf import PdfReader


@dataclass
class Chunk:
    source: str
    page: int
    text: str


def read_pages(name: str, data: bytes) -> list[str]:
    ext = name.lower().rsplit(".", 1)[-1]
    if ext == "pdf":
        return [p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages]
    if ext == "docx":
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            lines += [" | ".join(c.text for c in r.cells) for r in table.rows]
        return ["\n".join(lines)]
    return [data.decode("utf-8", errors="ignore")]


def chunk_file(name: str, data: bytes, size: int = 180, overlap: int = 40) -> list[Chunk]:
    chunks = []
    for page_no, text in enumerate(read_pages(name, data), start=1):
        words = text.split()
        for start in range(0, len(words), size - overlap):
            chunks.append(Chunk(name, page_no, " ".join(words[start:start + size])))
            if start + size >= len(words):
                break
    return chunks
