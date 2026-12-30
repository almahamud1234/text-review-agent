from dataclasses import dataclass
from pathlib import Path
import re


@dataclass(frozen=True)
class ExtractedDocument:
    source: str
    raw_text: str
    normalized_text: str
    sentences: tuple[str, ...]
    tokens: tuple[str, ...]


def _read_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            f"PDF support requires pypdf. Install it or pass a .txt/.md file: {path}"
        ) from exc

    reader = PdfReader(str(path))
    pages = [(page.extract_text() or "") for page in reader.pages]
    return "\n".join(pages)


def read_document(path: Path) -> str:
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Document not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _read_pdf(path)
    if suffix in {".txt", ".md", ".rst", ".log"}:
        return path.read_text(encoding="utf-8", errors="replace")

    return path.read_text(encoding="utf-8", errors="replace")


def normalize_whitespace(text: str) -> str:
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def tokenize_words(text: str, stop_words: frozenset[str] = frozenset()) -> list[str]:
    words = re.findall(r"[\wÀ-ÿ]+", text.lower(), flags=re.UNICODE)
    if not stop_words:
        return words
    return [w for w in words if w not in stop_words and len(w) > 1]


def split_sentences(text: str) -> tuple[str, ...]:
    compact = re.sub(r"\s+", " ", text).strip()
    if not compact:
        return ()
    parts = re.split(r"(?<=[.!?।])\s+", compact)
    return tuple(p.strip() for p in parts if p.strip())


def extract_document(path: Path, stop_words: frozenset[str] = frozenset()) -> ExtractedDocument:
    raw = read_document(path)
    norm = normalize_whitespace(raw)
    sentences = split_sentences(norm)
    tokens = tuple(tokenize_words(norm, stop_words=stop_words))
    return ExtractedDocument(
        source=str(path),
        raw_text=raw,
        normalized_text=norm,
        sentences=sentences,
        tokens=tokens,
    )
