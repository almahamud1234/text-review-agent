# Text Review Agent

Local-first Python CLI for checking local document/PDF similarity, AI-likeness signals, and readability/German B1 writing feedback.

## Features
- **Local Similarity Check (`src/similarity.py`)**: N-gram overlap, TF-IDF cosine similarity, and matched sentence excerpts against local `.txt`, `.md`, or `.pdf` references.
- **AI-Likeness Signal Check (`src/ai_detector.py`)**: Measures sentence-length burstiness, lexical diversity, and configurable formulaic phrases (`config/rules.json`).
- **Language, Readability & German B1 Feedback (`src/feedback.py`)**: Detects language (`german`, `english`, `other`), flags long sentences, detects German B1 connectors (`weil`, `obwohl`, `dass`, `deshalb`, `trotzdem`, `damit`, `wenn`), and provides structural rewrite hints.
- **Markdown & JSON Reports (`src/reporter.py`, `src/cli.py`)**: Prints to stdout and optionally writes to a file via `--output`.

## Limitations
- Local similarity compares against files you provide, not Turnitin or the full paid academic/web index.
- AI-likeness scoring is an indicative signal, not a certainty score.

## Usage

```bash
cd ~/Desktop/text-review-agent
.venv/bin/python -m unittest discover -s tests -v
PYTHONPATH=. .venv/bin/python -m src.cli --input samples/draft.txt --refs samples/ref_notes.txt --output report.md
```
