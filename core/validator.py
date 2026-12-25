"""Checks that reduce unsupported answers."""
import re


def validate(answer: str, n_sources: int) -> list[str]:
    warnings = []
    cited = {int(x) for x in re.findall(r"\[(\d+)\]", answer)}
    if not cited:
        warnings.append("The answer cites no source.")
    if any(c < 1 or c > n_sources for c in cited):
        warnings.append("The answer cites a source that does not exist.")
    body = answer.split("Missing information:")[0]
    numbers = re.findall(r"\d[\d,]*(?:\.\d+)?", re.sub(r"\[\d+\]", "", body))
    if numbers and not cited:
        warnings.append("Figures are stated without a source.")
    return warnings


def unsupported_numbers(answer: str, context: str) -> list[str]:
    body = re.sub(r"\[\d+\]", "", answer.split("Missing information:")[0])
    clean = lambda s: {n.replace(",", "").rstrip(".") for n in re.findall(r"\d[\d,.]*", s)}
    return sorted(clean(body) - clean(context))
