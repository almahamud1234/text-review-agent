# Text Review Agent, Local Utility Toolkit & Slide Script Agent

A **local-first, privacy-respecting Python suite** for reviewing documents, analyzing multi-language and German **B1** writing, running everyday CLI utilities, and turning dense papers or notes into presentation slide outlines, spoken English speaker scripts, and plain-English technical glossaries—all on your own machine without sending files to external APIs.

---

## Why This Repository Exists (For Everyone)

Whether you are drafting a report, studying for a **German B1** exam, preparing a university presentation from a long PDF, tailoring a CV, or sanitizing logs before sharing them, it helps to have simple tools you can actually trust and inspect.

This repository brings three practical, focused tools together under one roof:

1. **Text Review Agent (`src/`, `config/`, `tests/`)** — Reads `.txt`, `.md`, or `.pdf` files, compares them against reference notes (`--refs`), flags AI-style phrasing heuristics, detects **13 language profiles** (including mixed German/English), calculates per-language percentage breakdowns (`language_scores`), and produces readable **Markdown** or **JSON** reports.
2. **Local Utility Toolkit (`toolkit/`)** — Four single-purpose CLI helpers for daily tasks: German B1 connector checks (`b1`), local document passage search (`qa`), CV vs. job description comparison (`cv`), and log/config secret redaction (`sanitize`).
3. **Slide & Speaker Script Agent (`slide-script-agent/`)** — Turns notes, drafts, or PDFs into concise presentation slide outlines, natural spoken English speaker scripts with varied transitions (`And`, `More importantly`, `As a result`), and a plain-English technical glossary.

---

## How It Works Under the Hood (Engineering Overview)

Everything runs locally in Python (plus `pypdf` when extracting text from PDFs). There are no background services, hidden network calls, or external LLM dependencies.

### 1. Core Review Pipeline (`src/cli.py`)

1. **Extraction & Normalization (`src/extractor.py`)** — Reads `.txt`, `.md`, or `.pdf` files, normalizes whitespace, splits sentences (`.`, `!`, `?`, `।`), and tokenizes words while preserving Unicode scripts and German umlauts (`ä`, `ö`, `ü`, `ß`).
2. **Reference Similarity (`src/similarity.py`)** — Compares the target text against `--refs` using **TF-IDF cosine similarity**, **n-gram overlap**, and matched sentence excerpts.
3. **AI-Likeness Heuristics (`src/ai_detector.py`)** — Evaluates **sentence-length burstiness**, **lexical diversity**, and configurable formulaic phrases from `config/rules.json`.
4. **Multi-Language Detection & B1 Feedback (`src/feedback.py`)** — Identifies **13 language profiles** offline, computes `language_scores`, flags `mixed_de_en` when German and English both show strong balanced signals, inspects German B1 connectors (`weil`, `obwohl`, `dass`, `damit`, `wenn`, `deshalb`, `trotzdem`, `danach`), and highlights long sentences or repeated openers.
5. **Report Rendering (`src/reporter.py`)** — Outputs **Markdown** (`--format md`) or **JSON** (`--format json`) to stdout or `--output`.

### 2. Local Utility Toolkit (`toolkit/`)

- **`b1` (`toolkit/tools/b1_coach.py`)** — Separates verb-end (*Nebensatz*) connectors from Position-2 connectors, counts sentences/words, and flags long sentences.
- **`qa` (`toolkit/tools/doc_qa.py`)** — Searches local `.txt`, `.md`, or `.pdf` files and ranks matching passages by query term overlap.
- **`cv` (`toolkit/tools/cv_match.py`)** — Compares CV keywords against a job description and outputs `match_percent`, `matched`, and `missing` terms.
- **`sanitize` (`toolkit/tools/log_sanitizer.py`)** — Redacts IPv4 addresses, email addresses, and secrets (`api_key`, `token`, `password`, `secret`) and reports redaction counts.

### 3. Slide & Speaker Script Agent (`slide-script-agent/`)

- **Section Parsing (`slide-script-agent/src/pipeline.py`)** — Splits `.txt`, `.md`, or `.pdf` documents into slide-sized sections.
- **Smart Bullet Splitting (`slide-script-agent/src/pipeline.py`)** — Breaks long sentences along clause boundaries (`while`, `whereas`, `which`, `that`, `where`, `;`, `—`) and word limits so slides stay crisp and scannable.
- **Spoken English Script (`slide-script-agent/src/pipeline.py`)** — Converts slide points into natural talking cues using varied transitions (`And`, `More importantly`, `As a result`, `On top of that`).
- **Technical Glossary (`slide-script-agent/src/glossary.py`)** — Scans for domain terms (such as `Reinforcement Learning`, `Latency`, `Throughput`, `Anomaly`, `Q-Learning`, `Telemetry`, `Kubernetes`, `Terraform`) and appends simple one-line explanations.

---

## Supported Languages (13 Profiles in Core Agent)

| # | Language / Profile | Code | Detection Logic |
|---|---|---|---|
| 1 | Bengali | `bengali` | Bengali Unicode range scaled to word-equivalent weight |
| 2 | Arabic | `arabic` | Arabic Unicode range scaled to word-equivalent weight |
| 3 | Hindi | `hindi` | Devanagari Unicode range scaled to word-equivalent weight |
| 4 | Russian | `russian` | Cyrillic script + common Russian marker words |
| 5 | German | `german` | German marker words, B1 connectors + umlauts (ä, ö, ü, ß) |
| 6 | English | `english` | Common English function words & connectors |
| 7 | Mixed German & English | `mixed_de_en` | Strong, balanced presence of both German and English markers |
| 8 | French | `french` | Common French articles, prepositions & connectors |
| 9 | Spanish | `spanish` | Common Spanish articles, prepositions & connectors |
| 10 | Italian | `italian` | Common Italian function words & connectors |
| 11 | Portuguese | `portuguese` | Common Portuguese function words & connectors |
| 12 | Dutch | `dutch` | Common Dutch function words & connectors |
| 13 | Turkish | `turkish` | Turkish marker words + special characters (ğ, ı, ş, ü, ö, ç) |

---

## Repository Structure

```text
text-review-agent/
├── config/rules.json              # Thresholds, stop words, AI signal weights, B1 connectors
├── samples/                       # Sample draft, reference notes, and German B1 text
├── src/                           # Core Text Review Agent (extractor, similarity, ai_detector, feedback, reporter, cli)
├── tests/test_agent.py            # Core pipeline unit tests
├── toolkit/                       # Utility Toolkit (b1, qa, cv, sanitize) and unit tests
└── slide-script-agent/            # Subproject: slide outlines, speaker scripts, glossary, samples, tests
```

---

## Setup & Usage

```bash
# Environment setup
python3 -m venv .venv
.venv/bin/pip install --upgrade pip pypdf

# 1. Core Text Review Agent
PYTHONPATH=. .venv/bin/python -m src.cli --input samples/draft.txt --refs samples/ref_notes.txt --format md
PYTHONPATH=. .venv/bin/python -m src.cli --input samples/b1_german.txt --mode feedback --format json --output b1_report.json

# 2. Local Utility Toolkit
PYTHONPATH=toolkit .venv/bin/python toolkit/cli.py b1 --input samples/b1_german.txt
PYTHONPATH=toolkit .venv/bin/python toolkit/cli.py qa --input samples/ref_notes.txt --query "similarity"
PYTHONPATH=toolkit .venv/bin/python toolkit/cli.py cv --cv my_cv.txt --jd job_description.txt
PYTHONPATH=toolkit .venv/bin/python toolkit/cli.py sanitize --input app.log --output safe.log

# 3. Slide & Speaker Script Agent
cd slide-script-agent && PYTHONPATH=. ../.venv/bin/python -m src.cli --input samples/paper_sample.txt
cd slide-script-agent && PYTHONPATH=. ../.venv/bin/python -m src.cli --input samples/long_sentence_test.txt --output deck.md

# Run All Unit Tests
.venv/bin/python -m unittest discover -s tests -v
PYTHONPATH=toolkit .venv/bin/python -m unittest discover -s toolkit/tests -v
(cd slide-script-agent && PYTHONPATH=. ../.venv/bin/python -m unittest discover -s tests -v)
```

---

## Honest Limitations & Design Notes

- **Heuristics, not absolute proof:** Similarity scores, AI-likeness signals, and bullet splitting are rule-based aids for self-review—they do not query external web indexes or replace human judgment.
- **Guided hints, not full syntax parsing:** German B1 checks highlight connectors and sentence length rather than parsing full grammatical trees.
- **Easy to customize:** Rules and thresholds for the core agent live in `config/rules.json`, and glossary entries live in `slide-script-agent/src/glossary.py`.

