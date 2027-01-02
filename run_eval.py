"""Run evaluation questions through the local assistant and save results to CSV.

Records each answer, cited page, response time, and Python + Ollama memory.
Leaves `is_correct` and `is_hallucination` blank so you can grade them by hand.
"""

import argparse
import csv
import os
import subprocess
from pathlib import Path

import requests

from assistant import (
    CHUNKS_FILE,
    INDEX_FILE,
    LLM_MODEL,
    NOT_FOUND_TEXT,
    OLLAMA_URL,
    TOP_K,
    ask,
    extract_cited_pages,
    load_index,
)

OUTPUT_COLUMNS = [
    "id",
    "difficulty",
    "question",
    "expected_answer",
    "expected_page",
    "model_answer",
    "cited_page",
    "verified_pages",
    "unverified_pages",
    "retrieved_pages",
    "top_score",
    "response_time_s",
    "python_rss_mb",
    "ollama_proc_rss_mb",
    "ollama_model_mb",
    "total_memory_mb",
    "is_correct",
    "is_hallucination",
    "notes",
]


def get_python_rss_mb() -> float:
    """Return this Python script's resident memory (RSS) in MB."""
    try:
        out = subprocess.check_output(
            ["ps", "-o", "rss=", "-p", str(os.getpid())],
            text=True,
            timeout=2,
        ).strip()
        return round(int(out) / 1024, 1)  # ps reports KB.
    except (OSError, ValueError, subprocess.SubprocessError):
        return 0.0


def get_ollama_proc_rss_mb() -> float:
    """Sum resident memory (RSS) of running Ollama / llama-server processes in MB."""
    try:
        out = subprocess.check_output(
            ["ps", "-axo", "rss=,comm=,args="],
            text=True,
            timeout=3,
        )
    except (OSError, subprocess.SubprocessError):
        return 0.0

    total_kb = 0
    for line in out.splitlines():
        lower = line.lower()
        # Match Ollama app/daemon and its llama-server model runner subprocesses.
        if "ollama" in lower or "llama-server" in lower:
            parts = line.strip().split(None, 1)
            if parts and parts[0].isdigit():
                total_kb += int(parts[0])
    return round(total_kb / 1024, 1)


def get_ollama_model_mb() -> float:
    """Ask Ollama /api/ps how much RAM/Metal memory loaded models use (in MB)."""
    try:
        resp = requests.get(f"{OLLAMA_URL}/api/ps", timeout=3)
        resp.raise_for_status()
        models = resp.json().get("models", [])
        total_bytes = sum(int(m.get("size", 0)) for m in models)
        return round(total_bytes / (1024 * 1024), 1)
    except requests.exceptions.RequestException:
        return 0.0


def extract_cited_page(answer: str) -> str:
    """Extract PDF page number(s) like '(Page 15)' or '(Pages 18, 19)', or mark not found."""
    clean = answer.strip().lower().rstrip(".")
    target = NOT_FOUND_TEXT.lower().rstrip(".")
    if clean == target or clean.startswith(target):
        return "not found"

    pages = [str(p) for p in extract_cited_pages(answer)]
    return ", ".join(pages) if pages else "none"


def run_evaluation(
    input_csv: Path,
    output_csv: Path,
    index_file: Path = INDEX_FILE,
    chunks_file: Path = CHUNKS_FILE,
    top_k: int = TOP_K,
    llm_model: str = LLM_MODEL,
) -> None:
    """Load non-empty questions, query the local assistant, and write results CSV."""
    with open(input_csv, "r", encoding="utf-8", newline="") as f:
        all_rows = list(csv.DictReader(f))

    rows = [r for r in all_rows if r.get("question", "").strip()]
    if not rows:
        raise ValueError(
            f"No questions found in {input_csv}. Fill in the 'question' column first."
        )

    skipped = len(all_rows) - len(rows)
    if skipped:
        print(f"Skipping {skipped} blank row(s).")

    embeddings, chunks = load_index(index_file, chunks_file)
    print(f"Running {len(rows)} questions with model={llm_model}, top_k={top_k} ...")

    results = []
    for i, row in enumerate(rows, start=1):
        question = row["question"].strip()
        result = ask(question, embeddings, chunks, top_k=top_k, llm_model=llm_model)

        # Measure memory right after answering so loaded models are captured.
        py_mb = get_python_rss_mb()
        ollama_rss_mb = get_ollama_proc_rss_mb()
        ollama_model_mb = get_ollama_model_mb()
        # Use max() between process RSS and /api/ps model size to avoid double-counting on CPU.
        total_mb = round(py_mb + max(ollama_model_mb, ollama_rss_mb), 1)

        cited = extract_cited_page(result["answer"])
        verified = "" if cited == "not found" else ", ".join(str(p) for p in result.get("verified_pages", []))
        unverified = "" if cited == "not found" else ", ".join(str(p) for p in result.get("unverified_pages", []))
        retrieved = ", ".join(str(p["page"]) for p in result["passages"])
        top_score = round(result["passages"][0]["score"], 3) if result["passages"] else ""

        results.append(
            {
                "id": row.get("id", str(i)),
                "difficulty": row.get("difficulty", "").strip(),
                "question": question,
                "expected_answer": row.get("expected_answer", "").strip(),
                "expected_page": row.get("expected_page", "").strip(),
                "model_answer": result["answer"],
                "cited_page": cited,
                "verified_pages": verified,
                "unverified_pages": unverified,
                "retrieved_pages": retrieved,
                "top_score": top_score,
                "response_time_s": result["elapsed_seconds"],
                "python_rss_mb": py_mb,
                "ollama_proc_rss_mb": ollama_rss_mb,
                "ollama_model_mb": ollama_model_mb,
                "total_memory_mb": total_mb,
                "is_correct": "",
                "is_hallucination": "",
                "notes": "",
            }
        )
        print(
            f"[{i}/{len(rows)}] {row.get('difficulty', ''):12s} | "
            f"{result['elapsed_seconds']:5.2f}s | {total_mb:7.1f} MB | page: {cited}"
        )

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(output_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows(results)

    print(f"\nSaved results to {output_csv}.")
    print("Next: open it, fill `is_correct` (1/0) and `is_hallucination` (1/0), then run:")
    print(f"  python score_eval.py {output_csv}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run local RAG evaluation suite.")
    parser.add_argument("--input", type=Path, default=Path("eval_questions.csv"))
    parser.add_argument("--output", type=Path, default=Path("eval_baseline.csv"))
    parser.add_argument("--index", type=Path, default=INDEX_FILE)
    parser.add_argument("--chunks", type=Path, default=CHUNKS_FILE)
    parser.add_argument("--top-k", type=int, default=TOP_K)
    parser.add_argument("--model", type=str, default=LLM_MODEL)
    args = parser.parse_args()

    run_evaluation(
        input_csv=args.input,
        output_csv=args.output,
        index_file=args.index,
        chunks_file=args.chunks,
        top_k=args.top_k,
        llm_model=args.model,
    )


if __name__ == "__main__":
    main()
