"""Clean Streamlit chat UI for the local AICTE AI & DS curriculum assistant.

UI only: all retrieval and model logic stays in assistant.py and ingest.py.
"""

import os
import subprocess
from html import escape

import requests
import streamlit as st

from assistant import (
    CHUNKS_FILE,
    EMBED_MODEL,
    INDEX_FILE,
    LLM_MODEL,
    NOT_FOUND_TEXT,
    OLLAMA_URL,
    ask,
    extract_cited_pages,
    load_index,
    verify_citations,
)
from ingest import PDF_PATH

# Example questions shown as clickable buttons in the sidebar.
EXAMPLE_QUESTIONS = [
    "How many total credits are proposed for the four-year B.Tech AI and DS program?",
    "What are the passing marks and weightage for theory courses?",
    "What is the annual tuition fee for B.Tech AI and DS at VIT Vellore?",
]

# Small inline CSS using system fonts only so everything works offline.
CUSTOM_CSS = """
<style>
  /* Clean spacing and readable sizing for a 3-minute screen recording. */
  .block-container {
    max-width: 820px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 5rem !important;
  }
  .stApp, .stApp p, .stApp li, .stApp textarea, .stApp button {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }
  /* Remove top-right Deploy button and shrink blank toolbar strip. */
  #MainMenu, footer, [data-testid="stAppDeployButton"], [data-testid="stAppToolbar"] {
    display: none !important;
  }
  [data-testid="stAppHeader"] {
    background: transparent !important;
    height: 1.75rem !important;
    min-height: 1.75rem !important;
  }

  /* Header block: balanced title + local badge row, calm document subtitle */
  .app-header {
    border-bottom: 1px solid #CBD5E1;
    padding-bottom: 0.95rem;
    margin-bottom: 1.4rem;
  }
  .header-top {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    margin-bottom: 0.35rem;
  }
  .app-title {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
    font-size: 1.55rem !important;
    font-weight: 600 !important;
    letter-spacing: -0.015em !important;
    color: #0F172A !important;
    margin: 0 !important;
    line-height: 1.25 !important;
  }
  .header-doc {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
    font-size: 0.93rem !important;
    color: #64748B !important;
    margin: 0 !important;
  }
  .header-doc strong {
    font-weight: 500 !important;
    color: #334155 !important;
  }
  .local-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background-color: #EFF6FF;
    color: #1E3A8A;
    border: 1px solid #BFDBFE;
    border-radius: 999px;
    padding: 0.25rem 0.8rem;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
    font-size: 0.84rem !important;
    font-weight: 600 !important;
    white-space: nowrap;
  }
  .local-dot {
    width: 7px;
    height: 7px;
    background-color: #1E3A8A;
    border-radius: 50%;
    display: inline-block;
  }

  /* Calm empty-state card */
  .welcome-card {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    margin: 1rem 0 1.5rem 0;
    color: #1E293B;
    font-size: 1.05rem;
    line-height: 1.6;
  }

  /* Chat message readability */
  [data-testid="stChatMessage"] p,
  [data-testid="stChatMessage"] li {
    font-size: 1.08rem;
    line-height: 1.65;
  }
  .answer-meta {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.75rem;
    margin-top: 0.5rem;
    margin-bottom: 0.6rem;
    font-size: 0.95rem;
    color: #475569;
  }
  .page-pill {
    background-color: #EFF6FF;
    color: #1E3A8A;
    border: 1px solid #BFDBFE;
    border-radius: 6px;
    padding: 0.18rem 0.6rem;
    font-weight: 600;
  }
  .verified-pill {
    background-color: #ECFDF5;
    color: #065F46;
    border: 1px solid #A7F3D0;
    border-radius: 6px;
    padding: 0.18rem 0.6rem;
    font-weight: 600;
  }
  .warn-pill {
    background-color: #FFFBEB;
    color: #92400E;
    border: 1px solid #FDE68A;
    border-radius: 6px;
    padding: 0.18rem 0.6rem;
    font-weight: 600;
  }

  /* Calm card shown when the document does not contain the answer */
  .not-found-card {
    background-color: #F1F5F9;
    border: 1px solid #CBD5E1;
    border-left: 4px solid #1E3A8A;
    border-radius: 10px;
    padding: 1rem 1.25rem;
    margin: 0.25rem 0 0.5rem 0;
  }
  .not-found-title {
    font-size: 1.08rem;
    font-weight: 700;
    color: #0F172A;
    margin: 0 0 0.3rem 0;
  }
  .not-found-body {
    font-size: 1rem;
    color: #334155;
    margin: 0;
    line-height: 1.55;
  }

  /* Friendly error banner */
  .error-card {
    background-color: #FEF2F2;
    border: 1px solid #FECACA;
    border-left: 4px solid #B91C1C;
    border-radius: 10px;
    padding: 1.1rem 1.35rem;
    margin: 1rem 0;
    color: #7F1D1D;
    font-size: 1.02rem;
    line-height: 1.6;
  }

  /* Larger bottom chat input */
  [data-testid="stChatInput"] textarea {
    font-size: 1.05rem !important;
    min-height: 56px !important;
    padding: 0.85rem 1rem !important;
  }

  /* Comfortable spacing inside sidebar buttons */
  [data-testid="stSidebar"] .stButton button {
    text-align: left;
    font-size: 0.94rem;
    line-height: 1.35;
    padding: 0.55rem 0.75rem;
  }
</style>
"""


def format_bytes(num_bytes: int) -> str:
    """Format byte counts cleanly as MB or GB."""
    mb = num_bytes / (1024 * 1024)
    if mb >= 1024:
        return f"{mb / 1024:.2f} GB"
    return f"{mb:.0f} MB"


def get_app_rss_bytes() -> int | None:
    """Measure the current Streamlit Python process memory (RSS) in bytes."""
    try:
        out = subprocess.check_output(
            ["ps", "-o", "rss=", "-p", str(os.getpid())],
            text=True,
            timeout=2,
        ).strip()
        return int(out) * 1024  # ps reports RSS in KB on macOS/Linux.
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def get_ollama_status() -> tuple[bool, int | None]:
    """Check if local Ollama is reachable and read real loaded-model memory."""
    try:
        ping = requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
        ping.raise_for_status()
        ps_resp = requests.get(f"{OLLAMA_URL}/api/ps", timeout=2)
        ps_resp.raise_for_status()
        models = ps_resp.json().get("models", [])
        model_bytes = sum(int(m.get("size", 0)) for m in models)
        return True, model_bytes
    except requests.exceptions.RequestException:
        return False, None


def is_not_found(answer: str) -> bool:
    """Return True when the assistant explicitly reports the answer is missing."""
    cleaned = answer.strip().lower().rstrip(".")
    target = NOT_FOUND_TEXT.lower().rstrip(".")
    return cleaned == target or cleaned.startswith(target)


def pick_source_passages(passages: list[dict], cited_pages: list[int]) -> list[dict]:
    """Show retrieved passages from cited pages (or the top passage if none cited)."""
    if cited_pages:
        matched = [p for p in passages if p["page"] in cited_pages]
        if matched:
            return matched
    return passages[:1]


@st.cache_resource
def get_index():
    """Load embeddings and chunks once and reuse across questions."""
    return load_index(INDEX_FILE, CHUNKS_FILE)


def render_header(doc_name: str) -> None:
    """Render a clean header with title, local badge, and loaded document name."""
    st.html(
        f'<div class="app-header">'
        f'<div class="header-top">'
        f'<div class="app-title">AICTE AI &amp; DS Curriculum Assistant</div>'
        f'<span class="local-badge"><span class="local-dot"></span>Runs fully on this laptop</span>'
        f'</div>'
        f'<p class="header-doc">Document: <strong>{escape(doc_name)}</strong></p>'
        f'</div>'
    )


def render_assistant_message(msg: dict) -> None:
    """Render either a calm Not-Found card or an answer with page, source, and time."""
    elapsed = msg["elapsed_seconds"]

    if msg["not_found"]:
        st.markdown(
            """
            <div class="not-found-card">
              <div class="not-found-title">Not found in the document</div>
              <p class="not-found-body">
                I searched the loaded PDF and did not find a clear answer to this question,
                so I did not guess.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div class="answer-meta"><span>Response time: {elapsed:.2f}s</span></div>',
            unsafe_allow_html=True,
        )
        return

    st.write(msg["answer"])

    cited_pages = msg["cited_pages"]
    verified_pages = msg.get("verified_pages", [])
    unverified_pages = msg.get("unverified_pages", [])
    sources = msg["sources"]

    if cited_pages:
        page_label = ", ".join(str(p) for p in cited_pages)
        base_label = f"PDF Page {page_label}" if len(cited_pages) == 1 else f"PDF Pages {page_label}"
        if not unverified_pages and verified_pages:
            badge_html = f'<span class="verified-pill">{escape(base_label)} · Verified</span>'
        else:
            unv_label = ", ".join(str(p) for p in unverified_pages)
            badge_html = (
                f'<span class="page-pill">{escape(base_label)}</span>'
                f'<span class="warn-pill">Check Page {escape(unv_label)} (outside retrieved passages)</span>'
            )
    elif sources:
        badge_html = f'<span class="page-pill">PDF Page {sources[0]["page"]}</span>'
    else:
        badge_html = '<span class="page-pill">Page unavailable</span>'

    st.markdown(
        f"""
        <div class="answer-meta">
          {badge_html}
          <span>Response time: {elapsed:.2f}s</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if sources:
        with st.expander("View source passage", expanded=False):
            for idx, src in enumerate(sources):
                if idx > 0:
                    st.divider()
                st.caption(f"PDF Page {src['page']}")
                st.write(src["text"])


def render_error_card(title: str, body: str) -> None:
    """Show a calm, non-technical error card instead of a raw stack trace."""
    st.markdown(
        f"""
        <div class="error-card">
          <strong>{escape(title)}</strong><br>
          {escape(body)}
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="AICTE AI & DS Curriculum Assistant",
        page_icon="📘",
        layout="centered",
        initial_sidebar_state="expanded",
    )
    st.html(CUSTOM_CSS)

    # Keep chat history and pending sidebar clicks in session state.
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None

    render_header(PDF_PATH.name)

    # Check required local files and Ollama availability before answering.
    pdf_exists = PDF_PATH.exists()
    index_exists = INDEX_FILE.exists() and CHUNKS_FILE.exists()
    ollama_online, model_bytes = get_ollama_status()
    app_bytes = get_app_rss_bytes()

    pages_indexed = None
    embeddings = None
    chunks = None
    if index_exists:
        embeddings, chunks = get_index()
        pages_indexed = len({c["page"] for c in chunks})

    # Sidebar: live system facts, clear chat, and clickable example questions.
    with st.sidebar:
        st.subheader("System Details")
        st.markdown(f"**Model:** `{LLM_MODEL}`")
        st.caption(f"Search model: `{EMBED_MODEL}`")

        if pages_indexed is not None:
            st.markdown(f"**Pages indexed:** {pages_indexed}")
        else:
            st.markdown("**Pages indexed:** Not indexed yet")

        if not ollama_online:
            st.markdown("**Memory used:** Ollama offline")
        elif model_bytes is not None:
            total_bytes = model_bytes + (app_bytes or 0)
            st.markdown(f"**Memory used:** {format_bytes(total_bytes)}")
            app_part = format_bytes(app_bytes) if app_bytes else "unavailable"
            if model_bytes == 0:
                st.caption(f"App: {app_part} · AI model loads on first question")
            else:
                st.caption(f"App: {app_part} · Ollama models: {format_bytes(model_bytes)}")

        st.divider()

        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pending_question = None
            st.rerun()

        st.subheader("Try an example")
        for i, sample in enumerate(EXAMPLE_QUESTIONS):
            if st.button(sample, key=f"example_{i}", use_container_width=True):
                st.session_state.pending_question = sample

    # Friendly blocking error states (no raw tracebacks).
    if not pdf_exists:
        render_error_card(
            "PDF document not found",
            f"Please place '{PDF_PATH.name}' in this project folder and refresh the page.",
        )
        return

    if not index_exists:
        render_error_card(
            "Document not indexed yet",
            "Run 'python ingest.py' once in your terminal to prepare the PDF for local search, then refresh.",
        )
        return

    if not ollama_online:
        render_error_card(
            "Local AI engine (Ollama) is not running",
            "Open the Ollama app on this laptop (or run 'ollama serve' in a terminal), then refresh this page.",
        )
        return

    # Empty-state welcome message before the first question.
    if not st.session_state.messages and not st.session_state.pending_question:
        st.markdown(
            """
            <div class="welcome-card">
              Ask any question about the curriculum document below. Every answer comes
              only from this PDF, with the page number and exact passage shown beneath it.
              If the answer is not in the document, the assistant says so instead of guessing.
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Render previous chat turns.
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg["role"] == "user":
                st.write(msg["content"])
            else:
                render_assistant_message(msg)

    # Bottom chat input bar (or a queued example question clicked from the sidebar).
    typed_question = st.chat_input("Ask a question about the document...")
    question = st.session_state.pending_question or typed_question
    st.session_state.pending_question = None

    if question and question.strip():
        clean_q = question.strip()
        st.session_state.messages.append({"role": "user", "content": clean_q})
        with st.chat_message("user"):
            st.write(clean_q)

        with st.chat_message("assistant"):
            with st.spinner("Reading the document and preparing an answer locally..."):
                try:
                    result = ask(clean_q, embeddings, chunks)
                except requests.exceptions.ConnectionError:
                    render_error_card(
                        "Lost connection to Ollama",
                        "Make sure the Ollama app is still running on this laptop, then try again.",
                    )
                    return
                except requests.exceptions.RequestException:
                    render_error_card(
                        "Could not generate an answer",
                        "The local AI engine returned an error. Confirm both models are installed and try again.",
                    )
                    return

            answer = result["answer"]
            not_found = is_not_found(answer)
            if not_found:
                cited_pages, verified_pages, unverified_pages, sources = [], [], [], []
            else:
                # Re-use citation verifier output from ask() (fallback computes locally if mocked).
                if "verified_pages" in result and "unverified_pages" in result:
                    cited_pages = result.get("cited_pages", extract_cited_pages(answer))
                    verified_pages = result["verified_pages"]
                    unverified_pages = result["unverified_pages"]
                else:
                    v = verify_citations(answer, result["passages"])
                    cited_pages = v["cited_pages"]
                    verified_pages = v["verified_pages"]
                    unverified_pages = v["unverified_pages"]
                sources = pick_source_passages(result["passages"], cited_pages)

            assistant_msg = {
                "role": "assistant",
                "answer": answer,
                "not_found": not_found,
                "cited_pages": cited_pages,
                "verified_pages": verified_pages,
                "unverified_pages": unverified_pages,
                "sources": sources,
                "elapsed_seconds": result["elapsed_seconds"],
            }
            st.session_state.messages.append(assistant_msg)

        # Rerun so the sidebar memory readout reflects the newly loaded models immediately.
        st.rerun()


if __name__ == "__main__":
    main()
