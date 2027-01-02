"""Local Q&A assistant: hybrid BM25 + vector retrieval (RRF), grounded prompting, and citation verifier."""

import json
import math
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import requests

# --- Configuration ---
INDEX_FILE = Path("data/index.npz")
CHUNKS_FILE = Path("data/chunks.json")

OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "qwen2.5:3b"

TOP_K = 6          # number of passages retrieved for each question
RRF_K = 60         # Reciprocal Rank Fusion smoothing constant
VECTOR_WEIGHT = 1.0
BM25_WEIGHT = 1.0
BM25_K1 = 1.5
BM25_B = 0.75

TEMPERATURE = 0.0  # deterministic output to reduce made-up facts
NUM_CTX = 6144     # avoids silently truncating top-6 context while staying light in 8 GB RAM

NOT_FOUND_TEXT = "Not found in the document."

# Lightweight English stopwords for BM25 so content terms and course codes stand out.
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "do", "does", "for", "from",
    "how", "in", "is", "it", "many", "of", "on", "or", "that", "the", "this",
    "to", "under", "what", "when", "which", "who", "with", "according", "much",
}


def load_index(
    index_file: Path = INDEX_FILE, chunks_file: Path = CHUNKS_FILE
) -> tuple[np.ndarray, list[dict]]:
    """Load saved chunk embeddings and metadata from disk."""
    if not index_file.exists() or not chunks_file.exists():
        raise FileNotFoundError(
            f"Index files missing ({index_file}, {chunks_file}). Run `python ingest.py` first."
        )
    data = np.load(str(index_file))
    embeddings = data["embeddings"].astype(np.float32)
    with open(chunks_file, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    return embeddings, chunks


def tokenize(text: str) -> list[str]:
    """Lowercase tokenizer that keeps course codes (PC208), grade ranges (81-90), and hyphenated terms."""
    raw_tokens = re.findall(r"[a-z0-9]+(?:[-'][a-z0-9]+)*", text.lower())
    tokens: list[str] = []
    for tok in raw_tokens:
        if tok in STOPWORDS or len(tok) < 1:
            continue
        tokens.append(tok)
        # Also index hyphen parts (e.g., "h-102" -> "h", "102"; "pre-requisite" -> "pre", "requisite").
        if "-" in tok:
            for part in tok.split("-"):
                if part and part not in STOPWORDS:
                    tokens.append(part)
    return tokens


def bm25_scores(query: str, chunks: list[dict]) -> np.ndarray:
    """Compute pure-Python BM25 lexical relevance scores across all chunks."""
    q_tokens = tokenize(query)
    n_docs = len(chunks)
    if not q_tokens or n_docs == 0:
        return np.zeros(n_docs, dtype=np.float32)

    doc_tokens = [tokenize(c["text"]) for c in chunks]
    doc_lens = np.array([len(t) for t in doc_tokens], dtype=np.float32)
    avgdl = float(doc_lens.mean()) if n_docs else 1.0
    if avgdl == 0:
        avgdl = 1.0

    term_freqs = [Counter(t) for t in doc_tokens]
    scores = np.zeros(n_docs, dtype=np.float32)

    for term in set(q_tokens):
        df = sum(1 for tf in term_freqs if term in tf)
        if df == 0:
            continue
        idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
        for idx, tf in enumerate(term_freqs):
            f = tf.get(term, 0)
            if f == 0:
                continue
            denom = f + BM25_K1 * (1.0 - BM25_B + BM25_B * (doc_lens[idx] / avgdl))
            scores[idx] += idf * (f * (BM25_K1 + 1.0)) / denom

    return scores


def embed_query(question: str) -> np.ndarray:
    """Turn the user's question into a normalized embedding vector using Ollama."""
    response = requests.post(
        f"{OLLAMA_URL}/api/embed",
        # nomic-embed-text expects "search_query: " before questions.
        json={"model": EMBED_MODEL, "input": [f"search_query: {question}"]},
        timeout=60,
    )
    response.raise_for_status()
    vec = np.array(response.json()["embeddings"][0], dtype=np.float32)
    norm = np.linalg.norm(vec)
    return vec / norm if norm != 0 else vec


def retrieve(
    question: str,
    embeddings: np.ndarray,
    chunks: list[dict],
    top_k: int = TOP_K,
) -> list[dict]:
    """Hybrid BM25 + vector cosine retrieval combined with Reciprocal Rank Fusion (RRF)."""
    n_docs = len(chunks)
    if n_docs == 0:
        return []

    query_vec = embed_query(question)
    vec_scores = embeddings @ query_vec
    lex_scores = bm25_scores(question, chunks)

    vec_order = np.argsort(vec_scores)[::-1]
    lex_order = np.argsort(lex_scores)[::-1]

    vec_ranks = {int(idx): rank + 1 for rank, idx in enumerate(vec_order)}
    lex_ranks = {int(idx): rank + 1 for rank, idx in enumerate(lex_order)}

    rrf_scores = np.zeros(n_docs, dtype=np.float32)
    for idx in range(n_docs):
        # Only fuse lexical rank when the chunk actually matched at least one query term.
        vec_part = VECTOR_WEIGHT / (RRF_K + vec_ranks[idx])
        lex_part = BM25_WEIGHT / (RRF_K + lex_ranks[idx]) if lex_scores[idx] > 0 else 0.0
        rrf_scores[idx] = vec_part + lex_part

    top_indices = np.argsort(rrf_scores)[::-1][:top_k]

    results = []
    for idx in top_indices:
        i = int(idx)
        chunk = chunks[i]
        results.append(
            {
                "chunk_id": chunk["chunk_id"],
                "page": chunk["page"],
                "text": chunk["text"],
                "score": float(rrf_scores[i]),
                "vec_score": float(vec_scores[i]),
                "bm25_score": float(lex_scores[i]),
            }
        )
    return results


def extract_cited_pages(answer: str) -> list[int]:
    """Extract unique PDF page numbers cited like '(Page 15)' or '(Pages 18, 19)'."""
    pages: list[int] = []

    def add(p: int) -> None:
        if p not in pages:
            pages.append(p)

    # Match "Page 15", "Pages 18, 19", "Pages 18 and 19", "Pages 139-140", or "p. 15".
    for group in re.findall(
        r"\b(?:pages?|p\.)\s*(\d+(?:\s*(?:[-–]|,|and)\s*\d+)*)",
        answer,
        flags=re.IGNORECASE,
    ):
        for range_match in re.finditer(r"(\d+)\s*[-–]\s*(\d+)", group):
            start_p, end_p = int(range_match.group(1)), int(range_match.group(2))
            if start_p <= end_p and end_p - start_p <= 5:
                for p in range(start_p, end_p + 1):
                    add(p)
        cleaned = re.sub(r"\d+\s*[-–]\s*\d+", "", group)
        for num in re.findall(r"\d+", cleaned):
            add(int(num))

    return pages


def verify_citations(answer: str, passages: list[dict]) -> dict:
    """Verify every PDF page cited by the LLM actually exists in the retrieved passages."""
    cited_pages = extract_cited_pages(answer)
    retrieved_pages = {int(p["page"]) for p in passages}
    verified_pages = [p for p in cited_pages if p in retrieved_pages]
    unverified_pages = [p for p in cited_pages if p not in retrieved_pages]
    return {
        "cited_pages": cited_pages,
        "verified_pages": verified_pages,
        "unverified_pages": unverified_pages,
        "all_verified": bool(cited_pages) and len(unverified_pages) == 0,
    }


def build_prompt(question: str, passages: list[dict]) -> list[dict]:
    """Build strict grounded chat messages instructing careful table reading and citations."""
    context_blocks = [f"[PDF Page {p['page']}]\n{p['text']}" for p in passages]
    context_text = "\n\n---\n\n".join(context_blocks)

    system_msg = (
        "You are a careful, factual document assistant. "
        "Answer using ONLY the provided PDF passages. Never use outside knowledge and never guess. "
        "Read tables and numbered lists carefully: match every value to its exact labeled column header, "
        "preserve exact qualifiers and conditions (such as optional vs mandatory, minimum thresholds, and exact time periods), "
        "and only include numbered items that explicitly match what the question asks. "
        "Answer every part of a multi-part question completely — include titles, numbers, and conditions when stated. "
        f'If the answer is not in ANY passage, reply with exactly: "{NOT_FOUND_TEXT}" '
        "Do NOT add a page citation after a Not found response."
    )
    user_msg = (
        f"PASSAGES:\n{context_text}\n\n"
        f"QUESTION: {question}\n\n"
        "Write a clear, complete answer from the passages above and end with the source page as (Page X).\n"
        "ANSWER:"
    )

    return [
        {"role": "system", "content": system_msg},
        {"role": "user", "content": user_msg},
    ]


def ask(
    question: str,
    embeddings: np.ndarray,
    chunks: list[dict],
    top_k: int = TOP_K,
    llm_model: str = LLM_MODEL,
) -> dict:
    """Retrieve relevant passages via hybrid RRF, call local LLM, and verify page citations."""
    start_time = time.perf_counter()

    passages = retrieve(question, embeddings, chunks, top_k=top_k)
    messages = build_prompt(question, passages)

    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": llm_model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": TEMPERATURE,
                "num_ctx": NUM_CTX,
            },
        },
        timeout=180,
    )
    response.raise_for_status()
    answer = response.json()["message"]["content"].strip()

    citation_check = verify_citations(answer, passages)
    elapsed = time.perf_counter() - start_time
    return {
        "answer": answer,
        "passages": passages,
        "cited_pages": citation_check["cited_pages"],
        "verified_pages": citation_check["verified_pages"],
        "unverified_pages": citation_check["unverified_pages"],
        "all_verified": citation_check["all_verified"],
        "elapsed_seconds": round(elapsed, 2),
    }


if __name__ == "__main__":
    # Quick command-line test: python assistant.py "How many total credits?"
    if len(sys.argv) < 2:
        print('Usage: python assistant.py "Your question here"')
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    emb, meta = load_index()
    result = ask(query, emb, meta)

    print(f"\nAnswer ({result['elapsed_seconds']}s):\n{result['answer']}\n")
    print(
        f"Citation check: verified={result['verified_pages']} "
        f"unverified={result['unverified_pages']}"
    )
    print("Sources used:")
    for p in result["passages"]:
        print(
            f"- PDF Page {p['page']} (rrf={p['score']:.4f}, vec={p['vec_score']:.3f}, "
            f"bm25={p['bm25_score']:.2f}): {p['text'][:160].replace(chr(10), ' ')}..."
        )
