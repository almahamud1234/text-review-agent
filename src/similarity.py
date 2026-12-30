from collections import Counter
from dataclasses import dataclass
import math
from typing import Sequence

from .config import SimilarityConfig
from .extractor import ExtractedDocument, tokenize_words


@dataclass(frozen=True)
class PassageMatch:
    source: str
    submitted_sentence: str
    reference_excerpt: str
    score: float
    shared_ngrams: tuple[str, ...]


@dataclass(frozen=True)
class SourceSimilarity:
    source: str
    cosine_score: float
    ngram_overlap_ratio: float
    combined_score: float
    matched_passages: tuple[PassageMatch, ...]


@dataclass(frozen=True)
class SimilarityReport:
    overall_score: float
    risk_level: str
    sources: tuple[SourceSimilarity, ...]


def build_ngrams(tokens: Sequence[str], n: int) -> set[tuple[str, ...]]:
    if n <= 0 or len(tokens) < n:
        return set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def _tfidf_vector(tokens: Sequence[str], idf: dict[str, float]) -> dict[str, float]:
    if not tokens:
        return {}
    counts = Counter(tokens)
    total = float(len(tokens))
    return {
        term: (count / total) * idf.get(term, 1.0)
        for term, count in counts.items()
    }


def cosine_similarity(vec_a: dict[str, float], vec_b: dict[str, float]) -> float:
    if not vec_a or not vec_b:
        return 0.0
    common_keys = set(vec_a.keys()) & set(vec_b.keys())
    dot = sum(vec_a[k] * vec_b[k] for k in common_keys)
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / (norm_a * norm_b)))


def _compute_idf(docs_tokens: Sequence[Sequence[str]]) -> dict[str, float]:
    doc_count = len(docs_tokens)
    if doc_count == 0:
        return {}
    df: Counter[str] = Counter()
    for tokens in docs_tokens:
        for term in set(tokens):
            df[term] += 1
    return {
        term: math.log((1.0 + doc_count) / (1.0 + freq)) + 1.0
        for term, freq in df.items()
    }


def _find_matched_passages(
    target: ExtractedDocument,
    ref: ExtractedDocument,
    cfg: SimilarityConfig,
) -> tuple[PassageMatch, ...]:
    ref_ngrams = build_ngrams(ref.tokens, cfg.ngram_size)
    matches: list[PassageMatch] = []

    for sent in target.sentences:
        sent_tokens = tokenize_words(sent, stop_words=cfg.stop_words)
        if len(sent_tokens) < cfg.min_sentence_words:
            continue

        sent_ngrams = build_ngrams(sent_tokens, cfg.ngram_size)
        shared = sorted(sent_ngrams & ref_ngrams)
        ngram_hit = (len(shared) / len(sent_ngrams)) if sent_ngrams else 0.0

        # Best overlapping sentence in reference for readable context
        best_ref_sent = ref.sentences[0] if ref.sentences else ref.normalized_text[:180]
        best_overlap = 0.0
        sent_set = set(sent_tokens)
        for r_sent in ref.sentences:
            r_tokens = set(tokenize_words(r_sent, stop_words=cfg.stop_words))
            if not r_tokens or not sent_set:
                continue
            jaccard = len(sent_set & r_tokens) / len(sent_set | r_tokens)
            if jaccard > best_overlap:
                best_overlap = jaccard
                best_ref_sent = r_sent

        score = round(max(ngram_hit, best_overlap), 4)
        if score >= cfg.passage_match_threshold:
            matches.append(
                PassageMatch(
                    source=ref.source,
                    submitted_sentence=sent,
                    reference_excerpt=best_ref_sent[:220],
                    score=score,
                    shared_ngrams=tuple(" ".join(g) for g in shared[:5]),
                )
            )

    matches.sort(key=lambda m: m.score, reverse=True)
    return tuple(matches)


def analyze_similarity(
    target: ExtractedDocument,
    references: Sequence[ExtractedDocument],
    cfg: SimilarityConfig,
) -> SimilarityReport:
    if not references:
        return SimilarityReport(overall_score=0.0, risk_level="LOW", sources=())

    corpus_tokens = [target.tokens] + [r.tokens for r in references]
    idf = _compute_idf(corpus_tokens)
    target_vec = _tfidf_vector(target.tokens, idf)
    target_ngrams = build_ngrams(target.tokens, cfg.ngram_size)

    source_results: list[SourceSimilarity] = []
    for ref in references:
        ref_vec = _tfidf_vector(ref.tokens, idf)
        cos_score = cosine_similarity(target_vec, ref_vec)

        ref_ngrams = build_ngrams(ref.tokens, cfg.ngram_size)
        ngram_ratio = (
            len(target_ngrams & ref_ngrams) / len(target_ngrams)
            if target_ngrams
            else 0.0
        )

        combined = round(0.55 * cos_score + 0.45 * ngram_ratio, 4)
        passages = _find_matched_passages(target, ref, cfg)

        source_results.append(
            SourceSimilarity(
                source=ref.source,
                cosine_score=round(cos_score, 4),
                ngram_overlap_ratio=round(ngram_ratio, 4),
                combined_score=combined,
                matched_passages=passages,
            )
        )

    source_results.sort(key=lambda s: s.combined_score, reverse=True)
    overall = round(max(s.combined_score for s in source_results), 4)

    if overall >= cfg.high_risk_threshold:
        risk = "HIGH"
    elif overall >= cfg.medium_risk_threshold:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    return SimilarityReport(
        overall_score=overall,
        risk_level=risk,
        sources=tuple(source_results),
    )
