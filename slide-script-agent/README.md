# Slide & Speaker Script Agent

A **local-first Python CLI** that turns long notes, drafts, or PDFs into a clean **presentation slide outline**, a natural **spoken English speaker script**, and a **plain-English technical glossary**—without sending files to external APIs.

## Who This Helps

- **Students & Presenters:** Turn dense notes or papers into clear slide points and spoken talking cues instead of reading walls of text.
- **Technical Teams:** Automatically surface jargon and acronyms (`Latency`, `Throughput`, `Reinforcement Learning`, etc.) with simple one-line explanations for mixed audiences.

## How It Works

1. **Document Reader (`src/pipeline.py`):** Reads `.txt`, `.md`, or `.pdf` (via `pypdf`) and groups content into logical sections.
2. **Slide Outliner & Spoken Script (`src/pipeline.py`):** Extracts key sentences per slide and shapes them into conversational English talking points.
3. **Glossary Builder (`src/glossary.py`):** Scans text for technical terms and appends clear definitions.
4. **Markdown Exporter (`src/cli.py`):** Prints the deck to stdout or writes it to `--output`.

## Usage

```bash
PYTHONPATH=. python3 -m src.cli --input samples/paper_sample.txt
PYTHONPATH=. python3 -m src.cli --input samples/paper_sample.txt --max-points 2 --output deck.md
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

## Limitations

- Uses rule-based section splitting, sentence selection, and a built-in glossary rather than an external LLM.
