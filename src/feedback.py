from collections import Counter
from dataclasses import dataclass
import re

from .config import ReadabilityConfig
from .extractor import ExtractedDocument, tokenize_words


@dataclass(frozen=True)
class FeedbackReport:
    detected_language: str
    german_ratio: float
    language_scores: dict[str, float]
    avg_sentence_length: float
    long_sentences: tuple[str, ...]
    b1_connectors_used: tuple[str, ...]
    repeated_openers: tuple[str, ...]
    rewrite_hints: tuple[str, ...]
    suggestions: tuple[str, ...]


LANGUAGE_MARKERS = {
    "german": {
        "der", "die", "das", "und", "ist", "sind", "ein", "eine", "einen",
        "nicht", "mit", "auf", "für", "von", "zu", "den", "dem", "als",
        "auch", "wie", "bei", "weil", "obwohl", "dass", "deshalb", "trotzdem",
        "damit", "wenn", "ich", "wir", "sie", "er",
    },
    "english": {
        "the", "and", "is", "are", "was", "were", "have", "has", "had", "for",
        "that", "this", "with", "from", "not", "but", "which", "can", "will",
        "because", "although", "however", "therefore",
    },
    "french": {
        "le", "la", "les", "et", "est", "sont", "un", "une", "des", "dans",
        "pour", "avec", "pas", "sur", "plus", "mais", "que", "qui", "nous", "vous",
    },
    "spanish": {
        "el", "la", "los", "las", "y", "es", "son", "un", "una", "en",
        "para", "con", "no", "por", "pero", "que", "como", "más", "nosotros",
    },
    "italian": {
        "il", "lo", "la", "i", "gli", "le", "e", "è", "sono", "un", "una",
        "per", "con", "non", "ma", "che", "come", "più", "noi", "voi",
    },
    "portuguese": {
        "o", "a", "os", "as", "e", "é", "são", "um", "uma", "para", "com",
        "não", "mas", "que", "como", "mais", "nós", "vocês", "por",
    },
    "dutch": {
        "de", "het", "een", "en", "is", "zijn", "niet", "met", "voor", "van",
        "op", "maar", "dat", "omdat", "hoewel", "daarom", "wij", "jullie",
    },
    "turkish": {
        "ve", "bir", "bu", "için", "ile", "ama", "çok", "daha", "gibi", "var",
        "yok", "değil", "ben", "biz", "onlar", "çünkü", "ancak",
    },
    "russian": {
        "и", "в", "не", "на", "что", "с", "по", "это", "как", "но",
        "для", "мы", "вы", "они", "потому", "хотя", "поэтому",
    },
}


def detect_language_profile(doc: ExtractedDocument) -> tuple[str, float, dict[str, float]]:
    text = doc.raw_text or ""
    tokens = tokenize_words(doc.normalized_text)
    if not tokens:
        return "unknown", 0.0, {}

    raw_hits: dict[str, float] = {}

    # 1. Script-based detection (scaled roughly to word-equivalent weight)
    bengali_chars = len(re.findall(r"[\u0980-\u09FF]", text))
    arabic_chars = len(re.findall(r"[\u0600-\u06FF]", text))
    hindi_chars = len(re.findall(r"[\u0900-\u097F]", text))
    cyrillic_chars = len(re.findall(r"[\u0400-\u04FF]", text))

    if bengali_chars >= 3:
        raw_hits["bengali"] = round(bengali_chars / 5.0, 2)
    if arabic_chars >= 3:
        raw_hits["arabic"] = round(arabic_chars / 5.0, 2)
    if hindi_chars >= 3:
        raw_hits["hindi"] = round(hindi_chars / 5.0, 2)
    if cyrillic_chars >= 3:
        raw_hits["russian"] = raw_hits.get("russian", 0.0) + round(cyrillic_chars / 5.0, 2)

    # 2. Word/character-based detection
    umlaut_hits = len(re.findall(r"[äöüßÄÖÜ]", text))
    turkish_chars = len(re.findall(r"[ğışüöçĞİŞÜÖÇ]", text))

    for lang, markers in LANGUAGE_MARKERS.items():
        hits = float(sum(1 for t in tokens if t in markers))
        if lang == "german":
            hits += umlaut_hits * 1.5
        elif lang == "turkish":
            hits += turkish_chars * 0.75
        if hits > 0:
            raw_hits[lang] = raw_hits.get(lang, 0.0) + hits

    total = sum(raw_hits.values())
    if total <= 0:
        return "other", 0.0, {}

    scores = {
        k: round(v / total, 2)
        for k, v in sorted(raw_hits.items(), key=lambda x: x[1], reverse=True)
    }
    de_ratio = scores.get("german", 0.0)

    if raw_hits.get("german", 0.0) >= 2.0 and raw_hits.get("english", 0.0) >= 2.0:
        if min(raw_hits["german"], raw_hits["english"]) / (raw_hits["german"] + raw_hits["english"]) >= 0.25:
            return "mixed_de_en", de_ratio, scores

    top_lang = max(raw_hits, key=raw_hits.get)
    return top_lang, de_ratio, scores


def _find_repeated_openers(sentences: tuple[str, ...]) -> tuple[str, ...]:
    openers = [" ".join(tokenize_words(s)[:2]) for s in sentences if len(tokenize_words(s)) >= 2]
    counts = Counter(openers)
    return tuple(phrase for phrase, cnt in counts.items() if cnt >= 2)


def _build_b1_rewrite_hints(sentences: tuple[str, ...], max_words: int) -> tuple[str, ...]:
    hints: list[str] = []
    for sent in sentences:
        words = tokenize_words(sent)
        if len(words) > max_words:
            short_preview = " ".join(sent.split()[:10])
            hints.append(
                f"Long sentence ({len(words)} words): '{short_preview}...' -> "
                "Consider splitting into 2 shorter sentences for clearer readability."
            )
    return tuple(hints[:4])


def generate_feedback(doc: ExtractedDocument, cfg: ReadabilityConfig) -> FeedbackReport:
    lang, de_ratio, lang_scores = detect_language_profile(doc)
    sentence_token_counts = [len(tokenize_words(s)) for s in doc.sentences if tokenize_words(s)]
    avg_len = round(sum(sentence_token_counts) / len(sentence_token_counts), 2) if sentence_token_counts else 0.0

    long_sents = tuple(s for s in doc.sentences if len(tokenize_words(s)) > cfg.long_sentence_words)
    lower_tokens = set(tokenize_words(doc.normalized_text))
    used_connectors = tuple(c for c in cfg.german_b1_connectors if c in lower_tokens)
    repeated_openers = _find_repeated_openers(doc.sentences)
    rewrite_hints = _build_b1_rewrite_hints(doc.sentences, cfg.long_sentence_words)

    suggestions: list[str] = []
    if avg_len > cfg.ideal_avg_sentence_words + 6:
        suggestions.append(f"Average sentence length is {avg_len} words; splitting dense sentences improves clarity.")
    if long_sents:
        suggestions.append(f"Found {len(long_sents)} sentence(s) over {cfg.long_sentence_words} words.")
    if repeated_openers:
        suggestions.append("Repeated sentence openers: " + ", ".join(repeated_openers) + ".")

    if lang in {"german", "mixed_de_en"}:
        verb_end = [c for c in used_connectors if c in {"weil", "obwohl", "dass", "damit", "wenn"}]
        pos2 = [c for c in used_connectors if c in {"deshalb", "trotzdem"}]
        if lang == "mixed_de_en":
            suggestions.append(f"Mixed German/English text detected (German share: {de_ratio:.0%}).")
        if verb_end:
            suggestions.append("Nebensatz connectors (" + ", ".join(verb_end) + ") -> verb goes to the end.")
        if pos2:
            suggestions.append("Adverbial connectors (" + ", ".join(pos2) + ") -> verb at Position 2.")
    elif lang == "english":
        suggestions.append("English text detected: keep transitions natural and vary sentence openers.")
    else:
        suggestions.append(f"Detected language: {lang}. Sentence length and structure were checked.")

    return FeedbackReport(
        detected_language=lang,
        german_ratio=de_ratio,
        language_scores=lang_scores,
        avg_sentence_length=avg_len,
        long_sentences=long_sents,
        b1_connectors_used=used_connectors,
        repeated_openers=repeated_openers,
        rewrite_hints=rewrite_hints,
        suggestions=tuple(suggestions),
    )
