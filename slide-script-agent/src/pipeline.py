from pathlib import Path
import re

def read_document(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8", errors="replace")

def split_sections(text: str) -> list[tuple[str, str]]:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    sections: list[tuple[str, list[str]]] = []
    current_title = "Overview"
    current_body: list[str] = []
    for ln in lines:
        if re.match(r"^(#{1,3}\s+|\d+\.\s+|[A-Z][A-Za-z\s]{2,28}:?$)", ln) and len(ln.split()) <= 6:
            if current_body:
                sections.append((current_title, current_body))
                current_body = []
            current_title = ln.lstrip("# ").rstrip(":")
        else:
            current_body.append(ln)
    if current_body:
        sections.append((current_title, current_body))
    return [(t, " ".join(b)) for t, b in sections]

def _split_long_sentence(sentence: str, max_words: int = 16) -> list[str]:
    cleaned = sentence.strip().rstrip(".!?")
    if not cleaned:
        return []
    words = cleaned.split()
    if len(words) <= max_words:
        return [cleaned + "."]
    parts = [p.strip() for p in re.split(r"\s+(?:while|whereas|which|that|where)\s+|[;—–]+\s*", cleaned) if p.strip()]
    if len(parts) > 1:
        out: list[str] = []
        for idx, p in enumerate(parts):
            chunk = p if idx == 0 else p[0].upper() + p[1:]
            out.append(chunk if chunk.endswith(".") else chunk + ".")
        return [item for item in out if len(item.split()) >= 3]
    chunks: list[str] = []
    for i in range(0, len(words), max_words):
        seg = " ".join(words[i:i + max_words]).strip()
        if len(seg.split()) >= 3:
            chunks.append(seg[0].upper() + seg[1:] + ("." if not seg.endswith(".") else ""))
    return chunks or [cleaned + "."]

def extract_bullets(body: str, max_points: int = 3) -> list[str]:
    raw_sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if len(s.strip()) > 15]
    bullets: list[str] = []
    for sent in raw_sentences:
        for part in _split_long_sentence(sent):
            if len(part.split()) >= 4 and part not in bullets:
                bullets.append(part)
            if len(bullets) >= max_points:
                return bullets
    if not bullets and body.strip():
        return [body.strip()[:160]]
    return bullets[:max_points]

def _to_spoken(sentence: str) -> str:
    s = sentence.strip().rstrip(".!?")
    if s:
        s = s[0].lower() + s[1:]
    return s

def build_speaker_script(title: str, bullets: list[str]) -> str:
    if not bullets:
        return f"Here we briefly cover {title.lower()}."
    transitions = ["And", "More importantly", "As a result", "On top of that"]
    parts = [f"In this part on {title.lower()}, the main takeaway is that {_to_spoken(bullets[0])}."]
    for idx, b in enumerate(bullets[1:]):
        cue = transitions[idx % len(transitions)]
        parts.append(f"{cue}, {_to_spoken(b)}.")
    return " ".join(parts)
