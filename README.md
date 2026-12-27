# On-Device AICTE AI & DS Curriculum Assistant

**Assignment 1 — AI & Data Science Intern (Reducate.ai | Planto.ai, December 2026)**

A local, offline-ready document Q&A assistant built with **zero paid or cloud APIs** and **minimal, readable Python** (no LangChain, LlamaIndex, or external vector DB). Every answer cites its source PDF page and passage — and when the answer is not in the PDF, the app calmly says **`Not found in the document.`** instead of guessing.

This repository covers **Parts A, B, and C**, plus the **1-page note** and **3-minute Vice Chancellor demo script** for **Part D**.

---

## Run It on a Fresh Laptop (Under 10 Minutes)

### Prerequisites
- **Python 3.11+** (tested on Python 3.13.2)
- **Ollama** (https://ollama.com/download) — macOS, Windows, or Linux
- ~3 GB free disk space and 8 GB RAM (tested on Apple M1, 8 GB unified memory)

### 1. Install Ollama & pull the two local models
```bash
# macOS (Homebrew) — or download the app from https://ollama.com/download
brew install --cask ollama

# Make sure the Ollama app is open (or run `ollama serve` in a separate terminal), then:
ollama pull qwen2.5:3b          # ~1.9 GB open-weight LLM (< 4B params)
ollama pull nomic-embed-text    # ~274 MB local embedding model
```

### 2. Clone the repo & install Python packages
```bash
git clone <YOUR_GITHUB_REPO_URL>
cd Reducate_task

python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Build the local PDF index (takes ~18 seconds on M1)
*(Pre-built `data/` files are included so you can skip straight to Step 4 — run this to rebuild from scratch or index a different 40+ page PDF.)*
```bash
python ingest.py
# Or index any other PDF:
# python ingest.py path/to/other.pdf
```

### 4. Launch the Streamlit app
```bash
streamlit run app.py
```
Open **`http://localhost:8501`** in your browser. Click any example question in the sidebar or type your own at the bottom.

---

## Results Snapshot (Measured Locally on Apple M1, 8 GB RAM)

### Part A & B — Local Assistant Evaluation (25 Questions: 10 Easy, 10 Hard, 5 Unanswerable)

Every run tested the exact same 25 questions in [eval_questions.csv](eval_questions.csv). **All result CSVs are preserved honestly — baseline won, so the live app runs the baseline configuration.**

| Run (single change vs Baseline) | Accuracy | Easy | Hard | Unans. | Hallucinations | Missing Cite | Avg Time | Peak Memory | File |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Baseline** (`qwen2.5:3b`, 250w, `k=4`, simple prompt) | **21/25 (84.0%)** | 8/10 | **8/10** | 5/5 | 2/25 (8.0%) | 7/18 | **4.39s** | **2.33 GB** | [eval_baseline.csv](eval_baseline.csv) |
| Change 1: Stricter 4-rule prompt | 17/25 (68.0%) | 8/10 | 4/10 | 5/5 | 3/25 (12.0%) | 5/17 | 4.68s | 2.33 GB | [eval_prompt_v2.csv](eval_prompt_v2.csv) |
| Change 2: Chunk size `250 → 500` words | 20/25 (80.0%) | 8/10 | 7/10 | 5/5 | 3/25 (12.0%) | 8/18 | 6.29s | 2.35 GB | [eval_chunk500.csv](eval_chunk500.csv) |
| Change 3: Model `qwen2.5:3b → llama3.2:3b` | 14/25 (56.0%) | 5/10 | 4/10 | 5/5 | **1/25 (4.0%)** | 3/10 | 4.65s | 2.70 GB | [eval_llama32.csv](eval_llama32.csv) |

*(Note: Grades in the CSVs are provisional checks against the PDF; please review Q11 in `eval_baseline.csv` — it listed all 7 credit-bearing categories summing to 163 but omitted `Audit Courses: 0`.)*

### Three Worst Baseline Failures & Next Fixes
1. **Q17 (Hallucination — Page 19 OE table):** Said `"across the 4th semester, 1 per semester"` by mixing up the `Semester` (`V–VIII`) and `Year` (`3rd/4th`) columns after `pypdf` flattened the table. *Fix:* Extract tables as Markdown/pipe tables (`pdfplumber`) to preserve column alignment.
2. **Q4 (Hallucination — Page 15 credit table):** Returned the `TOTAL` (`163`) instead of the `Program Core Courses` row (`54`). *Fix:* Convert table rows into explicit `"Category: X | Credits: Y"` lines during ingestion. *(Also note an internal PDF quirk: Page 17's header says `55` for Program Core while Pages 15 & 18 say `54`.)*
3. **Q18 (False refusal — Page 125 Project II):** Fixed 250-word chunking cut Page 125 mid-sentence (`chunk_id=174` kept the heading `Project II`; `chunk_id=175` only had `"for the problem..."`). Even `k=8` missed `174`. *(Runner-up: **Q10**, cover Page 1 lacks the word `"title"`.)* *Fix:* Heading-aware chunking + hybrid BM25 + vector search + a dedicated cover/title metadata chunk.

### Reproduce Evaluation
```bash
python run_eval.py --input eval_questions.csv --output eval_my_run.csv
python score_eval.py eval_my_run.csv
```
Memory tracking records `python_rss_mb`, `ollama_proc_rss_mb`, and Ollama's `/api/ps` `ollama_model_mb` (capturing Apple Silicon Metal unified memory accurately via `python + max(model_mb, proc_rss_mb)` so CPU RAM isn't double-counted).

---

### Part C — 25 Private Indian Universities (AI-Enabled Campus Readiness)

Scored strictly from public data (`2026-12-27`) across **6 weighted criteria totaling 100 points**: AI & DS Programs (`25`), Technology Infrastructure (`20`), Student Ecosystem (`15`), Industry Partnerships (`15`), Placement Ecosystem (`15`), and Digital Learning Readiness (`10`).
- **25 eligible institutions:** `10` Private State, `1` Private Univ. (IoE), `14` Private Deemed-to-be (incl. `2` IoE). **0** overlap with Coding Pro's 11 publicly listed partner campuses (`codingpro.online`).
- **Top 5 (incl. ties via `RANK.EQ`):** **#1** Thapar Patiala (`89.0`), **#2** BITS Pilani (`86.0`), **#3 tie** Shiv Nadar IoE (`85.0`) & Symbiosis International (`85.0`), **#5 tie** VIT Vellore (`83.0`) & Plaksha University (`83.0`).
- **Mean score:** `77.64 / 100` (`57.0 – 89.0`) | **427** verified live evidence rows (**416** unique canonical URLs; `51` expired search redirects and `1` dead `404` excluded).
- See **[university_scoring.xlsx](university_scoring.xlsx)** (live Excel formulas, chart, conditional formatting, clickable hyperlinks), **[university_research.csv](university_research.csv)**, and **[methodology.md](methodology.md)**.

---

## Project Files

| File | Purpose |
|---|---|
| `ingest.py` | Extracts PDF text page by page (`pypdf`), chunks into 250-word overlapping passages, embeds locally (`nomic-embed-text`), saves `data/index.npz` + `data/chunks.json`. |
| `assistant.py` | Embeds question, runs cosine similarity in `numpy`, sends top-4 passages to local `qwen2.5:3b` (`temperature=0.0`), cites PDF page or refuses. |
| `app.py` | Offline Streamlit chat UI (light theme via `.streamlit/config.toml`, page pill, `"View source passage"`, calm `"Not found"` card, real memory readout, clickable examples, error cards). |
| `run_eval.py` / `score_eval.py` | Runs CSV questions with timing + Python/Ollama memory logging, then computes accuracy, avg time, peak memory, and hallucination count. |
| `eval_questions.csv` & `eval_*.csv` | 25 user-authored test questions + all 4 real evaluation runs (baseline + 3 single-change experiments). |
| `university_scoring.xlsx` / `university_research.csv` / `methodology.md` | Part C 25-university readiness ranking, 427 live evidence rows, and methodology. |
| `ONE_PAGE_NOTE.md` | Tools used (AI disclosure), time spent, and week-one plan for Coding Pro / Planto.ai. |
| `DEMO_SCRIPT_3MIN.md` | Plain-language 3-minute demo script pitching to a university Vice Chancellor. |
| `aicte_aids_circulam.pdf` | Public source document (AICTE 2021 Model Curriculum for B.Tech AI & DS, 157 PDF pages; printed page = PDF page − 1). |

---

## AI Tools Disclosure & Notes
Full tool disclosure is documented in **[ONE_PAGE_NOTE.md](ONE_PAGE_NOTE.md)**. Note that `university_scoring.xlsx` was built with `openpyxl` on a machine without LibreOffice, so Excel / Google Sheets / Numbers recalculates cached formula display values on first open.
