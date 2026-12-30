from pathlib import Path
import re


def read_local_text(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return "\n".join((p.extract_text() or "") for p in reader.pages).strip()
    return path.read_text(encoding="utf-8", errors="replace")


def search_passages(text: str, query: str, top_k: int = 3) -> list[dict]:
    q_words = set(re.findall(r"[\wÄÖÜäöüß\u0980-\u09FF]{3,}", query.lower()))
    if not q_words:
        return []
    sents = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", re.sub(r"\s+", " ", text).strip()) if s.strip()]
    hits = []
    for idx, sent in enumerate(sents, start=1):
        s_words = set(re.findall(r"[\wÄÖÜäöüß\u0980-\u09FF]{3,}", sent.lower()))
        overlap = q_words & s_words
        if overlap:
            hits.append({"line": idx, "score": round(len(overlap) / len(q_words), 2), "text": sent})
    hits.sort(key=lambda item: item["score"], reverse=True)
    return hits[:top_k]
