from dataclasses import dataclass
import re

from .config import ReadabilityConfig
from .extractor import ExtractedDocument, tokenize_words


@dataclass(frozen=True)
class FeedbackReport:
    detected_language: str
    avg_sentence_length: float
    long_sentences: tuple[str, ...]
    b1_connectors_used: tuple[str, ...]
    rewrite_hints: tuple[str, ...]
    suggestions: tuple[str, ...]


def detect_language(doc: ExtractedDocument) -> str:
    tokens = tokenize_words(doc.normalized_text)
    if not tokens:
        return "unknown"

    german_markers = {
        "der", "die", "das", "und", "ist", "sind", "ein", "eine", "einen",
        "einem", "einer", "nicht", "mit", "auf", "für", "von", "zu", "den",
        "dem", "des", "als", "auch", "wie", "bei", "weil", "obwohl", "dass",
        "deshalb", "trotzdem", "damit", "wenn", "ich", "wir", "sie", "er",
    }
    english_markers = {
        "the", "and", "is", "are", "was", "were", "have", "has", "had", "for",
        "that", "this", "with", "from", "not", "but", "which", "can", "will",
        "because", "although", "however", "therefore", "system", "data",
    }

    umlaut_hits = len(re.findall(r"[äöüßÄÖÜ]", doc.raw_text))
    de_hits = sum(1 for t in tokens if t in german_markers) + (umlaut_hits * 2)
    en_hits = sum(1 for t in tokens if t in english_markers)

    if de_hits > en_hits and de_hits >= 2:
        return "german"
    if en_hits >= de_hits and en_hits >= 2:
        return "english"
    return "other"


def _build_b1_rewrite_hints(sentences: tuple[str, ...], max_words: int) -> tuple[str, ...]:
    hints: list[str] = []
    for sent in sentences:
        words = tokenize_words(sent)
        if len(words) > max_words:
            short_preview = " ".join(sent.split()[:12])
            hints.append(
                f"Lang ({len(words)} Wörter): '{short_preview}...' -> "
                "In 2 kürzere B1-Sätze teilen oder mit klarer Konnektor-Stellung (z. B. ..., weil / ..., deshalb ...) umstellen."
            )
    return tuple(hints[:4])


def generate_feedback(doc: ExtractedDocument, cfg: ReadabilityConfig) -> FeedbackReport:
    lang = detect_language(doc)
    sentence_token_counts = [len(tokenize_words(s)) for s in doc.sentences if tokenize_words(s)]
    avg_len = (
        round(sum(sentence_token_counts) / len(sentence_token_counts), 2)
        if sentence_token_counts
        else 0.0
    )

    long_sents = tuple(
        s for s in doc.sentences if len(tokenize_words(s)) > cfg.long_sentence_words
    )

    lower_tokens = set(tokenize_words(doc.normalized_text))
    used_connectors = tuple(c for c in cfg.german_b1_connectors if c in lower_tokens)

    rewrite_hints = _build_b1_rewrite_hints(doc.sentences, cfg.long_sentence_words)

    suggestions: list[str] = []
    if avg_len > cfg.ideal_avg_sentence_words + 6:
        suggestions.append(
            f"Average sentence length is {avg_len} words; splitting dense sentences improves clarity."
        )
    if long_sents:
        suggestions.append(
            f"Found {len(long_sents)} sentence(s) over {cfg.long_sentence_words} words that may be hard to scan."
        )

    if lang == "german":
        if used_connectors:
            suggestions.append(
                "German B1 connectors detected ("
                + ", ".join(used_connectors)
                + "); check verb position (Verb am Ende bei Nebensätzen wie weil/obwohl/dass, Position 2 nach deshalb/trotzdem)."
            )
        else:
            suggestions.append(
                "German text detected: consider using B1 connectors (weil, obwohl, deshalb, trotzdem) to link ideas naturally."
            )
    elif lang == "english":
        suggestions.append(
            "English text detected: keep transitions natural and avoid overly repetitive sentence openers."
        )
    else:
        suggestions.append(
            f"Detected language: {lang}. General structure and sentence length were checked."
        )

    return FeedbackReport(
        detected_language=lang,
        avg_sentence_length=avg_len,
        long_sentences=long_sents,
        b1_connectors_used=used_connectors,
        rewrite_hints=rewrite_hints,
        suggestions=tuple(suggestions),
    )
