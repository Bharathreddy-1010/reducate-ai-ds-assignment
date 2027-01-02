# One-Page Note — Tools Used, Time Spent & Week-One Plan

**Role:** AI & Data Science Intern (Reducate.ai | Planto.ai)  
**Project:** On-Device AICTE AI & DS Curriculum Assistant & 25-University Readiness Ranking  
**Date:** 2 January 2027

---

## 1. Tools Used (Honest AI Tool Disclosure)

| Category | Tool | Where & How Used |
|---|---|---|
| **Local AI Runtime (App)** | Ollama (`qwen2.5:3b`, `nomic-embed-text`) | 100% local, offline inference and embeddings inside the app. **Zero paid or cloud APIs run when answering questions.** |
| **Core Python Stack** | Python 3.13 (`pypdf`, `numpy`, `requests`, `streamlit`, `openpyxl`) | Layout-aware PDF extraction and labeled tables, pure-Python BM25 + cosine RRF search over `.npz`, direct HTTP calls to `localhost:11434`, offline Streamlit UI, and cached-value Excel generation. |
| **Evaluation & Verification** | `run_eval.py`, `score_eval.py`, macOS `ps`, Ollama `/api/ps`, `streamlit.testing.v1.AppTest` | Repeatable 25-question benchmarking, Python + unified Metal RAM logging, live citation verification audits, and automated UI state checks. |
| **AI Coding & Research Assistant** | Antigravity (Gemini) | Used as a pair-programming and research accelerator: helped scaffold and refactor the small, commented Python modules, debug Streamlit styling, run parallel public-web searches for the 25 universities (followed by programmatic HTTP URL audits), build the `openpyxl` workbook and XML cached-value post-processor, and polish documentation. **All engineering tradeoffs, local M1 tests, prompt-leak catches (e.g., removing the literal `Page 15` prompt example), strict PDF line-by-line grading, and final deliverable reviews were owned and verified directly by me — I can walk through every file and design choice live on a call.** |

---

## 2. Time Spent

| Phase | Time Spent | Key Output |
|---|---|---|
| Setup & local M1 environment | ~0.5 hrs | Ollama, `qwen2.5:3b` + `nomic-embed-text`, `.venv` |
| Part A — Initial build & offline UI | ~1.5 hrs | Working local RAG baseline + clean light-theme Streamlit UI |
| Part B — 25-Q benchmark & baseline ablations | ~1.25 hrs | `eval_questions.csv`, honest baseline evaluation |
| Part C — 25-university research, URL audit & workbook | ~1.25 hrs | 427 live evidence rows, 416 canonical URLs, `university_scoring.xlsx`, `methodology.md` |
| Part D — Initial docs & submission prep | ~0.5 hrs | First-pass README, note, and repo setup |
| **Upgrade iteration (v1 → v2)** | **~2.0 hrs** | Layout + labeled tables, hybrid BM25 + vector RRF, `NUM_CTX=6144`, live Citation Verifier (`40.0% → 92.0%`, `20/20` verified), simplified 1-sheet `university_scoring.xlsx` (2 charts, 38 cached formulas), `universities_simple.csv`, Buyer-Fit formula |
| **Total** | **~7 hrs** | Complete, verified Parts A–C + docs & call prep *(~5 hrs initial + ~2 hrs focused iteration)* |

---

## 3. What I Would Build in Week One With You

I studied **Coding Pro** (`codingpro.online` — AI labs, virtual exams, AI interviews, and AI-enabled campus workflows for universities) and **Planto.ai** (`planto.ai` — Planto OS and the on-device Vani voice agent for enterprises). With table extraction, hybrid BM25 + vector RRF, and live citation verification already working at **92% (23/25)** on an 8 GB laptop, I would spend week one closing the last mile and turning this prototype into a shippable pilot:

1. **Days 1–2 — Close the final 2 eval gaps & harden edge cases:**
   Add a post-processing strip for trailing text after `Not found in the document.` (Q21/Q24), merge wrapped table-cell continuations for faculty names (Q15 `Nandakumar`), add a summary-vs-header cross-check flag so source-PDF typos like AICTE Page 17 (`55` vs `54` in Q3) are surfaced cleanly instead of silently picked, and benchmark a lightweight checklist prompt / optional 7B tier for multi-condition policy rules (Q12).
2. **Days 3–4 — Package as a Coding Pro campus multi-PDF pilot:**
   Add a multi-document uploader (academic handbook, exam regulations, internship guidelines, course syllabus) with document-scoped index files and our live `verify_citations()` badge so university leadership and students can query campus policies offline with **zero student data leaving campus** and clear audit trails on every answer.
3. **Days 5–6 — Turn eval + buyer ranking into reusable Planto.ai / Coding Pro loops:**
   Promote `run_eval.py` + `score_eval.py` into a regression gate for **Planto OS / Vani** or **Coding Pro** prompt/model updates (tracking accuracy, hallucination rate, citation verification, latency, and RAM per commit), and kick off structured outreach sequencing using **`university_scoring.xlsx`** / **`universities_simple.csv`** — starting with the **9 Tier 1 Strong Partner Fit** campuses rather than pitching elite self-builders first.

*Operating principle:* Report failures honestly and keep every experiment reproducible — measuring real runs caught both silent 4096-token truncation and a literal prompt-example leak before shipping.
