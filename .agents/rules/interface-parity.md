---
trigger: glob
globs: "Simple_AI_Assistant/**/*.py"
---

# Dual-Interface Parity Rules

Applies whenever modifying files inside `Simple_AI_Assistant/`.

---

## 1. Parity Requirement
The application maintains two primary user interfaces:
1. **CLI Terminal Assistant**: `simple_ai_assistant.py`
2. **Streamlit Web Application**: `app.py`

Both interfaces must offer 100% identical assistant capabilities:
- Streaming text generation.
- Tool invocation (weather, time, user city, knowledge base RAG).
- Multi-step ReAct loops (up to 5 steps).
- Source citations formatted as `(<filename> #<chunk_id>)`.
- Session persistence, listing, resumption, and new chat creation.

## 2. Decoupled Core Rule
- **Never implement core agent logic or tool handling directly inside `app.py` or `simple_ai_assistant.py`**.
- All shared behavior must reside in:
  - `chat_engine.py`: ReAct loop, system prompt, streaming generator.
  - `tools.py`: Tool definitions and schema registry.
  - `rag.py`: Vector chunking, embeddings, and similarity search.
  - `memory.py`: Atomic session loading and saving.
