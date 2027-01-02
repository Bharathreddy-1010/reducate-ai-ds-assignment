# On-Device AICTE AI & DS Curriculum Assistant

**Assignment 1 — AI & Data Science Intern (Reducate.ai | Planto.ai)**

A local, offline-ready PDF Q&A assistant built with **zero paid or cloud APIs**, **zero heavy frameworks** (no LangChain, LlamaIndex, or external vector DB), and readable, dependency-light Python. It runs entirely on an 8 GB laptop using Ollama (`qwen2.5:3b` + `nomic-embed-text`), verifies every cited page against retrieved passages live in the UI, and calmly replies **`Not found in the document.`** instead of guessing.

This repo contains **Parts A, B, and C** and **[ONE_PAGE_NOTE.md](ONE_PAGE_NOTE.md)**.

---

## Run on a Fresh Laptop (Under 10 Minutes)

### Prerequisites
- **Python 3.11+** (tested on Python 3.13.2)
- **Ollama** ([ollama.com/download](https://ollama.com/download)) — macOS, Windows, or Linux
- **~3 GB free disk space** and **8 GB RAM** (tested on Apple M1, 8 GB unified memory)

### 1. Install Ollama and pull the local models
```bash
# macOS (Homebrew) — or download the app from https://ollama.com/download
brew install --cask ollama

# Open the Ollama app (or run `ollama serve` in another terminal), then pull:
ollama pull qwen2.5:3b          # ~1.9 GB open-weight LLM (< 4B params)
ollama pull nomic-embed-text    # ~274 MB local embedding model
```

### 2. Clone the repo and install dependencies
```bash
git clone https://github.com/Bharathreddy-1010/reducate-ai-ds-assignment.git
cd reducate-ai-ds-assignment

python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`requirements.txt` stays intentionally minimal (zero extra PDF/ML frameworks): `pypdf>=5.0.0`, `numpy>=2.0.0`, `requests>=2.32.0`, `streamlit>=1.40.0`, and `openpyxl>=3.1.0`.

### 3. Build the local PDF index (optional — pre-built `data/` is included)
```bash
python ingest.py
# Or index any other 40+ page PDF:
# python ingest.py path/to/other.pdf
```
Indexing `aicte_aids_curriculum.pdf` (157 PDF pages → 120 content pages, 182 chunks) runs locally via `nomic-embed-text`.

### 4. Launch the app
```bash
streamlit run app.py
```
Open **`http://localhost:8501`**, turn off Wi-Fi if you want to verify offline execution, and click an example question in the sidebar or type your own.

---

## Parts A & B — Before → After Evaluation (Apple M1, 8 GB RAM)

Both baseline and final systems ran on the exact same 25-question suite in [eval_questions.csv](eval_questions.csv) (**10 easy, 10 hard, 5 realistic unanswerable**, spanning PDF Pages 1–151 of [aicte_aids_curriculum.pdf](aicte_aids_curriculum.pdf)). Every row was graded strictly against the PDF text.

| System | Accuracy | Easy | Hard | Unans. | Hallucinations | Citations (Q1–Q20) | Avg Time | Peak Memory | CSV |
|---|---:|---:|---:|---:|---:|---|---:|---:|---|
| **Baseline** (`pypdf` flat text, 250w, `k=4`, vector-only) | **10/25 (40.0%)** | 3/10 (30.0%, 3h) | 2/10 (20.0%, 3h) | 5/5 (100.0%, 0h) | 6/25 (24.0%) | 8/15 answered (5 false refusals; pre-verifier) | 5.74s (`0.73–10.63s`) | 2384.3 MB (2.33 GB) | [eval_baseline.csv](eval_baseline.csv) |
| **Final** (layout + labeled tables, hybrid BM25 + vector RRF, `k=6`, `NUM_CTX=6144`, live verifier) | **23/25 (92.0%)** | **9/10 (90.0%, 1h)** | **9/10 (90.0%, 0h)** | **5/5 (100.0%, 0h)** | **1/25 (4.0%)** | **20/20 cited · 20/20 verified · 0 unverified** (0 false refusals) | **4.02s** (`0.86–14.32s`, warm) | **2463.1 MB (2.41 GB)** | [eval_improved.csv](eval_improved.csv) |

*(Memory breakdown — Baseline peak: Python `20.3 MB`, Ollama `2364.0 MB`. Final peak: Python `25.1 MB`, Ollama `2438.0 MB`. Measured via `ps` RSS + Ollama `/api/ps` using `python + max(model_mb, proc_rss_mb)` so Apple Silicon unified memory is not double-counted.)*

### What Changed (Honest Iteration Log)
1. **Baseline (`10/25`, 40.0%, 6h):** Flat `pypdf` text flattened tables, broke course codes across chunk splits, and caused 5 false refusals on hard/table queries.
2. **Iter 1 (`19/25`, 76.0%, 4h):** Switched to `pypdf` `extraction_mode="layout"` + pipe-delimited rows, repeating-header stripping, Page 1 cover metadata chunk, cross-page section/course context tracking, and pure-Python **BM25 + vector cosine RRF (`TOP_K=6`)** — zero false refusals, zero extra dependencies.
3. **Iter 2 (`17/25`, 68.0%, 1h):** Added `label_table_rows()` converting table rows into explicit `Header: Value` fields (fixing the hardest reasoning errors), but an end-anchored `"If not found"` tail prompt made the 3B model too cautious (5 false refusals).
4. **Iter 3 (`23/25`, 92.0%, 1h):** Caught silent context truncation on top-6 prompts exceeding 4096 tokens; bumped `NUM_CTX=6144` and moved refusal rules back to `system_msg`. Audit during line-by-line grading caught a literal `like (Page 15)` prompt example leaking onto unrelated answers — removed immediately.
5. **Iter 4 (`20/25`, 80.0%, 1h):** Tried `[PDF Page X]` citation syntax; bracket wording caused awkward echoes on a few rows.
6. **Final — Iter 5 (`23/25`, 92.0%, 1h):** Clean prompt with zero literal page numbers (`"end with the source page as (Page X)"`) → **23/25 (92.0%)**, **1/25 hallucination**, **0/20 false refusals**, **20/20 verified citations**, **4.02s avg** (warm model).

*(Intermediate iterations were kept as scratch snapshots outside the repo so only the clean baseline vs final runs live here.)*

### Remaining Failures & Honest Edge Notes
- **Q3 (`0, 1` — Hallucination):** Answered `55` credits for Program Core by reading AICTE's own typo header on PDF Page 17 (`Credits: 55`), whereas the Page 15 summary table and the sum of PC courses equal `54`.
- **Q12 (`0, 0` — Incomplete):** Exact weightages (`40/60`, `60/40`) and `FF/F` vs `FR` definitions (Page 21 verified), but omitted the 40% individual passing requirement.
- **Minor transparency notes in [eval_improved.csv](eval_improved.csv):**
  - **Q11:** Core coding rule is exact, though the model's illustrative example swapped `101/102` as odd vs `201/202` as even (strictly failing that slip would put accuracy at `22/25 = 88.0%`).
  - **Q14:** Both required prerequisites are exact (`Page 35` verified); omitted the `Page 64` citation and optional `Desirable: UHV-I` note.
  - **Q15:** Both NPTEL courses and host institutes are exact (`Page 59` verified); dropped wrapped surname `Nandakumar`.
  - **Q18:** Exact 5-OE semester distribution and OE vs PE contrast (`Page 19` verified); mirrored AICTE Page 121's own typo labeling OE as `Category: PE`.
  - **Q21 / Q24:** Refused correctly (`Not found in the document.`), appending a trailing `(Page 7)` / `(Page X)` line in raw CSV text — the Streamlit UI cleanly suppresses citations and source expanders whenever `is_not_found()` triggers.

### Reproduce Evaluation
```bash
python run_eval.py --input eval_questions.csv --output eval_my_run.csv
python score_eval.py eval_my_run.csv
```

---

## Bonus Engineering — Live Citation Verifier

Small local models occasionally cite a plausible page number that was never retrieved. `assistant.py` includes **`verify_citations(answer, passages)`**, which extracts every cited page (`Page X`, `Pages X, Y`, `Pages X-Y`, `p. X`) and checks it directly against the retrieved passage set before returning to the UI:

- Returns `cited_pages`, `verified_pages`, `unverified_pages`, and `all_verified` on every `ask()` call (and `run_eval.py` logs `verified_pages` / `unverified_pages` directly into the CSV).
- In `app.py`, verified citations render a calm green **`PDF Page X · Verified`** badge; any citation outside the retrieved passages triggers an amber **`Check Page X (outside retrieved passages)`** warning pill instead of silent false confidence.
- On the final 25-question eval: **20/20** answered questions emitted verified citations (**0/20** unverified). All **6/6** `streamlit.testing.v1.AppTest` checks (initial state, found + verified badge, `Not found` card with no source expander, unverified warning pill, Clear chat, Ollama offline banner) pass.

---

## Part C — 25 Private Indian Universities (AI-Enabled Campus Readiness)

Public-source ranking (`2026-12-27`) across **6 weighted criteria totaling 100 points**: AI & DS Programs (`25`), Technology Infrastructure (`20`), Student Ecosystem (`15`), Industry Partnerships (`15`), Placement Ecosystem (`15`), and Digital Learning Readiness (`10`).

- **Scope & hygiene:** **25** private / private deemed-to-be universities (**10** Private State, **1** Private Univ. IoE, **14** Private Deemed incl. **2** IoE), **0** overlap with Coding Pro's 11 publicly listed partner campuses (`codingpro.online`), **427 live evidence rows** (**416** unique canonical URLs; 0 malformed).
- **Score distribution (unchanged by Buyer-Fit tier):** **mean `77.64 / 100`**, range **`57.0`** (SOA) to **`89.0`** (Thapar), **18 High / 7 Medium** confidence.
- **Top 5 (incl. `RANK.EQ` ties):** **#1** Thapar (`89.0`), **#2** BITS Pilani (`86.0`), **#3 tie** Shiv Nadar IoE (`85.0`) & Symbiosis International (`85.0`), **#5 tie** VIT Vellore (`83.0`) & Plaksha University (`83.0`).
- **Clean 1-sheet executive workbook ([university_scoring.xlsx](university_scoring.xlsx)):** Readable in 5 minutes — KPI cards, scoring weights, 3 key insights, color-coded Buyer-Fit legend, filterable 25-university table with clickable verified primary source links, 2 side-by-side charts (score ranking + Buyer-Fit counts), **38 live Excel formulas with `0` blank (`None`) cached values** (`0` errors, renders cleanly in Google Drive, macOS Quick Look, and Numbers).
- **Coding Pro Commercial Buyer-Fit (separate from `/100` score):** Deterministic rule documented in [methodology.md](methodology.md) and stored in [university_research.csv](university_research.csv) (does **not** distort the 100-pt Academic AI Readiness Score):
  - **`Tier 1 — Strong Partner Fit` (9):** Bennett, Amity Noida, KIIT, Manipal Univ. Jaipur, SRM Univ.-AP, JIIT Noida, Amrita Coimbatore, JAIN Bengaluru, SOA
  - **`Tier 2 — Selective / CoE Fit` (10):** Symbiosis, VIT Vellore, PES, Graphic Era, LPU, Chandigarh Univ., SASTRA, Karunya, SRMIST, Mahindra
  - **`Tier 3 — Build-In-House / Low Near-Term Fit` (6):** Thapar, BITS Pilani, Shiv Nadar IoE, Plaksha, UPES, MAHE Manipal
- **Full tabular & rubric backups:** [universities_simple.csv](universities_simple.csv) (`25 × 9`), [university_research.csv](university_research.csv) (`25 × 24`, all raw & weighted criterion scores + rationale), and [methodology.md](methodology.md).

---

## Repository File Map

| File | Purpose |
|---|---|
| [ingest.py](ingest.py) | Extracts `pypdf` layout text + pipe/labeled tables (`label_table_rows()`), adds Page 1 metadata chunk, tracks section/course headers, embeds via `nomic-embed-text`, saves `data/index.npz` + `data/chunks.json` (120 pages, 182 chunks). |
| [assistant.py](assistant.py) | Pure-Python BM25 + vector cosine RRF hybrid retrieval (`TOP_K=6`, `NUM_CTX=6144`), grounded `qwen2.5:3b` prompting (`temperature=0.0`), and live `verify_citations(answer, passages)`. |
| [app.py](app.py) | Offline light-theme Streamlit chat UI with `PDF Page X · Verified` badge / amber warning pill, `"View source passage"` expander, calm `"Not found"` card, live RAM readout, sidebar examples, and friendly error cards. |
| [run_eval.py](run_eval.py) / [score_eval.py](score_eval.py) | Evaluates CSV suites with timing, memory (`ps` + `/api/ps`), and citation verification logging, then prints accuracy, hallucination count, difficulty breakdown, latency, and peak RAM. |
| [eval_questions.csv](eval_questions.csv) | 25-question benchmark (10 easy, 10 hard, 5 unanswerable) spanning PDF Pages 1–151. |
| [eval_baseline.csv](eval_baseline.csv) / [eval_improved.csv](eval_improved.csv) | Graded baseline (`10/25`, 40.0%) and final (`23/25`, 92.0%) evaluation runs with full raw outputs and notes. |
| [university_scoring.xlsx](university_scoring.xlsx) | Clean 1-sheet 5-minute Part C dashboard (`5-Min Summary`): KPI cards, weights, 3 insights, filterable 25-university table, 2 charts, 38 cached formulas, 25 clickable source links. |
| [universities_simple.csv](universities_simple.csv) / [university_research.csv](university_research.csv) | Evaluated 25×9 simple summary export and full 25×24 dataset including Buyer-Fit rationale. |
| [methodology.md](methodology.md) | Part C scoping, calibration log, rubric, Top 5 breakdown, and deterministic Buyer-Fit formula rule. |
| [ONE_PAGE_NOTE.md](ONE_PAGE_NOTE.md) | Honest AI/tool disclosure, time spent, and week-one plan tailored to Coding Pro & Planto.ai. |
| [aicte_aids_curriculum.pdf](aicte_aids_curriculum.pdf) | Public source document (AICTE 2021 Model Curriculum for B.Tech AI & DS, 157 PDF pages). |
| [requirements.txt](requirements.txt) | Minimal Python dependencies (`pypdf`, `numpy`, `requests`, `streamlit`, `openpyxl`). |
