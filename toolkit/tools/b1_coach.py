import re

VERB_END = ("weil", "obwohl", "dass", "damit", "wenn")
POS2 = ("deshalb", "trotzdem", "danach")


def check_b1_text(text: str) -> dict:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", text.strip()) if s.strip()]
    words = re.findall(r"[\wÄÖÜäöüß]+", text.lower())
    used_end = [c for c in VERB_END if c in words]
    used_pos2 = [c for c in POS2 if c in words]
    long_sents = [s for s in sentences if len(s.split()) > 20]

    tips = []
    if used_end:
        tips.append("Nebensatz connectors (" + ", ".join(used_end) + "): keep the conjugated verb at the end.")
    if used_pos2:
        tips.append("Position-2 connectors (" + ", ".join(used_pos2) + "): put the verb right after the connector.")
    if long_sents:
        tips.append(f"{len(long_sents)} sentence(s) over 20 words; consider splitting for clarity.")
    if not tips:
        tips.append("Clear structure. Try adding a B1 connector like weil, obwohl, or deshalb.")

    return {
        "sentences": len(sentences),
        "words": len(words),
        "verb_end_connectors": used_end,
        "pos2_connectors": used_pos2,
        "tips": tips,
    }
