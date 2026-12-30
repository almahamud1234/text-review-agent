import argparse
from pathlib import Path
from .glossary import extract_glossary
from .pipeline import build_speaker_script, extract_bullets, read_document, split_sections

def render_markdown(input_path: Path, max_points: int = 3) -> str:
    text = read_document(input_path)
    sections = split_sections(text)
    gloss = extract_glossary(text)
    out = [f"# Presentation Deck: {input_path.stem}", ""]
    for idx, (title, body) in enumerate(sections, start=1):
        bullets = extract_bullets(body, max_points=max_points)
        script = build_speaker_script(title, bullets)
        out.append(f"## Slide {idx}: {title}")
        for b in bullets:
            out.append(f"- {b}")
        out.append("")
        out.append(f"> **Speaker Script:** {script}")
        out.append("")
    if gloss:
        out.append("## Technical Glossary")
        for term, meaning in gloss:
            out.append(f"- **{term.title()}**: {meaning}")
    return "\n".join(out)

def main() -> None:
    parser = argparse.ArgumentParser(description="Generate slide outlines, speaker scripts, and glossaries locally.")
    parser.add_argument("--input", required=True, type=Path, help="Path to .pdf, .txt, or .md file")
    parser.add_argument("--output", type=Path, help="Optional path to save Markdown deck")
    parser.add_argument("--max-points", type=int, default=3, help="Max bullets per slide")
    args = parser.parse_args()
    md = render_markdown(args.input, max_points=args.max_points)
    if args.output:
        args.output.write_text(md + "\n", encoding="utf-8")
        print(f"Saved presentation deck to {args.output}")
    else:
        print(md)

if __name__ == "__main__":
    main()
