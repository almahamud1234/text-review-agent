# Text Review Agent, Local Utility Toolkit & Slide Script Agent

A **local-first, privacy-respecting Python suite** for reviewing documents, analyzing multi-language and German **B1** writing, running everyday CLI utilities, and turning dense papers or notes into presentation slide outlines, spoken English speaker scripts, and plain-English technical glossaries—all locally on your machine.

---

## Why This Project Matters (Technical & Non-Technical)

- **For Everyday & Academic Use:** Turn long PDFs or notes into short slide bullets, conversational speaker scripts, and clear technical terms without uploading files externally.
- **For German B1 & Language Work:** Detect **13 language profiles** (including mixed German and English), view per-language percentage breakdowns, and spot German B1 connectors or long sentences.
- **For Practical Workflows:** Compare CVs against job descriptions, search local notes, and sanitize secrets or IPs from logs before sharing.

---

## Architecture & Modules

- **Core Review Agent (`src/`, `config/rules.json`):** Extracts text from `.txt`, `.md`, or `.pdf`, checks similarity against `--refs`, evaluates AI-likeness heuristics, detects 13 language profiles + B1 cues, and outputs **Markdown** or **JSON**.
- **Utility Toolkit (`toolkit/`):** Provides four focused subcommands—`b1`, `qa`, `cv`, and `sanitize`.
- **Slide Script Agent (`slide-script-agent/`):** Splits documents into slide sections, breaks long sentences into concise bullets, generates spoken English scripts with varied transitions (`And`, `More importantly`, `As a result`), and builds a technical glossary.

---

## Supported Languages (13 Profiles)

1. Bengali (`bengali`)
2. Arabic (`arabic`)
3. Hindi (`hindi`)
4. Russian (`russian`)
5. German (`german`)
6. English (`english`)
7. Mixed German & English (`mixed_de_en`)
8. French (`french`)
9. Spanish (`spanish`)
10. Italian (`italian`)
11. Portuguese (`portuguese`)
12. Dutch (`dutch`)
13. Turkish (`turkish`)

---

## Setup & Run

```bash
python3 -m venv .venv
.venv/bin/pip install --upgrade pip pypdf

PYTHONPATH=. .venv/bin/python -m src.cli --input samples/draft.txt --refs samples/ref_notes.txt --format md
PYTHONPATH=toolkit .venv/bin/python toolkit/cli.py b1 --input samples/b1_german.txt
cd slide-script-agent && PYTHONPATH=. ../.venv/bin/python -m src.cli --input samples/paper_sample.txt
```

---

## Honest Limitations

- Similarity, AI-likeness heuristics, B1 hints, and rule-based slide/bullet splitting assist self-review and drafting—they do not search external web indexes or replace careful human review.
