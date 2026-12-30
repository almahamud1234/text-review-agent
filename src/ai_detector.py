from dataclasses import dataclass
import math
from typing import Sequence

from .config import AIDetectionConfig
from .extractor import ExtractedDocument, tokenize_words


@dataclass(frozen=True)
class AIDetectionReport:
    risk_score: float
    risk_level: str
    burstiness: float
    lexical_diversity: float
    cliche_count: int
    matched_cliches: tuple[str, ...]
    reasons: tuple[str, ...]


def compute_burstiness(sentence_lengths: Sequence[int]) -> float:
    if len(sentence_lengths) < 2:
        return 0.0
    mean = sum(sentence_lengths) / len(sentence_lengths)
    if mean <= 0.0:
        return 0.0
    variance = sum((x - mean) ** 2 for x in sentence_lengths) / len(sentence_lengths)
    std_dev = math.sqrt(variance)
    # Coefficient of variation mapped smoothly to [0, 1]
    cv = std_dev / mean
    return round(max(0.0, min(1.0, cv)), 4)


def compute_lexical_diversity(tokens: Sequence[str]) -> float:
    if not tokens:
        return 0.0
    unique_count = len(set(w.lower() for w in tokens))
    # Root TTR stabilizes length sensitivity better than raw TTR
    rttr = unique_count / math.sqrt(len(tokens))
    # Normalize typical root-TTR range [3.0, 9.0] to [0, 1]
    normalized = (rttr - 3.0) / 6.0
    return round(max(0.0, min(1.0, normalized)), 4)


def detect_ai_likeness(doc: ExtractedDocument, cfg: AIDetectionConfig) -> AIDetectionReport:
    lengths = [len(tokenize_words(s)) for s in doc.sentences]
    valid_lengths = [n for n in lengths if n > 0]

    if len(valid_lengths) < cfg.min_sentences_for_scoring:
        return AIDetectionReport(
            risk_score=0.0,
            risk_level="LOW",
            burstiness=compute_burstiness(valid_lengths),
            lexical_diversity=compute_lexical_diversity(doc.tokens),
            cliche_count=0,
            matched_cliches=(),
            reasons=("Not enough sentences to reliably score AI-likeness patterns.",),
        )

    burstiness = compute_burstiness(valid_lengths)
    lexical_div = compute_lexical_diversity(doc.tokens)

    lower_text = doc.normalized_text.lower()
    matched = [phrase for phrase in cfg.cliche_phrases if phrase in lower_text]
    cliche_density = min(1.0, len(matched) / max(1.0, len(valid_lengths) / 4.0))

    # Low burstiness and low diversity increase AI-likeness risk
    burst_risk = max(0.0, min(1.0, 1.0 - (burstiness / max(0.01, cfg.burstiness_high_threshold))))
    div_risk = max(0.0, min(1.0, 1.0 - (lexical_div / max(0.01, cfg.lexical_diversity_low_threshold))))

    w_burst = cfg.weights.get("burstiness", 0.4)
    w_div = cfg.weights.get("lexical_diversity", 0.3)
    w_cliche = cfg.weights.get("cliche_density", 0.3)
    weight_sum = max(1e-9, w_burst + w_div + w_cliche)

    score = round(
        (w_burst * burst_risk + w_div * div_risk + w_cliche * cliche_density) / weight_sum,
        4,
    )

    high_th = cfg.risk_thresholds.get("high", 0.65)
    med_th = cfg.risk_thresholds.get("medium", 0.40)

    if score >= high_th:
        level = "HIGH"
    elif score >= med_th:
        level = "MEDIUM"
    else:
        level = "LOW"

    reasons: list[str] = []
    if burstiness < cfg.burstiness_low_threshold:
        reasons.append(
            f"Low sentence-length variation (burstiness={burstiness}); uniform rhythm often appears in generated drafts."
        )
    if lexical_div < cfg.lexical_diversity_low_threshold:
        reasons.append(
            f"Limited vocabulary variety (score={lexical_div}) across the text."
        )
    if matched:
        reasons.append(
            f"Found {len(matched)} formulaic/transition phrase(s): " + ", ".join(matched[:5])
        )
    if not reasons:
        reasons.append("Sentence rhythm and phrasing look varied with low formulaic overlap.")

    return AIDetectionReport(
        risk_score=score,
        risk_level=level,
        burstiness=burstiness,
        lexical_diversity=lexical_div,
        cliche_count=len(matched),
        matched_cliches=tuple(matched),
        reasons=tuple(reasons),
    )
