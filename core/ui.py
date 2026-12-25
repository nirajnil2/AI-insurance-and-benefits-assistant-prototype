from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from .ingest import chunk_file
from .rag import answer
from .retriever import Retriever

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "sample"


def run(mode: str, title: str, sample: str, example: str):
    load_dotenv()
    st.title(title)
    st.caption("Informational only. Confirm with your insurer or HR before acting.")
    files = st.file_uploader("Upload documents", ["pdf", "docx", "txt"],
                             accept_multiple_files=True, key=f"{mode}-files")
    use_sample = st.checkbox("Use the sample document", value=not files, key=f"{mode}-sample")
    docs = [(f.name, f.getvalue()) for f in files or []]
    if use_sample:
        docs.append((sample, (SAMPLES / sample).read_bytes()))
    if not docs:
        st.info("Upload a document to begin.")
        return
    try:
        retriever = Retriever([c for name, data in docs for c in chunk_file(name, data)])
    except Exception as e:
        st.error(f"Could not read the documents: {e}")
        return
    with st.form(f"{mode}-form"):
        question = st.text_input("Your question", placeholder=example)
        asked = st.form_submit_button("Ask")
    if not (asked and question.strip()):
        return
    try:
        with st.spinner("Searching..."):
            result = answer(question, retriever, mode)
    except Exception as e:
        st.error(f"Model request failed: {e}")
        return
    st.markdown(result["answer"].replace("$", "\\$"))
    for w in result["warnings"]:
        st.warning(w)
    for i, (c, score) in enumerate(result["sources"], 1):
        with st.expander(f"[{i}] {c.source}, page {c.page} (match {score:.2f})"):
            st.text(c.text)
