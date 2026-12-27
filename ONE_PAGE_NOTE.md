# One-Page Note — Tools Used, Time Spent & Week-One Plan

**Role:** AI and Data Science Intern (Reducate.ai | Planto.ai)  
**Project:** On-Device AICTE AI & DS Curriculum Assistant & 25-University Readiness Ranking  
**Date:** 27 December 2026

---

## 1. Tools Used (Including AI Tool Disclosure)

| Category | Tool | Where & Why Used |
|---|---|---|
| **Local AI Runtime (App)** | Ollama `0.40.26`, `qwen2.5:3b` (1.9 GB), `nomic-embed-text` (274 MB), `llama3.2:3b` (tested in Exp. 3) | 100% offline inference & local embeddings inside the assistant. **No paid or cloud APIs run when the app answers questions.** |
| **Core Python Stack** | Python `3.13.2`, `pypdf`, `numpy`, `requests`, `streamlit`, `openpyxl` | PDF page extraction, cosine similarity search over a saved `.npz` matrix, plain HTTP calls to `localhost:11434`, offline UI, and Excel workbook generation with live formulas. |
| **Evaluation & Measurement** | `run_eval.py`, `score_eval.py`, macOS `ps`, Ollama `/api/ps` | Automated timing, Python RSS + Ollama Metal/RAM memory logging, and accuracy/hallucination summaries across 4 runs. |
| **AI Coding & Research Assistant** | Antigravity (Gemini) | Helped scaffold the small, commented Python modules, debug Streamlit CSS, run parallel public-web searches for the 25 universities (followed by programmatic HTTP URL resolution/checks), and draft the Excel builder & docs. **All 25 evaluation questions were written manually by me; I tested the app live and reviewed the outputs so I can explain every line on a call.** |

---

## 2. Time Spent *(Update personal hours before submitting)*

| Phase | Time Spent | Key Output |
|---|---|---|
| Setup & laptop check (Ollama + models + `.venv`) | ~0.5 hrs | Working local M1 stack (`qwen2.5:3b` + `nomic-embed-text`) |
| Part A — Build & Streamlit UI polish | ~1.5 hrs | `ingest.py`, `assistant.py`, offline light-theme `app.py` |
| Part B — Writing 25 Qs, 4 evaluation runs & analysis | ~1.5 hrs | `eval_baseline.csv` (**84%**), 3 ablations, 3 worst failures |
| Part C — 25-university public research, link audit & Excel | ~1.5 hrs | `university_scoring.xlsx` (427 live rows), CSV, `methodology.md` |
| Part D — README, 1-page note, demo script & videos | `[fill your hours]` | GitHub repo, Drive folder, 3-min demo + 1–2 min intro |
| **Total** | **`[fill total hours]`** | Complete Parts A–D submission |

---

## 3. What I Would Build in Week One With You

I studied **Coding Pro** (`codingpro.online` — AI labs, virtual exams, AI interviews, AI-enabled campus for universities) and **Planto.ai** (`planto.ai` — Planto OS & on-device Vani voice agent for enterprises). In week one, I would ship **one small, measurable upgrade** rather than a big rewrite:

1. **Days 1–2 — Fix table & heading retrieval (the exact 3 failures from Part B):**
   Replace flat `pypdf` table dumps with structured row-wise Markdown tables (`pdfplumber`) and course/heading-aware chunking (keeping `"Project II"` attached to its syllabus lines) plus hybrid **BM25 + vector** search — re-testing on the same 25-question benchmark targeting the 4 baseline misses (Q4, Q10, Q17, Q18) and the 7 missing citations.
2. **Days 3–4 — Turn it into a Coding Pro campus pilot module:**
   Wire a multi-PDF uploader (syllabus, exam regulations, handbook) with automatic **citation verification** (checking the model's `(Page X)` number exists in retrieved chunks before showing it to students) so Vice Chancellors can trust every answer on academic policies, credits, and internships without student data leaving campus.
3. **Days 5–6 — Build a lightweight eval & prospect pipeline:**
   Turn `run_eval.py` into a reusable regression suite for **Planto.ai / Coding Pro** prompts and models (tracking accuracy, hallucination rate, latency, and RAM per commit), and turn the 25-university sheet into a simple outreach-priority tracker starting with High-confidence, non-partner campuses.

*Honest note:* I will keep reporting real failures alongside wins — that discipline saved us from shipping a stricter prompt (`84% → 68%`) or larger chunks (`84% → 80%`) that looked good on paper but hurt real accuracy.
