import re

RULES = [
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[REDACTED_IP]"),
    (re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"), "[REDACTED_EMAIL]"),
    (re.compile(r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*\S+"), r"\1=[REDACTED]"),
]


def sanitize_text(text: str) -> tuple[str, int]:
    cleaned = text
    total = 0
    for pattern, repl in RULES:
        cleaned, count = pattern.subn(repl, cleaned)
        total += count
    return cleaned, total
