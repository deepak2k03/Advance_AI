---
name: debugging
description: >-
  Use this skill when troubleshooting errors, diagnosing Ollama connection issues, resolving tool call failures, fixing vector search problems, or inspecting Streamlit runtime crashes.
---

# Debugging & Diagnostic Runbook

This skill provides troubleshooting procedures, root-cause checklists, and an automated diagnostic script for the Simple AI Assistant.

---

## 1. Automated Diagnostic Check

Run the system diagnostics to check environment health, Ollama status, vector store integrity, and package readiness:

```powershell
& "e:\Agent\Simple_AI_Assistant\.venv\Scripts\python.exe" "e:\Agent\.agents\skills\debugging\scripts\diagnose.py"
```

---

## 2. Common Failure Modes & Fixes

### A. Ollama API Connection Failures (`ConnectionRefusedError`)
- **Symptoms**:
  - `LLM API Error: Connection error`
  - `Failed to connect to 127.0.0.1:11434`
- **Cause**: The local Ollama server process is not running.
- **Fix**:
  1. Open a new terminal and run: `ollama serve`
  2. Verify active models: `ollama list`
  3. Ensure both `MODEL` (e.g. `qwen3:4b`) and `EMBED_MODEL` (e.g. `nomic-embed-text`) are pulled:
     ```powershell
     ollama pull qwen3:4b
     ollama pull nomic-embed-text
     ```

### B. Path Resolution Errors (`FileNotFoundError` / `TypeError: _path_exists`)
- **Symptoms**: `path should be string, bytes, os.PathLike or integer, not NoneType`
- **Cause**: `.env` was not found because the working directory differed from `Simple_AI_Assistant`.
- **Fix**:
  Ensure all modules load `.env` using absolute path:
  ```python
  BASE_DIR = os.path.dirname(os.path.abspath(__file__))
  load_dotenv(os.path.join(BASE_DIR, ".env"))
  ```

### C. Infinite Tool Call Loops or Max Steps Exceeded
- **Symptoms**: Output returns `Sorry! I couldn't finish this within the step limit.`
- **Cause**:
  1. System prompt does not strictly constrain when to stop calling tools.
  2. Tool output is not clear enough for the LLM to formulate an answer.
- **Fix**:
  - Check `MAX_STEPS` in `chat_engine.py` (default: 5).
  - Verify that the tool returns clear text (e.g. `search_knowledge_base` returns `[file #id] content`).
  - Turn on debugging in `.env`: `DEBUG=True` to inspect step-by-step tool invocations in terminal logs.

### D. Corrupted Chat History
- **Symptoms**: Streamlit sidebar crashes or `list_chats()` fails.
- **Cause**: A `.json` file in `chat_history/` is truncated or contains invalid JSON.
- **Fix**:
  - Check `Simple_AI_Assistant/chat_history/` for zero-byte or broken files.
  - `memory.py:load_chat()` will safely return `None` and log skipped unreadable files.

### E. Streamlit Port Conflicts (`Address already in use`)
- **Fix**:
  Specify a distinct port:
  ```powershell
  .\.venv\Scripts\streamlit.exe run app.py --server.port 8502
  ```
