---
trigger: always_on
---

# Security & Data Privacy Rules

Applies to all tasks and files in this repository.

---

## 1. Local-Only Execution Boundary
- The assistant is strictly local-first. All LLM and embedding requests must route to the local Ollama instance (`http://127.0.0.1:11434/v1`).
- Never introduce dependencies on external third-party cloud LLM APIs (OpenAI, Anthropic, Gemini cloud endpoints) unless explicitly instructed by the user.

## 2. Secrets & Credential Protection
- Never expose, log, or hardcode API keys, secrets, or `.env` content into source files, git commits, or model responses.
- Ensure `.env` is listed in `.gitignore` and only `.env.example` with placeholder values is committed.

## 3. Data Safety & Non-Destructive Operations
- Never delete files in `knowledge_base/`, `chat_history/`, or `.env` without explicit user permission.
- Back up or preserve previous states when rebuilding `vector_store.json`.
