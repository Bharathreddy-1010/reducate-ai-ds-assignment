"""Extract layout-aware text and tables from the PDF, chunk by section/course, embed, and save."""

import json
import re
import sys
from pathlib import Path

import numpy as np
import requests
from pypdf import PdfReader

# --- Configuration (kept in one place so experiments are easy) ---
PDF_PATH = Path("aicte_aids_curriculum.pdf")
OUTPUT_DIR = Path("data")
INDEX_FILE = OUTPUT_DIR / "index.npz"
CHUNKS_FILE = OUTPUT_DIR / "chunks.json"

OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"

MAX_CHUNK_WORDS = 360  # keep typical pages & tables intact; split longer prose cleanly
MIN_WORDS = 12         # skip blank/divider pages after removing the repeating header
BATCH_SIZE = 16        # number of chunks sent to Ollama per embedding call

# Repeating running header appearing on nearly every body page of the AICTE PDF.
RUNNING_HEADER_RE = re.compile(
    r"^\s*AICTE Model Curriculum for UG Degree Course in Computer Science and Engineering\s*"
    r"\(Artificial Intelligence and Data Science\s*\(AI&DS\)\)\s*$",
    re.IGNORECASE,
)

# Structural section markers used to keep tables and headings focused in separate chunks.
SECTION_BREAK_RE = re.compile(
    r"^(?:"
    r"SEMESTER\s+[IVX]+\b|"
    r"Appendix\s*[–-]\s*[IVX]+\b|"
    r"GENERAL COURSE STRUCTURE\b|"
    r"INDUCTION PROGRAM\s*$|"
    r"[A-G]\.\s+(?:Definition|Range|Structure|Course code|Mandatory Visits|Evaluation Scheme|Mapping of Marks)|"
    r"[A-Z][A-Z &/\-,()]+\[(?:HS|BS|ES|PC|PE|OE|AU|EEC)\]\s*$|"
    r"Course Code\s*:|Course code\s+[A-Z]|"
    r"Alternative NPTEL/SWAYAM Course"
    r")",
    re.IGNORECASE,
)

COURSE_CODE_RE = re.compile(
    r"^Course\s+[Cc]ode\s*(?:\|\s*:\s*\|\s*|\s*[:|]\s*|\s+)([A-Z]{2,5}(?:\s*\([^)]+\)|\s*-?\s*[A-Z0-9]+)*)"
)
COURSE_TITLE_RE = re.compile(r"^Course\s+[Tt]itle\s*(?:\|\s*:\s*\|\s*|\s*[:|]\s*|\s+)(.+)")
CREDITS_RE = re.compile(r"^Number of Credits\s*(?:\|\s*:\s*\|\s*|\s*[:|]\s*|\s+)(.+)", re.IGNORECASE)
SEMESTER_RE = re.compile(
    r"^SEMESTER\s*(?:[–-]\s*)?(V\s*I\s*I\s*I|V\s*I\s*I|V\s*I|I\s*V|I\s*I\s*I|I\s*I|I|V)\s*$",
    re.IGNORECASE,
)
APPENDIX_RE = re.compile(r"^(Appendix\s*[–-]\s*[IVX]+(?:\s*:.*)?)", re.IGNORECASE)
PREREQ_RE = re.compile(r"^Pre-?requisites\s*\(if any\)", re.IGNORECASE)
SEPARATOR_RE = re.compile(r"^[\s*\-–_=]{5,}$")


def clean_line(line: str) -> str:
    """Fix layout-engine spacing around hyphens while preserving table column gaps."""
    line = re.sub(r"(?<=\w)\s{2,}-(?=\w)", "-", line)
    line = re.sub(r"(?<=\w)-\s{2,}(?=\w)", "-", line)
    # Keep short dashed course/elective suffixes like "Open Elective -   I" intact.
    line = re.sub(r"(?<=\s)-\s{2,}(?=[IVX]+\b|[0-9]+\b)", "- ", line)
    return line.rstrip()


def format_layout_line(raw_line: str) -> str:
    """Convert whitespace-separated table rows into pipe-delimited Markdown rows."""
    cleaned = clean_line(raw_line).strip()
    if not cleaned:
        return ""
    if SEPARATOR_RE.match(cleaned):
        return ""

    # Split on wide gaps (>= 5 spaces) OR multiple medium gaps (>= 3 spaces, >= 3 cols)
    # so justified prose with one accidental 3-space gap isn't turned into a table row.
    med_parts = [re.sub(r"\s{2,}", " ", p).strip() for p in re.split(r"\s{3,}", cleaned)]
    wide_parts = [re.sub(r"\s{2,}", " ", p).strip() for p in re.split(r"\s{5,}", cleaned)]
    if len(med_parts) >= 3:
        return " | ".join(p for p in med_parts if p)
    if len(wide_parts) >= 2:
        return " | ".join(p for p in wide_parts if p)
    return re.sub(r"\s{2,}", " ", cleaned)


def label_table_rows(text: str) -> str:
    """Rewrite aligned pipe-delimited table rows with explicit column headers for small LLMs."""
    lines = text.splitlines()
    out: list[str] = []
    i = 0

    while i < len(lines):
        line = lines[i]
        low = line.lower()

        if "|" in line and any(
            k in low for k in ("course title", "assigned grade", "breakup of credits")
        ):
            hdr = [c.strip() for c in line.split("|")]
            # Merge common 2-line wrapped column headers before labeling rows.
            if i + 1 < len(lines) and lines[i + 1].strip():
                nxt_raw = lines[i + 1].strip()
                nxt_low = nxt_raw.lower()
                if not re.match(r"^(\d|<|-|total\b)", nxt_low) and any(
                    t in nxt_low for t in ("code", "hours", "marks", "no.")
                ):
                    if "weekly" in low and "hours" in nxt_low:
                        hdr = ["S. No.", "Course Code", "Course Title", "Weekly Hours", "L", "T", "P", "C"]
                    elif len(hdr) >= 2 and hdr[1].lower() == "course" and "code" in nxt_low:
                        hdr[1] = "Course Code"
                    elif "range of" in low and "marks" in nxt_low:
                        hdr = ["Range of Marks", "Assigned Grade"]
                    i += 1

            out.append("Table columns: " + " | ".join(hdr))
            i += 1
            non_pipe_streak = 0

            while i < len(lines):
                cur = lines[i]
                cur_s = cur.strip()
                if not cur_s:
                    # Blank lines commonly separate rows in layout extraction; keep going.
                    i += 1
                    continue
                if cur_s.startswith(("*", "^", "$")) or SECTION_BREAK_RE.match(cur_s):
                    break
                if "|" not in cur_s:
                    # Single wrapped cell line (e.g. second line of a course title) — keep verbatim.
                    non_pipe_streak += 1
                    if non_pipe_streak >= 2 or len(cur_s.split()) > 10:
                        break
                    out.append(cur_s)
                    i += 1
                    continue

                non_pipe_streak = 0
                cells = [c.strip() for c in cur_s.split("|")]
                if cells[0].upper().startswith("TOTAL") and len(cells) >= 2 and len(cells) <= len(hdr):
                    tail_hdrs = hdr[-(len(cells) - 1) :]
                    out.append(
                        f"{cells[0]} — " + "; ".join(f"{h}: {v}" for h, v in zip(tail_hdrs, cells[1:]))
                    )
                elif len(cells) == len(hdr):
                    out.append("; ".join(f"{h}: {v}" for h, v in zip(hdr, cells)))
                else:
                    out.append(cur_s)
                i += 1
            continue

        out.append(line)
        i += 1

    return "\n".join(out)


def extract_page_text(page) -> str:
    """Extract layout-preserving text from one PDF page without running header/footer."""
    raw_layout = page.extract_text(extraction_mode="layout") or ""
    lines = [l for l in raw_layout.splitlines() if not RUNNING_HEADER_RE.match(l)]

    # Drop trailing blank lines and standalone printed footer page number.
    while lines and not lines[-1].strip():
        lines.pop()
    if lines and re.fullmatch(r"\s*\d{1,3}\s*", lines[-1]):
        lines.pop()

    formatted: list[str] = []
    for raw in lines:
        line = format_layout_line(raw)
        if not line:
            if formatted and formatted[-1] != "":
                formatted.append("")
            continue
        formatted.append(line)

    while formatted and formatted[-1] == "":
        formatted.pop()
    return label_table_rows("\n".join(formatted).strip())


def make_cover_chunk(page_num: int, text: str) -> dict:
    """Build a clearly labeled metadata chunk from the PDF cover page lines."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    body = " | ".join(lines)
    chunk_text = f"[Document Cover & Title Metadata | PDF Page {page_num}]\n{body}"
    return {
        "chunk_id": 0,
        "page": page_num,
        "context": "Document Cover & Title Metadata",
        "text": chunk_text,
    }


def split_into_sections(text: str) -> list[str]:
    """Split a page into logical section/course blocks at structural headings."""
    blocks: list[str] = []
    current: list[str] = []

    for line in text.splitlines():
        if line.strip() and SECTION_BREAK_RE.match(line.strip()) and current:
            # Flush only if current block already has substantive content.
            if sum(len(x.split()) for x in current) >= 8:
                blocks.append("\n".join(current).strip())
                current = [line]
                continue
        current.append(line)

    if current:
        joined = "\n".join(current).strip()
        if joined:
            blocks.append(joined)
    return blocks


def split_long_block(block: str, max_words: int = MAX_CHUNK_WORDS) -> list[str]:
    """Split an oversized block on paragraph boundaries (falling back to lines)."""
    if len(block.split()) <= max_words:
        return [block]

    # Prefer blank-line paragraph splits; if a single paragraph is huge, split by lines.
    units = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()]
    if len(units) == 1:
        units = [l.strip() for l in block.splitlines() if l.strip()]

    pieces: list[str] = []
    buf: list[str] = []
    buf_words = 0

    for unit in units:
        uw = len(unit.split())
        if buf and buf_words + uw > max_words:
            pieces.append("\n".join(buf).strip())
            # Keep the last line/row header for slight continuity.
            buf = [unit]
            buf_words = uw
        else:
            buf.append(unit)
            buf_words += uw

    if buf:
        pieces.append("\n".join(buf).strip())
    return pieces


def build_context_label(section: str, course: str, subhead: str) -> str:
    """Combine active document section, course header, and subsection label."""
    parts = [p for p in (section, course, subhead) if p]
    return " | ".join(parts)


def is_short_heading(line: str) -> bool:
    """Heuristic for standalone syllabus sub-headings (e.g., an option title)."""
    s = line.strip()
    if not s or "|" in s or len(s.split()) > 10 or len(s) > 80:
        return False
    if s.endswith((".", ",", ";", ":")) or s[0].isdigit() or s.startswith(("•", "-", "●")):
        return False
    return s[0].isupper()


def update_context_from_line(
    line: str,
    prev_line: str,
    section: str,
    course_code: str,
    course_title: str,
    course_credits: str,
    subhead: str,
    pending_eval_head: str,
) -> tuple[str, str, str, str, str, str]:
    """Track active section, course, and subsection headings across blocks and pages."""
    s = line.strip()
    if not s:
        return section, course_code, course_title, course_credits, subhead, pending_eval_head

    # Reset course context when entering a major new curriculum division.
    m_app = APPENDIX_RE.match(s)
    if m_app:
        return m_app.group(1).strip(), "", "", "", "", ""

    # Normalize "SEMESTER – IV" and kerning-split "SEMESTER I V" -> "SEMESTER IV".
    m_sem = SEMESTER_RE.match(s)
    if m_sem:
        numeral = re.sub(r"\s+", "", m_sem.group(1).upper())
        return f"SEMESTER {numeral}", "", "", "", "", ""

    if s.upper().startswith("GENERAL COURSE STRUCTURE"):
        return "GENERAL COURSE STRUCTURE & THEME", "", "", "", "", ""

    # Track Section F ("Evaluation Scheme") and subsection ("a. For Theory Courses:") across page break.
    if re.match(r"^F\.\s+Evaluation Scheme", s, re.IGNORECASE):
        pending_eval_head = s
    elif re.match(r"^[a-c]\.\s+For\s+", s, re.IGNORECASE) and pending_eval_head:
        subhead = f"{pending_eval_head} > {s}"

    # Track syllabus Course Code / Title / Credits.
    m_code = COURSE_CODE_RE.match(s)
    if m_code:
        # Clean extra pipe separators if a table row matched.
        raw_code = m_code.group(1).split("|")[0].strip()
        if raw_code and len(raw_code) <= 25:
            course_code = raw_code
            course_title = ""
            course_credits = ""
            subhead = ""
            pending_eval_head = ""

    m_title = COURSE_TITLE_RE.match(s)
    if m_title and course_code:
        course_title = m_title.group(1).split("|")[0].strip()

    m_cred = CREDITS_RE.match(s)
    if m_cred and course_code:
        course_credits = m_cred.group(1).split("|")[0].strip()

    # Capture standalone sub-option heading directly preceding "Pre-requisites (if any)".
    if PREREQ_RE.match(s) and is_short_heading(prev_line):
        subhead = prev_line.strip()

    return section, course_code, course_title, course_credits, subhead, pending_eval_head


def extract_and_chunk(pdf_path: Path, max_chunk_words: int = MAX_CHUNK_WORDS) -> tuple[int, list[dict]]:
    """Read the entire PDF with layout preservation and create context-tagged chunks."""
    reader = PdfReader(str(pdf_path))
    chunks: list[dict] = []
    kept_pages = 0

    section = ""
    course_code = ""
    course_title = ""
    course_credits = ""
    subhead = ""
    pending_eval_head = ""

    for page_num, page in enumerate(reader.pages, start=1):
        text = extract_page_text(page)

        # Always scan short divider pages (e.g. "SEMESTER IV", "Appendix - I") for section state.
        if text:
            for ln in text.splitlines():
                stripped = ln.strip()
                m_app = APPENDIX_RE.match(stripped)
                if m_app:
                    section = m_app.group(1).strip()
                    course_code = course_title = course_credits = subhead = pending_eval_head = ""
                elif SEMESTER_RE.match(stripped):
                    m_sem = SEMESTER_RE.match(stripped)
                    numeral = re.sub(r"\s+", "", m_sem.group(1).upper())
                    section = f"SEMESTER {numeral}"
                    course_code = course_title = course_credits = subhead = pending_eval_head = ""

        word_count = len(text.split())
        if word_count < MIN_WORDS:
            continue

        kept_pages += 1

        # Page 1 gets a clean cover metadata chunk so title/year/publisher queries retrieve accurately.
        if page_num == 1:
            chunks.append(make_cover_chunk(page_num, text))
            continue

        blocks = split_into_sections(text)
        for block in blocks:
            block_lines = block.splitlines()
            start_section = section
            start_course = " — ".join(p for p in (course_code, course_title) if p)
            if start_course and course_credits:
                start_course = f"{start_course} ({course_credits} credits)"
            start_subhead = subhead

            # Peek & update tracking state across lines of this block.
            prev_nonempty = ""
            block_had_new_course = False
            block_had_new_section = False
            block_had_prereq_head = False
            for ln in block_lines:
                old_code = course_code
                old_sec = section
                old_sub = subhead
                section, course_code, course_title, course_credits, subhead, pending_eval_head = (
                    update_context_from_line(
                        ln,
                        prev_nonempty,
                        section,
                        course_code,
                        course_title,
                        course_credits,
                        subhead,
                        pending_eval_head,
                    )
                )
                if course_code != old_code and course_code:
                    block_had_new_course = True
                if section != old_sec:
                    block_had_new_section = True
                if subhead != old_sub and PREREQ_RE.match(ln.strip()):
                    block_had_prereq_head = True
                if ln.strip():
                    prev_nonempty = ln.strip()

            # Use the block's starting context when continuing a section/course from the prior page;
            # update immediately if the block itself introduced a new section, course, or option heading.
            active_sec = section if block_had_new_section else start_section
            active_course = (
                " — ".join(p for p in (course_code, course_title) if p)
                if block_had_new_course
                else start_course
            )
            if block_had_new_course and course_credits:
                active_course = f"{active_course} ({course_credits} credits)"
            if block_had_prereq_head:
                active_sub = subhead
            else:
                active_sub = start_subhead or subhead

            ctx = build_context_label(active_sec, active_course, active_sub)

            for part in split_long_block(block, max_words=max_chunk_words):
                if len(part.split()) < 6:
                    continue
                header = f"[Context: {ctx} | PDF Page {page_num}]\n" if ctx else f"[PDF Page {page_num}]\n"
                chunks.append(
                    {
                        "chunk_id": len(chunks),
                        "page": page_num,
                        "context": ctx,
                        "text": f"{header}{part}",
                    }
                )

        # Avoid carrying a short Evaluation Scheme lead-in past the page it finishes on.
        if pending_eval_head and not any("Evaluation Scheme" in b for b in blocks):
            if "Mapping of Marks" in text or "FF/F" in text:
                pending_eval_head = ""
                subhead = ""

    return kept_pages, chunks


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
    max_chunk_words: int = MAX_CHUNK_WORDS,
    index_file: Path = INDEX_FILE,
    chunks_file: Path = CHUNKS_FILE,
) -> tuple[np.ndarray, list[dict]]:
    """Run the full ingestion pipeline and write index files to disk."""
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    print(f"Reading {pdf_path} with layout-aware table & heading extraction ...")
    kept_pages, chunks = extract_and_chunk(pdf_path, max_chunk_words=max_chunk_words)
    print(f"Kept {kept_pages} non-blank pages (skipped pages with < {MIN_WORDS} words).")
    print(f"Created {len(chunks)} context-tagged chunks (max_chunk_words={max_chunk_words}).")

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
    target_pdf = Path(sys.argv[1]) if len(sys.argv) > 1 else PDF_PATH
    build_index(pdf_path=target_pdf)
