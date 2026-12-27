"""Local Q&A assistant: retrieve relevant PDF chunks and answer only from them."""

import json
import sys
import time
from pathlib import Path

import numpy as np
import requests

# --- Configuration ---
INDEX_FILE = Path("data/index.npz")
CHUNKS_FILE = Path("data/chunks.json")

OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "qwen2.5:3b"

TOP_K = 4          # number of passages retrieved for each question
TEMPERATURE = 0.0  # deterministic output to reduce made-up facts
NUM_CTX = 4096     # fits comfortably inside 8 GB laptop RAM

NOT_FOUND_TEXT = "Not found in the document."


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
    """Return the top-k chunks most similar to the question using cosine similarity."""
    query_vec = embed_query(question)
    # Embeddings are already normalized, so dot product == cosine similarity.
    scores = embeddings @ query_vec
    top_indices = np.argsort(scores)[::-1][:top_k]

    results = []
    for idx in top_indices:
        chunk = chunks[int(idx)]
        results.append(
            {
                "chunk_id": chunk["chunk_id"],
                "page": chunk["page"],
                "text": chunk["text"],
                "score": float(scores[int(idx)]),
            }
        )
    return results


def build_prompt(question: str, passages: list[dict]) -> list[dict]:
    """Build strict chat messages telling the model to answer only from passages."""
    context_blocks = [
        f"[PDF Page {p['page']}]\n{p['text']}" for p in passages
    ]
    context_text = "\n\n---\n\n".join(context_blocks)

    system_msg = (
        "You are a careful document assistant. "
        "Answer the user's question using ONLY the provided PDF passages. "
        "Do NOT use outside knowledge and do NOT guess. "
        f'If the answer is not clearly stated in the passages, reply with exactly: "{NOT_FOUND_TEXT}" '
        "Keep your answer short and factual, and cite the PDF page number(s) like (Page 15)."
    )
    user_msg = f"PASSAGES:\n{context_text}\n\nQUESTION: {question}\n\nANSWER:"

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
    """Retrieve relevant passages, call the local LLM, and return answer + sources."""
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

    elapsed = time.perf_counter() - start_time
    return {
        "answer": answer,
        "passages": passages,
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
    print("Sources used:")
    for p in result["passages"]:
        print(f"- PDF Page {p['page']} (score={p['score']:.3f}): {p['text'][:180]}...")
