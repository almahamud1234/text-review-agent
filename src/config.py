from dataclasses import dataclass
from pathlib import Path
import json


@dataclass(frozen=True)
class SimilarityConfig:
    ngram_size: int
    min_sentence_words: int
    high_risk_threshold: float
    medium_risk_threshold: float
    passage_match_threshold: float
    stop_words: frozenset[str]


@dataclass(frozen=True)
class AIDetectionConfig:
    min_sentences_for_scoring: int
    burstiness_low_threshold: float
    burstiness_high_threshold: float
    lexical_diversity_low_threshold: float
    cliche_phrases: tuple[str, ...]
    weights: dict[str, float]
    risk_thresholds: dict[str, float]


@dataclass(frozen=True)
class ReadabilityConfig:
    ideal_avg_sentence_words: int
    long_sentence_words: int
    german_b1_connectors: tuple[str, ...]


@dataclass(frozen=True)
class AppConfig:
    similarity: SimilarityConfig
    ai_detection: AIDetectionConfig
    readability: ReadabilityConfig


def load_config(config_path: Path) -> AppConfig:
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    sim = raw["similarity"]
    ai = raw["ai_detection"]
    rd = raw["readability"]

    return AppConfig(
        similarity=SimilarityConfig(
            ngram_size=int(sim["ngram_size"]),
            min_sentence_words=int(sim["min_sentence_words"]),
            high_risk_threshold=float(sim["high_risk_threshold"]),
            medium_risk_threshold=float(sim["medium_risk_threshold"]),
            passage_match_threshold=float(sim["passage_match_threshold"]),
            stop_words=frozenset(w.lower() for w in sim["stop_words"]),
        ),
        ai_detection=AIDetectionConfig(
            min_sentences_for_scoring=int(ai["min_sentences_for_scoring"]),
            burstiness_low_threshold=float(ai["burstiness_low_threshold"]),
            burstiness_high_threshold=float(ai["burstiness_high_threshold"]),
            lexical_diversity_low_threshold=float(ai["lexical_diversity_low_threshold"]),
            cliche_phrases=tuple(p.lower() for p in ai["cliche_phrases"]),
            weights={k: float(v) for k, v in ai["weights"].items()},
            risk_thresholds={k: float(v) for k, v in ai["risk_thresholds"].items()},
        ),
        readability=ReadabilityConfig(
            ideal_avg_sentence_words=int(rd["ideal_avg_sentence_words"]),
            long_sentence_words=int(rd["long_sentence_words"]),
            german_b1_connectors=tuple(c.lower() for c in rd["german_b1_connectors"]),
        ),
    )
