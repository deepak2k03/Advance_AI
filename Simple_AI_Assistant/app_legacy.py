import os
import streamlit as st
from datetime import datetime
from dotenv import load_dotenv

# -------------------------------------------------
# Setup & Path handling
# -------------------------------------------------
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chat_engine import SYSTEM_MESSAGE, stream_agent_turn
from memory import list_chats, load_chat, save_chat
from rag import chunks as kb_chunks

load_dotenv()

# -------------------------------------------------
# Global UI configuration
# -------------------------------------------------
st.set_page_config(
    page_title="Zorvex AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---- Theme (light / dark) ------------------------------------------------
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

# CSS variables for light and dark themes
LIGHT_THEME = {
    "--bg": "#ffffff",
    "--text": "#212529",
    "--primary": "#0d6efd",
    "--secondary": "#6c757d",
    "--bubble-user": "#e9f7fe",
    "--bubble-assist": "#f1f3f5",
}

DARK_THEME = {
    "--bg": "#212529",
    "--text": "#f8f9fa",
    "--primary": "#0d6efd",
    "--secondary": "#adb5bd",
    "--bubble-user": "#1e3a5f",
    "--bubble-assist": "#2c2f33",
}

theme = DARK_THEME if st.session_state.dark_mode else LIGHT_THEME

# Apply custom CSS
st.markdown(
    f"""
    <style>
        :root {{
            {''.join([f'{k}: {v};' for k, v in theme.items()])}
        }}
        .main-header {{
            font-size: 1.8rem; font-weight: 700; margin-bottom: 0.2rem;
        }}
        .sub-header {{
            color: var(--secondary); font-size: 0.95rem; margin-bottom: 1.2rem;
        }}
        .stChatMessage {{
            border-radius: 8px; padding: 0.6rem 0.8rem; margin: 0.4rem 0;
        }}
        .msg-user {{
            background: var(--bubble-user); float: right; clear: both;
        }}
        .msg-assist {{
            background: var(--bubble-assist); float: left; clear: both;
        }}
        .timestamp {{
            font-size: 0.75rem; color: var(--secondary); margin-top: 2px;
            text-align: right;
        }}
        .sidebar-chat-item {{
            padding: 8px 12px; border-radius: 6px; margin-bottom: 6px;
            background: #f8f9fa; border: 1px solid #e9ecee;
        }}
        .fixed-header {{
            position: sticky; top: 0; background: var(--bg); padding: 0.5rem 0; z-index: 10;
            border-bottom: 1px solid #e9ecef;
        }}
        .footer {{
            text-align: center; font-size: 0.85rem; color: var(--secondary); margin-top: 2rem;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

# -------------------------------------------------
# Initialize Session State
# -------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = [SYSTEM_MESSAGE]
if "chat_file_path" not in st.session_state:
    st.session_state.chat_file_path = None
if "active_chat_title" not in st.session_state:
    st.session_state.active_chat_title = "New Chat"

# -------------------------------------------------
# Sidebar – Chat list, Settings, Dark mode toggle
# -------------------------------------------------
with st.sidebar:
    st.markdown("## 🤖 **Zorvex AI**")
    st.caption("Enterprise Employee Assistant with RAG & Tools")
    if st.button("🗂️ **New Chat**", use_container_width=True, type="primary"):
        st.session_state.messages = [SYSTEM_MESSAGE]
        st.session_state.chat_file_path = None
        st.session_state.active_chat_title = "New Chat"
        st.rerun()

    st.markdown("---")
    st.markdown("### 📁 **Saved Conversations**")
    saved_chats = list_chats()
    if not saved_chats:
        st.info("No saved chats yet. Start chatting!")
    else:
        for chat in saved_chats:
            is_active = (st.session_state.get("chat_file_path") == chat["path"])
            chat_label = chat["title"][:28] + ("..." if len(chat["title"]) > 28 else "")
            col1, col2 = st.columns([0.8, 0.2])
            with col1:
                btn_type = "secondary" if not is_active else "primary"
                if st.button(
                    f"{'📂' if is_active else '📄'} {chat_label}",
                    key=f"load_{chat['path']}",
                    use_container_width=True,
                    help=f"{chat['title']}\nUpdated: {chat['updated']} ({chat['count']} msgs)",
                ):
                    data = load_chat(chat["path"])
                    if data:
                        st.session_state.messages = [SYSTEM_MESSAGE] + data.get("messages", [])
                        st.session_state.chat_file_path = chat["path"]
                        st.session_state.active_chat_title = chat["title"]
                        st.rerun()
            with col2:
                st.caption(f"{chat['count']}m")

    st.markdown("---")
    st.markdown("### ⚙️ **System Info**")
    model_name = os.getenv("MODEL", "qwen3:4b")
    embed_model = os.getenv("EMBED_MODEL", "nomic-embed-text")
    total_kb = len(kb_chunks) if kb_chunks else 0
    st.markdown(f"- **LLM**: `{model_name}`")
    st.markdown(f"- **Embeddings**: `{embed_model}`")
    st.markdown(f"- **Knowledge Base**: `{total_kb} indexed chunks`")

    st.markdown("---")
    # Dark mode toggle
    if st.checkbox("Dark mode", value=st.session_state.dark_mode):
        st.session_state.dark_mode = True
    else:
        st.session_state.dark_mode = False
    # UI will automatically refresh on widget changes

# -------------------------------------------------
# Main layout – Header, Chat area, Footer
# -------------------------------------------------
# Header (sticky)
st.markdown(
    """
    <div class='fixed-header'>
        <div class='main-header'>🤖 Zorvex Technologies Assistant</div>
        <div class='sub-header'>Active Chat: <strong>{title}</strong></div>
    </div>
    """.format(title=st.session_state.get("active_chat_title", "New Chat")),
    unsafe_allow_html=True,
)

# Chat container (full width)
chat_container = st.container()

with chat_container:
    # Quick prompts when there is no conversation yet
    visible_messages = [m for m in st.session_state.messages if m.get("role") in ("user", "assistant") and m.get("content")]
    if not visible_messages:
        st.markdown("##### 💡 Suggested Questions:")
        cols = st.columns(3)
        suggestions = [
            "What is the maternity leave policy?",
            "What are the rules for travel reimbursement?",
            "What is the weather in Noida today?",
        ]
        for i, col in enumerate(cols):
            with col:
                if st.button(suggestions[i], key=f"sugg_{i}", use_container_width=True):
                    st.session_state.quick_prompt = suggestions[i]
                    st.rerun()

    # Render existing messages with bubbles & timestamps
    for msg in visible_messages:
        role = msg["role"]
        content = msg["content"]
        timestamp = msg.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M"))
        bubble_class = "msg-user" if role == "user" else "msg-assist"
        avatar = "👤" if role == "user" else "🤖"
        with st.chat_message(role, avatar=avatar):
            st.markdown(
                f"""
                <div class='{bubble_class}'>
                    {content}
                </div>
                <div class='timestamp'>{timestamp}</div>
                """,
                unsafe_allow_html=True,
            )

    # Input area
    user_query = st.chat_input("Ask a question about Zorvex policies, tech processes, weather, or general topics...")
    if "quick_prompt" in st.session_state and st.session_state.quick_prompt:
        user_query = st.session_state.quick_prompt
        st.session_state.quick_prompt = None

    if user_query:
        # Append timestamped user message
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        st.session_state.messages.append({"role": "user", "content": user_query, "timestamp": ts})
        with st.chat_message("user", avatar="👤"):
            st.markdown(user_query)

        # Assistant response (streaming)
        with st.chat_message("assistant", avatar="🤖"):
            tool_status_container = st.empty()
            response_placeholder = st.empty()
            full_response = ""
            for event in stream_agent_turn(st.session_state.messages):
                evt_type = event.get("type")
                if evt_type == "tool_start":
                    tool_name = event.get("name")
                    args = event.get("arguments", "{}")
                    with tool_status_container.container():
                        st.info(f"⚙️ Executing tool: **{tool_name}** (`{args}`)...")
                elif evt_type == "tool_end":
                    tool_name = event.get("name")
                    result = event.get("result")
                    with tool_status_container.container():
                        with st.expander(f"✅ Tool Result: {tool_name}", expanded=False):
                            st.code(str(result))
                elif evt_type == "chunk":
                    full_response += event.get("content", "")
                    response_placeholder.markdown(full_response + "▌")
                elif evt_type in ("done", "fallback"):
                    final_content = event.get("content", full_response)
                    response_placeholder.markdown(final_content)
                elif evt_type == "error":
                    st.error(event.get("error"))
            # Save assistant message with timestamp
            ts = datetime.now().strftime("%Y-%m-%d %H:%M")
            st.session_state.messages.append({"role": "assistant", "content": final_content, "timestamp": ts})
            # Persist chat
            st.session_state.chat_file_path = save_chat(
                st.session_state.chat_file_path,
                st.session_state.messages[1:],
            )
            # Update title for new chats
            if st.session_state.active_chat_title == "New Chat":
                st.session_state.active_chat_title = user_query[:35] + ("..." if len(user_query) > 35 else "")
            st.rerun()

# Footer
st.markdown("""
<div class='footer'>© 2026 Zorvex Technologies • Powered by Local Ollama • Open‑Source</div>
""", unsafe_allow_html=True)
