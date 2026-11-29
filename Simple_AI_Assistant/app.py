import os
import streamlit as st
from dotenv import load_dotenv

# Ensure local imports resolve
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chat_engine import SYSTEM_MESSAGE, stream_agent_turn
from memory import list_chats, load_chat, save_chat
from rag import chunks as kb_chunks

load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Zorvex AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for polished look
st.markdown("""
<style>
    .main-header {
        font-size: 1.8rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #6c757d;
        font-size: 0.95rem;
        margin-bottom: 1.2rem;
    }
    .citation-badge {
        display: inline-block;
        background-color: #f0f2f6;
        color: #0366d6;
        padding: 2px 8px;
        border-radius: 4px;
        font-family: monospace;
        font-size: 0.85em;
        margin-top: 4px;
    }
    .stChatMessage {
        border-radius: 8px;
    }
    .sidebar-chat-item {
        padding: 8px 12px;
        border-radius: 6px;
        margin-bottom: 6px;
        background: #f8f9fa;
        border: 1px solid #e9ecef;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = [SYSTEM_MESSAGE]

if "chat_file_path" not in st.session_state:
    st.session_state.chat_file_path = None

if "active_chat_title" not in st.session_state:
    st.session_state.active_chat_title = "New Chat"

# --- SIDEBAR: Chat History & System Info ---
with st.sidebar:
    st.markdown("## 🤖 **Zorvex AI**")
    st.caption("Enterprise Employee Assistant with RAG & Tools")

    if st.button("➕ **New Chat**", use_container_width=True, type="primary"):
        st.session_state.messages = [SYSTEM_MESSAGE]
        st.session_state.chat_file_path = None
        st.session_state.active_chat_title = "New Chat"
        st.rerun()

    st.markdown("---")
    st.markdown("### 💬 **Saved Conversations**")

    saved_chats = list_chats()

    if not saved_chats:
        st.info("No saved chats yet. Start chatting!")
    else:
        for chat in saved_chats:
            is_active = (st.session_state.chat_file_path == chat["path"])
            chat_label = chat["title"][:28] + ("..." if len(chat["title"]) > 28 else "")
            
            # Button layout for each saved conversation
            col1, col2 = st.columns([0.8, 0.2])
            with col1:
                button_type = "secondary" if not is_active else "primary"
                if st.button(
                    f"{'📌 ' if is_active else '💬 '}{chat_label}",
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


# --- MAIN CHAT AREA ---
st.markdown(f"<div class='main-header'>🏢 Zorvex Technologies Assistant</div>", unsafe_allow_html=True)
st.markdown(f"<div class='sub-header'>Active Chat: <strong>{st.session_state.active_chat_title}</strong></div>", unsafe_allow_html=True)

# Quick Prompts if conversation is new
visible_messages = [m for m in st.session_state.messages if m.get("role") in ("user", "assistant") and m.get("content")]

if len(visible_messages) == 0:
    st.markdown("##### 💡 Suggested Questions:")
    cols = st.columns(3)
    suggestions = [
        "What is the maternity leave policy?",
        "What are the rules for travel reimbursement?",
        "What is the weather in Noida today?"
    ]
    for i, col in enumerate(cols):
        with col:
            if st.button(suggestions[i], key=f"sugg_{i}", use_container_width=True):
                st.session_state.quick_prompt = suggestions[i]
                st.rerun()

# Display message history
for msg in visible_messages:
    role = msg["role"]
    content = msg["content"]
    with st.chat_message(role, avatar="🧑" if role == "user" else "🤖"):
        st.markdown(content)

# Handle quick prompt injection
user_query = st.chat_input("Ask a question about Zorvex policies, tech processes, weather, or general topics...")
if "quick_prompt" in st.session_state and st.session_state.quick_prompt:
    user_query = st.session_state.quick_prompt
    st.session_state.quick_prompt = None

# Process User Input
if user_query:
    # 1. Append and render user message
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_query)

    # 2. Render Assistant response with tool execution status
    with st.chat_message("assistant", avatar="🤖"):
        tool_status_container = st.empty()
        response_placeholder = st.empty()
        full_response = ""
        current_status = None
        tool_activities = []

        # Run decoupled generator
        for event in stream_agent_turn(st.session_state.messages):
            evt_type = event.get("type")

            if evt_type == "tool_start":
                tool_name = event.get("name")
                args = event.get("arguments", "{}")
                tool_activities.append(f"🔧 Invoking `{tool_name}`...")
                with tool_status_container.container():
                    st.info(f"⏳ Executing tool: **{tool_name}** (`{args}`)...")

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

        # Save updated conversation to persistent JSON store
        # Exclude SYSTEM_MESSAGE (index 0)
        st.session_state.chat_file_path = save_chat(
            st.session_state.chat_file_path,
            st.session_state.messages[1:]
        )

        # Update title in session state if it was a new chat
        if st.session_state.active_chat_title == "New Chat":
            st.session_state.active_chat_title = user_query[:35] + ("..." if len(user_query) > 35 else "")

        st.rerun()
