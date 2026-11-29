import os
import sys
import json
import urllib.request
import urllib.error

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ASSISTANT_DIR = os.path.join(PROJECT_ROOT, "Simple_AI_Assistant")
if ASSISTANT_DIR not in sys.path:
    sys.path.insert(0, ASSISTANT_DIR)

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"

def check(label, condition, detail_ok="", detail_err=""):
    if condition:
        print(f" {GREEN}✓{RESET} {label}: {detail_ok or 'OK'}")
        return True
    else:
        print(f" {RED}✗{RESET} {label}: {detail_err or 'FAILED'}")
        return False

def main():
    print("\n" + "="*60)
    print(" 🩺 SIMPLE AI ASSISTANT DIAGNOSTIC SYSTEM CHECK")
    print("="*60 + "\n")

    all_passed = True

    # 1. Python Environment Check
    print("📌 Environment & Paths:")
    venv_python = os.path.join(ASSISTANT_DIR, ".venv", "Scripts", "python.exe")
    check("Virtual Environment Python", os.path.exists(venv_python), venv_python, f"Missing: {venv_python}")
    
    env_file = os.path.join(ASSISTANT_DIR, ".env")
    has_env = check(".env Configuration File", os.path.exists(env_file), env_file, f"Missing: {env_file}")

    # Load env
    from dotenv import load_dotenv
    load_dotenv(env_file)

    base_url = os.getenv("BASE_URL", "http://127.0.0.1:11434/v1")
    model = os.getenv("MODEL", "qwen3:4b")
    embed_model = os.getenv("EMBED_MODEL", "nomic-embed-text")
    kb_folder = os.getenv("KB_FOLDER", "knowledge_base")
    vector_file = os.getenv("VECTOR_STORE_FILE", "knowledge_base/vector_store.json")
    chat_folder = os.getenv("CHAT_FOLDER", "chat_history")

    if not os.path.isabs(kb_folder):
        kb_folder = os.path.join(ASSISTANT_DIR, kb_folder)
    if not os.path.isabs(vector_file):
        vector_file = os.path.join(ASSISTANT_DIR, vector_file)
    if not os.path.isabs(chat_folder):
        chat_folder = os.path.join(ASSISTANT_DIR, chat_folder)

    # 2. Knowledge Base & Vector Store Check
    print("\n📌 Knowledge Base & Vector Store:")
    has_kb = check("KB Folder Exists", os.path.exists(kb_folder), kb_folder, f"Not found: {kb_folder}")
    if has_kb:
        txt_files = [f for f in os.listdir(kb_folder) if f.endswith(".txt")]
        check("Source Documents (.txt)", len(txt_files) > 0, f"{len(txt_files)} documents found", "No .txt files found")

    has_vector = check("Vector Store Cache", os.path.exists(vector_file), vector_file, f"Missing: {vector_file}")
    if has_vector:
        try:
            with open(vector_file, "r", encoding="utf-8") as f:
                chunks = json.load(f)
            check("Vector Chunks Loaded", isinstance(chunks, list) and len(chunks) > 0, f"{len(chunks)} chunks cached", "Empty or invalid JSON")
        except Exception as e:
            check("Vector Store Parse", False, detail_err=str(e))

    # 3. Chat Memory Directory Check
    print("\n📌 Chat History Storage:")
    check("Chat Folder Exists", os.path.exists(chat_folder), chat_folder, f"Missing: {chat_folder}")
    if os.path.exists(chat_folder):
        chat_files = [f for f in os.listdir(chat_folder) if f.endswith(".json")]
        check("Saved Conversations", True, f"{len(chat_files)} saved chat files")

    # 4. Ollama Service Connectivity Check
    print("\n📌 Ollama Service Connectivity:")
    # Check Ollama root ping
    ollama_root = "http://127.0.0.1:11434"
    try:
        req = urllib.request.Request(f"{ollama_root}/api/tags", headers={"User-Agent": "DiagnosticScript"})
        with urllib.request.urlopen(req, timeout=3) as response:
            if response.status == 200:
                data = json.loads(response.read().decode("utf-8"))
                models = [m.get("name") for m in data.get("models", [])]
                check("Ollama Service Running", True, f"Online at {ollama_root}")
                
                # Check target model
                model_found = any(model in m for m in models)
                check(f"LLM Model '{model}'", model_found, "Available", f"Not found in `ollama list`. Run: ollama pull {model}")
                
                # Check embed model
                embed_found = any(embed_model in m for m in models)
                check(f"Embedding Model '{embed_model}'", embed_found, "Available", f"Not found in `ollama list`. Run: ollama pull {embed_model}")
    except Exception as e:
        print(f" {YELLOW}!{RESET} Ollama Service: Offline or Unreachable ({e})")
        print(f"   ↳ Run `ollama serve` in a separate terminal to start local LLM.")

    print("\n" + "="*60)
    print(" Diagnostic scan complete.")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
