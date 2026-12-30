import argparse
from pathlib import Path
import sys

from .ai_detector import detect_ai_likeness
from .config import load_config
from .extractor import extract_document
from .feedback import generate_feedback
from .reporter import render_json, render_markdown
from .similarity import analyze_similarity


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="text-review-agent",
        description="Local similarity, AI-likeness signal, and readability/B1 feedback tool.",
    )
    parser.add_argument("--input", required=True, help="Path to target .txt, .md, or .pdf file")
    parser.add_argument(
        "--refs",
        nargs="*",
        default=[],
        help="Optional reference files or directories for local similarity check",
    )
    parser.add_argument(
        "--mode",
        choices=["all", "similarity", "ai", "feedback"],
        default="all",
        help="Analysis mode to run (default: all)",
    )
    parser.add_argument(
        "--output",
        default="",
        help="Optional file path to save the report",
    )
    parser.add_argument(
        "--format",
        choices=["md", "json"],
        default="md",
        help="Output format (default: md)",
    )
    parser.add_argument(
        "--config",
        default=str(Path(__file__).resolve().parent.parent / "config" / "rules.json"),
        help="Path to rules JSON config",
    )
    return parser


def _collect_reference_files(ref_args: list[str]) -> list[Path]:
    files: list[Path] = []
    allowed_exts = {".txt", ".md", ".pdf", ".rst"}
    for raw in ref_args:
        p = Path(raw)
        if p.is_dir():
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.suffix.lower() in allowed_exts:
                    files.append(child)
        elif p.is_file():
            files.append(p)
    return files


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cfg = load_config(Path(args.config))

    target_doc = extract_document(Path(args.input), stop_words=cfg.similarity.stop_words)

    sim_report = None
    if args.mode in {"all", "similarity"}:
        ref_paths = _collect_reference_files(args.refs)
        ref_docs = [
            extract_document(rp, stop_words=cfg.similarity.stop_words)
            for rp in ref_paths
        ]
        sim_report = analyze_similarity(target_doc, ref_docs, cfg.similarity)

    ai_report = None
    if args.mode in {"all", "ai"}:
        ai_report = detect_ai_likeness(target_doc, cfg.ai_detection)

    fb_report = None
    if args.mode in {"all", "feedback"}:
        fb_report = generate_feedback(target_doc, cfg.readability)

    rendered = (
        render_json(target_doc.source, sim_report, ai_report, fb_report)
        if args.format == "json"
        else render_markdown(target_doc.source, sim_report, ai_report, fb_report)
    )
    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
    sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
