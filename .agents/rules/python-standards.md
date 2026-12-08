---
trigger: glob
globs: "*.py"
---

# Python Standards & Conventions

Applies whenever reading, writing, or refactoring Python code in this workspace.

---

## 1. Environment & Execution
- Always run scripts using the virtual environment: `Simple_AI_Assistant/.venv/Scripts/python.exe`.
- Never assume the working directory is `Simple_AI_Assistant`. Always calculate paths relative to `__file__`:
  ```python
  BASE_DIR = os.path.dirname(os.path.abspath(__file__))
  ```

## 2. Code Quality & Typing
- Use Python 3.12+ modern type hints (`list[str]`, `dict[str, Any]`, `str | None`).
- Use `snake_case` for functions and variables, `PascalCase` for classes, and `SCREAMING_SNAKE_CASE` for module-level constants.
- Keep functions single-purpose and under 50 lines.

## 3. Safe File I/O
- Always use context managers (`with open(...) as f:`) with explicit `encoding="utf-8"`.
- When writing chat history or persistent state, use the atomic write pattern: write to `.tmp` first, then `os.replace`.

## 4. Error Handling & Tool Specifications
- All tools in `tools.py` must return clear, human-readable strings on failure rather than raising uncaught exceptions.
- Wrap JSON decoding with `try...except json.JSONDecodeError` to prevent application crashes from corrupted data.
