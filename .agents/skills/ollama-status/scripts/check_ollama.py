# NOTE FOR AGENT: Print the output of this script verbatim in the given format only, without reformatting or converting into tables.

import os
import sys
import json
import urllib.request
import urllib.error

# Resolve paths
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ASSISTANT_DIR = os.path.join(PROJECT_ROOT, "Simple_AI_Assistant")
env_file = os.path.join(ASSISTANT_DIR, ".env")

# Read .env for configured model names and host
from dotenv import load_dotenv
load_dotenv(env_file)

base_url = os.getenv("BASE_URL", "http://127.0.0.1:11434/v1")
expected_model = os.getenv("MODEL", "qwen3:4b")
expected_embed = os.getenv("EMBED_MODEL", "nomic-embed-text")

# Extract host:port from base_url
if "/v1" in base_url:
    ollama_host = base_url.split("/v1")[0].rstrip("/")
else:
    ollama_host = base_url.rstrip("/")

def main():
    print("\n" + "=" * 60)
    print(" 🦙 OLLAMA SERVER STATUS & HEALTH CHECK")
    print("=" * 60)
    print(f" Target Endpoint : {ollama_host}")

    try:
        # Check /api/version
        version_url = f"{ollama_host}/api/version"
        req = urllib.request.Request(version_url, headers={"User-Agent": "OllamaStatusSkill"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            version_data = json.loads(resp.read().decode("utf-8"))
            version = version_data.get("version", "unknown")

        # Check /api/tags (available models)
        tags_url = f"{ollama_host}/api/tags"
        req = urllib.request.Request(tags_url, headers={"User-Agent": "OllamaStatusSkill"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            tags_data = json.loads(resp.read().decode("utf-8"))
            models = tags_data.get("models", [])

        print(f" Server Status   : ✅ ONLINE (Version: {version})")
        print("-" * 60)
        print(f" Installed Local Models ({len(models)}):")
        if not models:
            print("  (No models installed yet. Run `ollama pull <model>` to download)")
        else:
            for m in models:
                name = m.get("name", "unknown")
                size_mb = m.get("size", 0) / (1024 * 1024)
                print(f"  • {name:<30} ({size_mb:,.1f} MB)")

        print("-" * 60)
        # Check required models
        model_names = [m.get("name", "") for m in models]
        has_chat = any(expected_model in n for n in model_names)
        has_embed = any(expected_embed in n for n in model_names)

        chat_status = "✅ Ready" if has_chat else f"❌ Missing (Run: ollama pull {expected_model})"
        embed_status = "✅ Ready" if has_embed else f"❌ Missing (Run: ollama pull {expected_embed})"

        print(f" Chat Model ({expected_model})      : {chat_status}")
        print(f" Embed Model ({expected_embed}) : {embed_status}")

    except Exception as e:
        err_str = str(e)
        if "10013" in err_str:
            print(" Server Status   : ⚠️ ACCESS RESTRICTED BY SANDBOX PERMISSIONS")
            print(" Reason          : Windows loopback socket blocked [WinError 10013].")
            print("                   The server is running on the host, but the terminal sandbox")
            print("                   blocks loopback network requests.")
        else:
            print(" Server Status   : ❌ OFFLINE / UNREACHABLE")
            print(f" Error Details   : {e}")
            print("-" * 60)
            print(" 💡 To start the Ollama service, open a terminal and run:")
            print("    ollama serve")

    print("=" * 60 + "\n")

if __name__ == "__main__":
    main()
