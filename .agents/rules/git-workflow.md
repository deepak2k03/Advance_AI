---
trigger: model_decision
description: Use when committing code, preparing pull requests, or managing git operations.
---

# Git Workflow & Commit Guidelines

Applies when staging changes, making git commits, or preparing pull requests.

---

## 1. Pre-Commit Verification
Before creating any git commit or staging files:
- Run the automated test suite:
  ```powershell
  & ".\Simple_AI_Assistant\.venv\Scripts\python.exe" ".agents\skills\testing\scripts\run_tests.py"
  ```
- All tests must pass before staging.

## 2. Commit Message Standards
Use Conventional Commits format:
- `feat:` New features (e.g. `feat: add streamlit web ui`)
- `fix:` Bug fixes (e.g. `fix: handle corrupted json in load_chat`)
- `docs:` Documentation or skill additions (e.g. `docs: add testing and debugging skills`)
- `refactor:` Code reorganization without behavior change (e.g. `refactor: extract decoupled chat_engine`)
- `test:` Adding or updating tests (e.g. `test: add unit tests for memory and rag`)

## 3. Atomic Commits
- Keep commits focused on a single logical change.
- Never commit generated files, temporary artifacts, or files matching `.gitignore` (`.venv/`, `__pycache__/`, `.env`).
