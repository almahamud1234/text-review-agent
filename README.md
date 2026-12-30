# Text Review Agent & Local Utility Toolkit

A **local-first, privacy-respecting Python toolkit** for reviewing texts, checking local document similarity, spotting AI-like phrasing signals, analyzing multi-language and German **B1** writing style, and running everyday CLI helpers—all on your own machine without sending files to external services.

---

## Why This Project Exists (For Both Technical and Non-Technical Readers)

When you write a draft, prepare for a **German B1** exam, review technical notes, or clean up logs and resumes before sharing them, small issues easily slip through: two passages may overlap too closely, sentences may run too long, a German subordinating clause (`weil`, `obwohl`) may need attention, or a log file may contain an IP address, email, or secret token.

Instead of scattering one-off scripts or relying on external cloud tools, this project keeps everything in one clear, maintainable local repository:

1. **Text Review Agent (`src/`, `config/`, `tests/`)** — Reads `.txt`, `.md`, or `.pdf` files, compares them against local reference files (`--refs`), flags AI-likeness heuristics, detects **13 language profiles** (including `mixed_de_en`), calculates per-language percentage breakdowns (`language_scores`), and renders readable **Markdown** or structured **JSON** reports.
2. **Local Utility Toolkit (`toolkit/`)** — Four focused command-line helpers for daily workflows: German B1 connector and sentence-length checks (`b1`), passage search across local documents (`qa`), CV vs. job description keyword comparison (`cv`), and log/config redaction (`sanitize`).

---

## How It Works Under the Hood (Engineering Overview)

The system runs locally in Python (with `pypdf` for PDF extraction) using deterministic heuristics and configuration values from `config/rules.json`—no external API calls or background services.

### Core Review Pipeline (`src/cli.py`)

1. **Extraction & Normalization (`src/extractor.py`)** — Extracts text from `.txt`, `.md`, or `.pdf` files, normalizes whitespace, splits sentences (`.`, `!`, `?`, `।`), and tokenizes words while keeping Unicode scripts and German umlauts (`ä`, `ö`, `ü`, `ß`).
2. **Reference Similarity (`src/similarity.py`)** — Compares the target text against `--refs` files via **TF-IDF cosine similarity**, **n-gram overlap**, and matched sentence excerpts.
3. **AI-Likeness Heuristics (`src/ai_detector.py`)** — Evaluates **sentence-length burstiness**, **lexical diversity**, and configurable formulaic phrases defined in `config/rules.json`.
4. **Multi-Language Detection & B1 Feedback (`src/feedback.py`)** — Detects **13 language profiles** locally, computes `language_scores`, identifies `mixed_de_en` when German and English both have strong balanced signals, checks German B1 connectors (`weil`, `obwohl`, `dass`, `damit`, `wenn`, `deshalb`, `trotzdem`, `danach`), and flags long sentences or repeated openers.
5. **Report Rendering (`src/reporter.py`)** — Produces **Markdown** (`--format md`) or **JSON** (`--format json`) output to stdout or `--output`.

### Local Utility Toolkit (`toolkit/`)

- **`b1` (`toolkit/tools/b1_coach.py`)** — Separates verb-end (*Nebensatz*) connectors from Position-2 connectors, counts sentences/words, and highlights long sentences.
- **`qa` (`toolkit/tools/doc_qa.py`)** — Searches local `.txt`, `.md`, or `.pdf` files and ranks matching passages by query term overlap.
- **`cv` (`toolkit/tools/cv_match.py`)** — Compares CV keywords against a job description and outputs `match_percent`, `matched`, and `missing` terms.
- **`sanitize` (`toolkit/tools/log_sanitizer.py`)** — Redacts IPv4 addresses, email addresses, and secrets (`api_key`, `token`, `password`, `secret`) and reports redaction counts.

---

## Supported Languages (13 Profiles)

`src/feedback.py` detects **13 language profiles** offline using Unicode script blocks, function/connector words, and character patterns:

| # | Language / Profile | Code | Detection Logic |
|---|---|---|---|
| 1 | Bengali | `bengali` | Bengali Unicode range (`\\u0980-\\u09FF`) scaled to word-equivalent weight |
| 2 | Arabic | `arabic` | Arabic Unicode range (`\\u0600-\\u06FF`) scaled to word-equivalent weight |
| 3 | Hindi | `hindi` | Devanagari Unicode range (`\\u0900-\\u097F`) scaled to word-equivalent weight |
| 4 | Russian | `russian` | Cyrillic script (`\\u0400-\\u04FF`) + common Russian marker words |
| 5 | German | `german` | German marker words, B1 connectors + umlauts (`ä`, `ö`, `ü`, `ß`) |
| 6 | English | `english` | Common English function words & connectors |
| 7 | Mixed German & English | `mixed_de_en` | Strong, balanced presence of both German and English markers |
| 8 | French | `french` | Common French articles, prepositions & connectors |
| 9 | Spanish | `spanish` | Common Spanish articles, prepositions & connectors |
| 10 | Italian | `italian` | Common Italian function words & connectors |
| 11 | Portuguese | `portuguese` | Common Portuguese function words & connectors |
| 12 | Dutch | `dutch` | Common Dutch function words & connectors |
| 13 | Turkish | `turkish` | Turkish marker words + special characters (`ğ`, `ı`, `ş`, `ü`, `ö`, `ç`) |

Unmatched non-empty token sets report `other`; empty/non-tokenizable inputs report `unknown`.

---

## Setup & Usage

```bash
python3 -m venv .venv
.venv/bin/pip install --upgrade pip pypdf

# Core Text Review Agent
PYTHONPATH=. .venv/bin/python -m src.cli --input samples/draft.txt --refs samples/ref_notes.txt --format md
PYTHONPATH=. .venv/bin/python -m src.cli --input samples/b1_german.txt --mode feedback --format json --output b1_report.json

# Utility Toolkit
PYTHONPATH=toolkit .venv/bin/python toolkit/cli.py b1 --input samples/b1_german.txt
PYTHONPATH=toolkit .venv/bin/python toolkit/cli.py qa --input samples/ref_notes.txt --query "similarity"
PYTHONPATH=toolkit .venv/bin/python toolkit/cli.py cv --cv my_cv.txt --jd job_description.txt
PYTHONPATH=toolkit .venv/bin/python toolkit/cli.py sanitize --input app.log --output safe.log

# Unit Tests
.venv/bin/python -m unittest discover -s tests -v
PYTHONPATH=toolkit .venv/bin/python -m unittest discover -s toolkit/tests -v
```

---

## Limitations & Design Notes

- **Heuristics, not proof:** Similarity scores and AI-likeness signals are review aids—they do not search the web or academic databases and do not prove authorship.
- **Guided hints, not full syntax parsing:** German B1 checks highlight connectors and sentence length rather than parsing full grammatical trees.
- **Configurable behavior:** Tune thresholds, stop words, clichés, and B1 connectors in `config/rules.json`.
