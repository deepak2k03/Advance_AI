# Simple AI Assistant

## Project Overview
The **Simple AI Assistant** is a local‑first AI chat assistant (Zorvex Technologies) providing both a **CLI** and a **Web UI** (Streamlit) interface. It uses a local Ollama server for LLM inference and a local embedding model for Retrieval‑Augmented Generation (RAG).

## Prerequisites
- Windows 10/11 (or any OS with Python support)
- Python 3.13+ installed
- Git (optional, for version control)
- Local Ollama server running at `http://127.0.0.1:11434` with the models `qwen3:4b` and `nomic-embed-text` installed.

## Setup
```powershell
# Clone the repository (if not already done)
git clone <repo‑url>
cd E:\Agent

# Create a virtual environment (already present at .venv)
python -m venv .venv

# Activate the environment
.\.venv\Scripts\Activate.ps1

# Install Python dependencies
pip install -r requirements.txt

# Install Streamlit (if not in requirements)
pip install streamlit
```

## Running the CLI
```powershell
& "Simple_AI_Assistant\.venv\Scripts\python.exe" Simple_AI_Assistant\simple_ai_assistant.py
```
The CLI runs in the terminal and saves chat history under `chat_history/`.

## Running the Web UI (Streamlit)
```powershell
& "Simple_AI_Assistant\.venv\Scripts\streamlit.exe" run Simple_AI_Assistant\app.py
```
Open your browser at `http://localhost:8501` to interact with the assistant.

## Available Skills
- **chat-stats** – Shows the number of saved chat sessions and total messages.
- **ollama-status** – Checks whether the Ollama server is reachable and lists available models.
- **debugging** – Helper for troubleshooting tool errors.
- **documentation** – Generates or updates project documentation.
- **knowledge-base** – Manage vector store and document embeddings.
- *(Other built‑in skills are listed in `.agents/skills/`.)*

## Important Notes
- **Windows Sandbox:** The sandbox may block loopback network connections. If a skill reports *"ACCESS RESTRICTED BY SANDBOX PERMISSIONS"*, run the relevant command with `BypassSandbox:true` or execute it directly in your terminal.
- Ensure the Ollama server is started before using any LLM‑related features:
  ```powershell
  ollama serve
  ```
- All file paths in the code are resolved relative to `BASE_DIR` (the directory containing the script).
- To version‑track the newly added skills, run:
  ```powershell
  git add .agents/skills/chat-stats/ .agents/skills/ollama-status/ README.md
  git commit -m "feat: add README and new skills"
  ```

## Testing
Run the automated test suite to verify everything works:
```powershell
& "Simple_AI_Assistant\.venv\Scripts\python.exe" .agents/skills/testing/scripts/run_tests.py
```
All tests should pass.

## Contributing
- Follow the `git-workflow.md` rule for commits.
- Run the test suite before pushing.
- Keep the `README.md` up‑to‑date with any new commands or skills.
