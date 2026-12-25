# AI Document Assistants (Python, RAG, Streamlit)

1. Insurance Policy Analyzer
2. Employee Benefits Assistant

## Run (Python 3.10+)

    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env
    streamlit run app.py

Add your API key to `.env`. Without a key the app still shows matching passages.

## Test

    python -m pytest

See docs/WORKFLOW.md for the pipeline.

## Screenshots

### Insurance Policy Analyzer

![Insurance Policy Analyzer](screenshots/insurance.png)
