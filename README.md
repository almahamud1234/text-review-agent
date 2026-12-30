# Text Review Agent & Local Utility Toolkit

A local-first Python toolkit for reviewing texts, checking local document/PDF similarity, spotting AI-likeness signals, analyzing multi-language and German B1 writing style, and running everyday CLI helpers—without sending your files to external APIs.

## Core Features

### 1. Text Review Agent (`src/`, `config/`, `tests/`)
- **Local Similarity Check (`src/similarity.py`):** Compares `.txt`, `.md`, and `.pdf` files against local reference documents using cosine similarity, n-gram overlap, and matched sentence excerpts.
- **AI-Likeness Signal Check (`src/ai_detector.py`):** Evaluates sentence-length burstiness, lexical diversity, and configurable formulaic phrases from `config/rules.json`.
- **Multi-Language & German B1 Feedback (`src/feedback.py`):** Detects 13 language profiles (`bengali`, `english`, `german`, `mixed_de_en`, `french`, `spanish`, `italian`, `portuguese`, `dutch`, `turkish`, `russian`, `arabic`, `hindi`), calculates percentage breakdowns (`language_scores`), checks B1 connectors (`weil`, `obwohl`, `dass`, `damit`, `wenn`, `deshalb`, `trotzdem`, `danach`), and flags long sentences.
- **Markdown & JSON Reports (`src/reporter.py`, `src/cli.py`):** Outputs readable Markdown or structured JSON to stdout or via `--output`.

### 2. Local Utility Toolkit (`toolkit/`)
- **B1 Coach (`toolkit/tools/b1_coach.py`):** Checks verb-end vs. Position-2 connectors and sentence lengths.
- **Document Q&A (`toolkit/tools/doc_qa.py`):** Searches matching passages across local `.txt`, `.md`, or `.pdf` files.
- **CV Matcher (`toolkit/tools/cv_match.py`):** Compares CV keywords against a job description to list matched and missing terms.
- **Log Sanitizer (`toolkit/tools/log_sanitizer.py`):** Redacts IPv4 addresses, emails, and secrets (`api_key`, `token`, `password`, `secret`).

## Repository Structure

text-review-agent/
├── config/
│   └── rules.json
├── samples/
│   ├── draft.txt
│   └── ref_notes.txt
├── src/
│   ├── __init__.py
│   ├── cli.py
│   ├── config.py
│   ├── extractor.py
│   ├── similarity.py
│   ├── ai_detector.py
│   ├── feedback.py
│   └── reporter.py
├── tests/
│   └── test_agent.py
└── toolkit/
    ├── cli.py
    ├── tools/
    │   ├── __init__.py
    │   ├── b1_coach.py
    │   ├── doc_qa.py
    │   ├── cv_match.py
    │   └── log_sanitizer.py
    └── tests/
        └── test_toolkit.py

## Setup & Usage

python3 -m venv .venv
.venv/bin/pip install --upgrade pip pypdf

.venv/bin/python -m unittest discover -s tests -v
PYTHONPATH=toolkit .venv/bin/python -m unittest discover -s toolkit/tests -v

PYTHONPATH=. .venv/bin/python -m src.cli --target samples/draft.txt --refs samples/ref_notes.txt --format md
PYTHONPATH=toolkit .venv/bin/python toolkit/cli.py b1 --input samples/draft.txt

## Limitations

- Similarity and AI-likeness scores are heuristic review aids, not definitive proof or external academic/web plagiarism checks.
