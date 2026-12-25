# Workflow

```mermaid
flowchart TD
    A[Upload PDF / DOCX / TXT] --> B[Extract text page by page]
    B --> C[Split into overlapping chunks]
    C --> D[Build TF-IDF index]
    Q[User question] --> E[Retrieve top 4 chunks]
    D --> E
    E -->|no match| N[Reply: not found]
    E --> F[Prompt: rules + numbered excerpts]
    F --> G[Claude writes a cited answer]
    G --> H[Check citations and numbers]
    H --> I[Show answer, warnings, sources]
```

| Step | File |
|---|---|
| Ingest and chunk | core/ingest.py |
| Retrieve | core/retriever.py |
| Prompt | core/prompts.py |
| Generate | core/rag.py |
| Validate | core/validator.py |
| Interface | core/ui.py, pages/ |

## Limits
- Scanned PDFs need OCR.
- TF-IDF matches words, not meaning. Embeddings are the next upgrade.
- The checks flag some problems; they do not prove an answer is correct.
- With an API key set, retrieved excerpts are sent to the model provider.
