import os
import time

from google import genai
from google.genai import errors, types

from .prompts import PROMPTS
from .validator import unsupported_numbers, validate

NOT_FOUND = "I could not find this in the uploaded documents."


def ask_gemini(prompt: str, system: str) -> str:
    client = genai.Client()
    models = [os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
              "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]
    last_error = None
    for model in dict.fromkeys(models):
        for wait in (2, 5):
            try:
                reply = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(system_instruction=system),
                )
                return reply.text or ""
            except errors.APIError as e:
                if e.code not in (404, 429, 500, 503):
                    raise
                last_error = e
                if e.code in (404, 429):
                    break
                time.sleep(wait)
    raise last_error


def answer(question: str, retriever, mode: str) -> dict:
    hits = retriever.search(question)
    if not hits:
        return {"answer": NOT_FOUND, "sources": [], "warnings": []}
    context = "\n\n".join(f"[{i}] ({c.source}, page {c.page})\n{c.text}"
                          for i, (c, _) in enumerate(hits, 1))
    if not os.getenv("GEMINI_API_KEY"):
        return {"answer": "No API key set. Showing the most relevant passages only.",
                "sources": hits, "warnings": []}
    try:
        text = ask_gemini(f"Excerpts:\n{context}\n\nQuestion: {question}", PROMPTS[mode])
    except errors.APIError as e:
        return {"answer": "Gemini is unavailable right now. Showing matching passages only.",
                "sources": hits, "warnings": [f"Error code {e.code}. Try again later."]}
    if not text.strip():
        return {"answer": "The model returned no text. Try again.",
                "sources": hits, "warnings": []}
    if text.strip().startswith("NOT_FOUND"):
        return {"answer": NOT_FOUND, "sources": hits, "warnings": []}
    warnings = validate(text, len(hits))
    extra = unsupported_numbers(text, context)
    if extra:
        warnings.append("Check these numbers against the source: " + ", ".join(extra))
    return {"answer": text, "sources": hits, "warnings": warnings}