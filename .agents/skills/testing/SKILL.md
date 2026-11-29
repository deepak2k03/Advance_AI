---
name: testing
description: >-
  Use this skill when running tests, verifying features, validating RAG retrieval, checking tool execution, or testing regressions across CLI and Web UI.
---

# Testing Skill & Runbook

This skill provides procedures and automated scripts for testing and verifying the Simple AI Assistant.

---

## Quick Execution

Run the comprehensive automated test suite:

```powershell
& "e:\Agent\Simple_AI_Assistant\.venv\Scripts\python.exe" "e:\Agent\.agents\skills\testing\scripts\run_tests.py"
```

---

## Test Categories

### 1. Unit & Component Tests
- **Memory (`memory.py`)**:
  - Verify `save_chat()` creates atomic `.tmp` file and replaces cleanly.
  - Verify `load_chat()` handles valid JSON, missing files, and corrupted files gracefully without crashing.
  - Verify `list_chats()` sorts sessions by descending `updated` timestamp.
- **RAG & Vector Retrieval (`rag.py`)**:
  - Verify cosine similarity calculation between identical, orthogonal, and opposing vectors.
  - Verify `load_chunks()` loads cached chunks from `vector_store.json`.
  - Verify `search()` returns top-k chunks with score, source, and chunk ID.
- **Tools Engine (`tools.py`)**:
  - Verify `get_current_time()` returns formatted date-time string.
  - Verify `get_user_city()` returns non-empty string.
  - Verify `search_knowledge_base()` executes and formats header blocks `[file #id]`.
  - Verify `run_tool()` catches invalid function names or malformed arguments.
- **Agent Generator (`chat_engine.py`)**:
  - Verify `build_tool_calls_payload()` reconstructs valid OpenAI payloads.
  - Verify `SYSTEM_MESSAGE` formatting and parameters.

### 2. Interface Verification
- **Web App Compilation**:
  - Ensure `app.py` compiles without syntax or import errors:
    `& ".\Simple_AI_Assistant\.venv\Scripts\python.exe" -m py_compile "Simple_AI_Assistant\app.py"`
- **CLI Assistant Compilation**:
  - Ensure `simple_ai_assistant.py` compiles without errors:
    `& ".\Simple_AI_Assistant\.venv\Scripts\python.exe" -m py_compile "Simple_AI_Assistant\simple_ai_assistant.py"`

### 3. Integration & Live Verification (Optional, requires Ollama)
When Ollama is running:
- Send a test prompt: "What is the maternity leave policy?"
- Assert that `search_knowledge_base` is invoked.
- Assert that citation format `(leave_policy.txt #<id>)` is present in the output.
