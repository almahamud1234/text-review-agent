import re

STOP_WORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "you", "your",
    "have", "will", "not", "but", "our", "all", "can", "into", "more", "about",
}


def extract_keywords(text: str) -> set[str]:
    tokens = re.findall(r"[a-zA-Z0-9+#.-]{2,}", text.lower())
    return {t.strip(".") for t in tokens if t not in STOP_WORDS and len(t) > 2}


def compare_cv_to_jd(cv_text: str, jd_text: str) -> dict:
    cv_set = extract_keywords(cv_text)
    jd_set = extract_keywords(jd_text)
    matched = sorted(cv_set & jd_set)
    missing = sorted(jd_set - cv_set)
    score = round((len(matched) / len(jd_set)) * 100, 1) if jd_set else 0.0
    return {
        "match_percent": score,
        "matched_count": len(matched),
        "missing_count": len(missing),
        "matched": matched[:20],
        "missing": missing[:20],
    }
