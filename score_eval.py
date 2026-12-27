"""Compute summary metrics from a hand-graded evaluation CSV file.

Expects `is_correct` and `is_hallucination` to be filled with 1/0 (or yes/no).
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path


def parse_flag(value: str) -> int | None:
    """Convert common manual labels ('1', '0', 'yes', 'no', 'y', 'n') to 1 or 0."""
    text = (value or "").strip().lower()
    if text in ("1", "yes", "y", "true"):
        return 1
    if text in ("0", "no", "n", "false"):
        return 0
    return None


def summarize(csv_path: Path) -> None:
    """Print accuracy, average time, peak memory, and hallucination count."""
    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    if not rows:
        print(f"No rows found in {csv_path}.")
        return

    times = [float(r["response_time_s"]) for r in rows if r.get("response_time_s")]
    mems = [float(r["total_memory_mb"]) for r in rows if r.get("total_memory_mb")]
    py_mems = [float(r["python_rss_mb"]) for r in rows if r.get("python_rss_mb")]
    ollama_mems = [
        max(float(r.get("ollama_model_mb") or 0), float(r.get("ollama_proc_rss_mb") or 0))
        for r in rows
    ]

    graded_correct = []
    graded_halluc = []
    by_diff: dict[str, dict[str, int]] = defaultdict(
        lambda: {"total": 0, "correct": 0, "halluc": 0}
    )
    ungraded_rows = []

    for r in rows:
        c = parse_flag(r.get("is_correct", ""))
        h = parse_flag(r.get("is_hallucination", ""))
        diff = (r.get("difficulty") or "unknown").strip().lower()
        if c is None or h is None:
            ungraded_rows.append(r.get("id", "?"))
            continue
        graded_correct.append(c)
        graded_halluc.append(h)
        by_diff[diff]["total"] += 1
        by_diff[diff]["correct"] += c
        by_diff[diff]["halluc"] += h

    print(f"\n=== Evaluation Summary: {csv_path.name} ===")
    print(f"Total rows recorded : {len(rows)}")
    if times:
        avg_t = sum(times) / len(times)
        print(f"Average time        : {avg_t:.2f}s  (min {min(times):.2f}s, max {max(times):.2f}s)")
    if mems:
        peak_mb = max(mems)
        print(
            f"Peak memory         : {peak_mb:.1f} MB ({peak_mb / 1024:.2f} GB)  "
            f"[Python peak: {max(py_mems):.1f} MB, Ollama peak: {max(ollama_mems):.1f} MB]"
        )

    if ungraded_rows:
        print(
            f"\nWarning: {len(ungraded_rows)} row(s) not graded yet "
            f"(IDs: {', '.join(ungraded_rows)})."
        )

    n = len(graded_correct)
    if n == 0:
        print("No hand-graded rows found yet. Fill `is_correct` and `is_hallucination` (1/0).")
        return

    correct_total = sum(graded_correct)
    halluc_total = sum(graded_halluc)
    print(f"\nGraded questions    : {n}")
    print(f"Accuracy            : {correct_total}/{n} ({100 * correct_total / n:.1f}%)")
    print(f"Hallucination count : {halluc_total}/{n} ({100 * halluc_total / n:.1f}%)")

    print("\nBreakdown by difficulty:")
    print(f"{'Difficulty':<14} {'Correct':>10} {'Accuracy':>10} {'Halluc.':>10}")
    print("-" * 48)
    for diff in ("easy", "hard", "unanswerable"):
        if diff in by_diff:
            d = by_diff[diff]
            acc = 100 * d["correct"] / d["total"]
            print(f"{diff:<14} {d['correct']:>4}/{d['total']:<5} {acc:>9.1f}% {d['halluc']:>10}")
    for diff, d in by_diff.items():
        if diff not in ("easy", "hard", "unanswerable"):
            acc = 100 * d["correct"] / d["total"]
            print(f"{diff:<14} {d['correct']:>4}/{d['total']:<5} {acc:>9.1f}% {d['halluc']:>10}")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("eval_baseline.csv")
    if not target.exists():
        print(f"File not found: {target}")
        sys.exit(1)
    summarize(target)
