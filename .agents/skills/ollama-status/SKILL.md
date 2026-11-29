---
name: ollama-status
description: >-
  Use this skill when the user asks if the Ollama server is running, wants to check Ollama health or connectivity, or needs to verify available local models.
---

# Ollama Server Status & Health Check Skill

This skill tests connectivity to the local Ollama server, checks whether it is active, and inspects installed models against the project's configuration.

---

## 1. Quick Execution

To check if Ollama is running, execute the health check script:

```powershell
& "e:\Agent\Simple_AI_Assistant\.venv\Scripts\python.exe" "e:\Agent\.agents\skills\ollama-status\scripts\check_ollama.py"
```

---

## 2. Procedure

1. Execute `scripts/check_ollama.py` using the project's Python virtual environment.
   *(Note: Probing the host loopback `127.0.0.1` on Windows requires socket access outside sandbox isolation if WinError 10013 occurs).*
2. Capture the script output.
3. **CRITICAL OUTPUT FORMAT RULE**: Output the exact script stdout verbatim inside a fenced code block. Do NOT reformat it into a markdown table, do NOT paraphrase it, and do NOT alter the layout. Display it in the given terminal format only.
