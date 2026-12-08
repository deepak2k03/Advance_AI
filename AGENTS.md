# Workspace Guidelines & Rules: Simple AI Assistant

This repository hosts the **Simple AI Assistant** (Zorvex Technologies enterprise assistant), comprising an agentic ReAct loop, RAG vector retrieval, persistent memory, and dual interfaces (CLI & Streamlit Web UI).

---

## 1. Environment & Architecture Constraints

- **Python Virtual Environment**: Always execute Python commands using the virtual environment at:
  `Simple_AI_Assistant/.venv/Scripts/python.exe`
- **Working Directory Agnosticism**: Never assume the working directory is `Simple_AI_Assistant`. Always resolve relative paths using:
  ```python
  BASE_DIR = os.path.dirname(os.path.abspath(__file__))
  ```
- **Local-First Stack**: The system relies on local Ollama endpoints (`http://127.0.0.1:11434/v1`) using `qwen3:4b` and `nomic-embed-text`. Do not introduce dependencies on external cloud APIs unless explicitly instructed.

---

## 2. Dual-Interface Parity Rule

The project maintains two user-facing interfaces:
1. **CLI Assistant**: [`Simple_AI_Assistant/simple_ai_assistant.py`](Simple_AI_Assistant/simple_ai_assistant.py)
2. **Web UI**: [`Simple_AI_Assistant/app.py`](Simple_AI_Assistant/app.py)

**Constraint**: Any changes to core logic (agent prompts, tool calling, RAG retrieval, session persistence) must be implemented in the shared core modules ([`chat_engine.py`](Simple_AI_Assistant/chat_engine.py), [`tools.py`](Simple_AI_Assistant/tools.py), [`rag.py`](Simple_AI_Assistant/rag.py), [`memory.py`](Simple_AI_Assistant/memory.py)) and must preserve 100% functionality in both interfaces.

---

## 3. Data Safety & Persistence

- **Non-Destructive Execution**:
  - Never delete files in `knowledge_base/`, `chat_history/`, or `.env` without user confirmation.
  - When updating `vector_store.json`, back up or rebuild safely.
- **Atomic File Writes**:
  - All file-writing routines for chat sessions or state must use the write-to-temp and atomic replace pattern (`tmp_path` -> `os.replace`) to prevent corruption.

---

## 4. Coding & Tooling Standards

- **OpenAI Tool Specifications**:
  - All tools defined in `tools.py` must follow the OpenAI function-calling JSON schema format (`type: "function"`, `function: {"name", "description", "parameters"}`).
  - Tool execution should be wrapped with robust exception handling and return human-readable error messages if execution fails.
- **Logging**:
  - Use `from Utilities.utilities import log` for debug messages, which respect `os.getenv("DEBUG") == "True"`.
- **Testing**:
  - Run the automated test suite after any structural changes:
    `& ".\Simple_AI_Assistant\.venv\Scripts\python.exe" .agents/skills/testing/scripts/run_tests.py`
