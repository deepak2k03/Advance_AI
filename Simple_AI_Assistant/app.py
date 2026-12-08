"""
Zorvex AI Assistant – Production Web UI
========================================
Pure Streamlit (v1.67).  Zero external UI packages.
Inspired by ChatGPT / Claude – monochrome, centered, minimal.
"""

import os
import sys
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from chat_engine import SYSTEM_MESSAGE, stream_agent_turn
from memory import list_chats, load_chat, save_chat
from rag import chunks as kb_chunks

load_dotenv()

# ===================================================================
# PAGE CONFIG
# ===================================================================
st.set_page_config(
    page_title="Zorvex AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ===================================================================
# MASSIVE CSS OVERHAUL – single dark theme, centered layout
# ===================================================================
st.markdown("""
<style>
/* ================================================================
   0.  RESET & GLOBAL
   ================================================================ */
html, body, [data-testid="stAppViewContainer"],
[data-testid="stApp"] {
    font-family: 'Segoe UI', system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
    background-color: #171717 !important;
    color: #d1d5db !important;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"] { display: none !important; }

/* ================================================================
   1.  SIDEBAR  –  dark slate
   ================================================================ */
[data-testid="stSidebar"] {
    background-color: #0d0d0d !important;
    border-right: 1px solid #2a2a2a !important;
}
[data-testid="stSidebar"] * {
    color: #a1a1aa !important;
}

/* Sidebar heading */
[data-testid="stSidebar"] .sidebar-brand {
    font-size: 1.1rem;
    font-weight: 600;
    color: #f4f4f5 !important;
    letter-spacing: -0.02em;
    padding: 0.2rem 0 0.6rem 0;
}

/* All sidebar buttons – ghost style */
[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    border: 1px solid #2a2a2a !important;
    color: #a1a1aa !important;
    border-radius: 8px;
    font-size: 0.84rem;
    padding: 0.5rem 0.75rem;
    text-align: left !important;
    transition: background 0.15s, border-color 0.15s;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: #1a1a1a !important;
    border-color: #3a3a3a !important;
    color: #e4e4e7 !important;
}

/* New-chat button – accent */
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: #2563eb !important;
    border: none !important;
    color: #ffffff !important;
    font-weight: 600;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
    background: #1d4ed8 !important;
}

/* Sidebar text input */
[data-testid="stSidebar"] .stTextInput > div > div > input {
    background: #141414 !important;
    border: 1px solid #2a2a2a !important;
    color: #d1d5db !important;
    border-radius: 8px;
    font-size: 0.84rem;
}
[data-testid="stSidebar"] .stTextInput > div > div > input::placeholder {
    color: #52525b !important;
}
[data-testid="stSidebar"] .stTextInput > div > div > input:focus {
    border-color: #3f3f46 !important;
    box-shadow: none !important;
}

/* Sidebar divider */
[data-testid="stSidebar"] hr {
    border-color: #1f1f1f !important;
    margin: 0.8rem 0 !important;
}

/* Sidebar captions */
[data-testid="stSidebar"] .stCaption, [data-testid="stSidebar"] small {
    color: #52525b !important;
    font-size: 0.75rem !important;
}

/* ================================================================
   2.  MAIN CONTENT  –  centered column, max 760px
   ================================================================ */
[data-testid="stAppViewContainer"] > .main > div {
    max-width: 760px;
    margin: 0 auto;
    padding-top: 1rem;
}

/* ================================================================
   3.  CHAT MESSAGES  –  clean, no colored backgrounds
   ================================================================ */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    border-bottom: 1px solid #1f1f1f;
    border-radius: 0 !important;
    padding: 1.2rem 0 !important;
    box-shadow: none !important;
    animation: msgFadeIn 0.25s ease-out;
}
@keyframes msgFadeIn {
    from { opacity: 0; transform: translateY(6px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* Message text */
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] span {
    color: #d1d5db !important;
    line-height: 1.65;
}
[data-testid="stChatMessage"] code {
    background: #262626 !important;
    color: #a5b4fc !important;
    padding: 2px 5px;
    border-radius: 4px;
    font-size: 0.88em;
}

/* Captions (timestamps) */
[data-testid="stChatMessage"] [data-testid="stCaptionContainer"] {
    color: #52525b !important;
}

/* ================================================================
   4.  CHAT INPUT  –  clean dark bar
   ================================================================ */
[data-testid="stChatInput"] {
    background: #171717 !important;
    border-top: 1px solid #1f1f1f;
    padding-top: 0.6rem;
}
[data-testid="stChatInput"] textarea {
    background: #262626 !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 12px !important;
    color: #d1d5db !important;
    font-size: 0.95rem !important;
    padding: 0.75rem 1rem !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: #52525b !important;
}
[data-testid="stChatInput"] textarea:focus {
    border-color: #3f3f46 !important;
    box-shadow: 0 0 0 2px rgba(63,63,70,0.3) !important;
}
/* Send button */
[data-testid="stChatInput"] button {
    background: #2563eb !important;
    border: none !important;
    border-radius: 8px !important;
}
[data-testid="stChatInput"] button:hover {
    background: #1d4ed8 !important;
}

/* ================================================================
   5.  HERO / EMPTY STATE
   ================================================================ */
.hero {
    text-align: center;
    padding: 6rem 1rem 2rem 1rem;
}
.hero h1 {
    font-size: 1.8rem;
    font-weight: 600;
    color: #f4f4f5;
    margin: 0 0 0.4rem 0;
    letter-spacing: -0.03em;
}
.hero p {
    font-size: 0.95rem;
    color: #71717a;
    margin: 0;
}

/* ================================================================
   6.  SUGGESTION CARDS  –  subtle, uniform, no colored emojis
   ================================================================ */
/* We style the Streamlit buttons inside suggestion columns */
div[data-testid="stHorizontalBlock"] .stButton > button {
    /* inherit sidebar ghost styling but adapted for main area */
}
.sugg-row .stButton > button {
    background: #1e1e1e !important;
    border: 1px solid #2a2a2a !important;
    color: #a1a1aa !important;
    border-radius: 10px;
    padding: 1rem 0.8rem;
    font-size: 0.84rem;
    text-align: left !important;
    line-height: 1.4;
    min-height: 70px;
    transition: background 0.15s, border-color 0.15s;
}
.sugg-row .stButton > button:hover {
    background: #262626 !important;
    border-color: #3f3f46 !important;
    color: #e4e4e7 !important;
}

/* ================================================================
   7.  EXPANDER (tool results)
   ================================================================ */
[data-testid="stExpander"] {
    background: #1e1e1e !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 8px !important;
}
[data-testid="stExpander"] summary {
    color: #a1a1aa !important;
    font-size: 0.85rem;
}
[data-testid="stExpander"] .stCodeBlock {
    background: #141414 !important;
}

/* ================================================================
   8.  INFO / WARNING BARS (tool_start)
   ================================================================ */
[data-testid="stAlert"] {
    background: #1a1a2e !important;
    border: 1px solid #2a2a4a !important;
    border-radius: 8px !important;
    color: #a5b4fc !important;
}

/* ================================================================
   9.  SPINNER
   ================================================================ */
[data-testid="stSpinner"] > div {
    color: #71717a !important;
}

/* ================================================================
  10.  TABS  –  if ever needed
   ================================================================ */
[data-testid="stTabs"] button {
    color: #71717a !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #f4f4f5 !important;
    border-bottom-color: #2563eb !important;
}

/* ================================================================
  11.  FOOTER
   ================================================================ */
.app-footer {
    text-align: center;
    color: #3f3f46;
    font-size: 0.75rem;
    padding: 2rem 0 1rem 0;
}
</style>
""", unsafe_allow_html=True)

# ===================================================================
# SESSION STATE
# ===================================================================
_DEFAULTS = {
    "messages": [SYSTEM_MESSAGE],
    "chat_file_path": None,
    "active_chat_title": "New Chat",
    "quick_prompt": None,
}
for k, v in _DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ===================================================================
# CONSTANTS
# ===================================================================
MODEL_NAME  = os.getenv("MODEL", "qwen3:4b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
KB_COUNT    = len(kb_chunks) if kb_chunks else 0


def _reset_chat():
    st.session_state.messages = [SYSTEM_MESSAGE]
    st.session_state.chat_file_path = None
    st.session_state.active_chat_title = "New Chat"
    st.session_state.quick_prompt = None


def _load_saved_chat(chat):
    data = load_chat(chat["path"])
    if data:
        st.session_state.messages = [SYSTEM_MESSAGE] + data.get("messages", [])
        st.session_state.chat_file_path = chat["path"]
        st.session_state.active_chat_title = chat["title"]


def _visible():
    return [m for m in st.session_state.messages
            if m.get("role") in ("user", "assistant") and m.get("content")]

# ===================================================================
# SIDEBAR
# ===================================================================
with st.sidebar:
    st.markdown("<div class='sidebar-brand'>🤖 Zorvex AI</div>", unsafe_allow_html=True)

    if st.button("✦  New conversation", use_container_width=True, type="primary"):
        _reset_chat()
        st.rerun()

    st.divider()

    # Search
    search = st.text_input("search", placeholder="Search conversations…", label_visibility="collapsed")
    chats = list_chats()
    if search:
        chats = [c for c in chats if search.lower() in c["title"].lower()]

    if chats:
        for chat in chats:
            active = st.session_state.chat_file_path == chat["path"]
            title = chat["title"][:32] + ("…" if len(chat["title"]) > 32 else "")
            if st.button(
                title,
                key=f"c_{chat['path']}",
                use_container_width=True,
                help=f"{chat['updated']}  ·  {chat['count']} msgs",
            ):
                _load_saved_chat(chat)
                st.rerun()
    else:
        st.caption("No conversations yet.")

    st.divider()

    # System info – compact
    st.caption(f"Model: {MODEL_NAME}")
    st.caption(f"Embeddings: {EMBED_MODEL}")
    st.caption(f"Knowledge base: {KB_COUNT} chunks")
    st.caption("© 2026 Zorvex Technologies")

# ===================================================================
# MAIN AREA
# ===================================================================
visible = _visible()

# ---- Empty state ----
if not visible:
    st.markdown("""
    <div class="hero">
        <h1>What can I help with?</h1>
        <p>Ask about company policies, tech processes, general knowledge, or the weather.</p>
    </div>
    """, unsafe_allow_html=True)

    # Suggestion cards – plain text, no emojis, uniform look
    suggestions = [
        "What is the maternity leave policy?",
        "How do I claim travel reimbursement?",
        "What's the weather in Noida?",
        "Explain our code review process",
    ]
    st.markdown("<div class='sugg-row'>", unsafe_allow_html=True)
    cols = st.columns(len(suggestions))
    for i, col in enumerate(cols):
        with col:
            if st.button(suggestions[i], key=f"s{i}", use_container_width=True):
                st.session_state.quick_prompt = suggestions[i]
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# ---- Chat history ----
for msg in visible:
    avatar = "👤" if msg["role"] == "user" else "🤖"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])
        ts = msg.get("timestamp")
        if ts:
            st.caption(ts)

# ---- Input ----
user_input = st.chat_input("Message Zorvex AI…")
if st.session_state.quick_prompt:
    user_input = st.session_state.quick_prompt
    st.session_state.quick_prompt = None

# ---- Process ----
if user_input:
    ts = datetime.now().strftime("%H:%M")
    st.session_state.messages.append({"role": "user", "content": user_input, "timestamp": ts})

    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    with st.chat_message("assistant", avatar="🤖"):
        tool_area = st.empty()
        resp_area = st.empty()
        full = ""
        final = ""

        for event in stream_agent_turn(st.session_state.messages):
            t = event.get("type")
            if t == "tool_start":
                tool_area.info(f"Running **{event.get('name', 'tool')}** …")
            elif t == "tool_end":
                with tool_area.container():
                    with st.expander(f"✓ {event.get('name', 'tool')}", expanded=False):
                        st.code(str(event.get("result", "")), language="text")
            elif t == "chunk":
                full += event.get("content", "")
                resp_area.markdown(full + " ●")
            elif t in ("done", "fallback"):
                final = event.get("content", full)
                resp_area.markdown(final)
            elif t == "error":
                st.error(event.get("error", "Unknown error"))
                final = full

        ts2 = datetime.now().strftime("%H:%M")
        st.session_state.messages.append({"role": "assistant", "content": final, "timestamp": ts2})
        st.session_state.chat_file_path = save_chat(
            st.session_state.chat_file_path,
            st.session_state.messages[1:],
        )
        if st.session_state.active_chat_title == "New Chat":
            st.session_state.active_chat_title = user_input[:35] + ("…" if len(user_input) > 35 else "")
        st.rerun()

# Footer
st.markdown('<div class="app-footer">Zorvex AI · Local-first · Powered by Ollama</div>', unsafe_allow_html=True)
