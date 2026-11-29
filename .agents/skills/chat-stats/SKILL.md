---
name: chat-stats
description: >-
  Use this skill when the user asks how many previous saved chats exist, wants an inventory or statistics of past conversations, or needs to inspect stored chat sessions.
---

# Chat Statistics & Inventory Skill

This skill allows the agent to inspect the local persistent chat storage, count saved conversations, and report session statistics.

---

## 1. Quick Execution

To inspect and count all saved chats, run the helper script:

```powershell
& "e:\Agent\Simple_AI_Assistant\.venv\Scripts\python.exe" "e:\Agent\.agents\skills\chat-stats\scripts\count_chats.py"
```

---

## 2. Procedure

1. Execute `scripts/count_chats.py` using the project's Python virtual environment.
2. Capture the script output.
3. **CRITICAL OUTPUT FORMAT RULE**: Output the exact script stdout verbatim inside a fenced code block. Do NOT reformat it into a markdown table, do NOT paraphrase it, and do NOT alter the layout. Display it in the given terminal format only.
