from dataclasses import asdict
import json

from .ai_detector import AIDetectionReport
from .feedback import FeedbackReport
from .similarity import SimilarityReport


def render_markdown(
    target_source: str,
    similarity: SimilarityReport | None,
    ai_report: AIDetectionReport | None,
    feedback: FeedbackReport | None,
) -> str:
    lines: list[str] = [f"# Text Review Report: {target_source}", ""]

    if similarity is not None:
        lines.append("## 1. Local Similarity / Plagiarism Check")
        lines.append(f"- **Overall Risk:** {similarity.risk_level} ({similarity.overall_score:.2%})")
        if not similarity.sources:
            lines.append("- No reference documents provided.")
        else:
            for src in similarity.sources:
                lines.append(
                    f"- **{src.source}**: combined={src.combined_score:.2%} "
                    f"(cosine={src.cosine_score:.2%}, ngram={src.ngram_overlap_ratio:.2%})"
                )
                for m in src.matched_passages[:3]:
                    lines.append(f"  - Match ({m.score:.0%}): '{m.submitted_sentence}'")
        lines.append("")

    if ai_report is not None:
        lines.append("## 2. AI-Likeness Signal Check")
        lines.append(f"- **AI-Likeness Risk:** {ai_report.risk_level} (score={ai_report.risk_score:.2f})")
        lines.append(
            f"- **Metrics:** burstiness={ai_report.burstiness:.2f}, "
            f"lexical_diversity={ai_report.lexical_diversity:.2f}, "
            f"cliches={ai_report.cliche_count}"
        )
        for reason in ai_report.reasons:
            lines.append(f"  - {reason}")
        lines.append("")

    if feedback is not None:
        lines.append("## 3. Language, Readability & B1 Feedback")
        lines.append(f"- **Detected Language:** {feedback.detected_language}")
        lines.append(f"- **Average Sentence Length:** {feedback.avg_sentence_length} words")
        if feedback.b1_connectors_used:
            lines.append("- **B1 Connectors Used:** " + ", ".join(feedback.b1_connectors_used))
        for tip in feedback.suggestions:
            lines.append(f"  - {tip}")
        for hint in feedback.rewrite_hints:
            lines.append(f"  - Rewrite hint: {hint}")
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def render_json(
    target_source: str,
    similarity: SimilarityReport | None,
    ai_report: AIDetectionReport | None,
    feedback: FeedbackReport | None,
) -> str:
    payload = {
        "target": target_source,
        "similarity": asdict(similarity) if similarity is not None else None,
        "ai_detection": asdict(ai_report) if ai_report is not None else None,
        "feedback": asdict(feedback) if feedback is not None else None,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
