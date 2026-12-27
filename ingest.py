"""Extract text from the PDF page by page, chunk it, embed locally, and save."""

import json
import sys
from pathlib import Path

import numpy as np
import requests
from pypdf import PdfReader

# --- Configuration (kept in one place so experiments are easy) ---
PDF_PATH = Path("aicte_aids_circulam.pdf")
OUTPUT_DIR = Path("data")
INDEX_FILE = OUTPUT_DIR / "index.npz"
CHUNKS_FILE = OUTPUT_DIR / "chunks.json"

OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"

CHUNK_SIZE = 250     # words per chunk
CHUNK_OVERLAP = 50   # overlapping words kept between consecutive chunks
MIN_WORDS = 20       # skip blank/divider pages that only have a header and page number
BATCH_SIZE = 16      # number of chunks sent to Ollama per embedding call


def extract_pages(pdf_path: Path) -> list[dict]:
    """Read a PDF and return a list of {'page': 1-based PDF page, 'text': cleaned text}."""
    reader = PdfReader(str(pdf_path))
    pages = []
    for idx, page in enumerate(reader.pages, start=1):
        raw_text = page.extract_text() or ""
        # Collapse extra spaces, tabs, and newlines into single spaces.
        clean_text = " ".join(raw_text.split())
        if len(clean_text.split()) >= MIN_WORDS:
            pages.append({"page": idx, "text": clean_text})
    return pages


def chunk_page(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split one page's text into overlapping word chunks."""
    words = text.split()
    if len(words) <= chunk_size:
        return [text]

    step = chunk_size - overlap
    chunks = []
    for start in range(0, len(words), step):
        piece = words[start : start + chunk_size]
        chunks.append(" ".join(piece))
        # Stop once this chunk already reached the end of the page.
        if start + chunk_size >= len(words):
            break
    return chunks


def embed_texts(texts: list[str]) -> np.ndarray:
    """Ask local Ollama to turn a list of text chunks into L2-normalized vectors."""
    all_vectors = []
    total = len(texts)

    for start in range(0, total, BATCH_SIZE):
        batch = texts[start : start + BATCH_SIZE]
        # nomic-embed-text expects "search_document: " before stored passages.
        prefixed = [f"search_document: {t}" for t in batch]

        response = requests.post(
            f"{OLLAMA_URL}/api/embed",
            json={"model": EMBED_MODEL, "input": prefixed},
            timeout=120,
        )
        response.raise_for_status()
        vectors = np.array(response.json()["embeddings"], dtype=np.float32)

        # Normalize each row to length 1 so dot product equals cosine similarity.
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1.0, norms)
        all_vectors.append(vectors / norms)

        done = min(start + BATCH_SIZE, total)
        print(f"Embedded {done}/{total} chunks")

    return np.vstack(all_vectors)


def build_index(
    pdf_path: Path = PDF_PATH,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
    index_file: Path = INDEX_FILE,
    chunks_file: Path = CHUNKS_FILE,
) -> tuple[np.ndarray, list[dict]]:
    """Run the full ingestion pipeline and write index files to disk."""
    if overlap >= chunk_size:
        raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE.")
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    print(f"Reading {pdf_path} ...")
    pages = extract_pages(pdf_path)
    print(f"Kept {len(pages)} non-blank pages (skipped pages with < {MIN_WORDS} words).")

    chunks = []
    for page_item in pages:
        for part in chunk_page(page_item["text"], chunk_size=chunk_size, overlap=overlap):
            chunks.append(
                {
                    "chunk_id": len(chunks),
                    "page": page_item["page"],
                    "text": part,
                }
            )
    print(f"Created {len(chunks)} chunks (size={chunk_size} words, overlap={overlap} words).")

    texts = [c["text"] for c in chunks]
    embeddings = embed_texts(texts)

    # Save vectors and chunk metadata side by side.
    index_file.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(str(index_file), embeddings=embeddings)
    with open(chunks_file, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    print(f"Saved embeddings to {index_file} and chunks to {chunks_file}.")
    return embeddings, chunks


if __name__ == "__main__":
    # Optional CLI argument lets you point at a different PDF file.
    target_pdf = Path(sys.argv[1]) if len(sys.argv) > 1 else PDF_PATH
    build_index(pdf_path=target_pdf)
