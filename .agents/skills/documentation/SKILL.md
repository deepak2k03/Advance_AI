---
name: documentation
description: >-
  Use this skill when creating or updating project documentation, docstrings, tool specifications, knowledge base documents, or user guides for the CLI and Web interfaces.
---

# Documentation Skill & Guidelines

This skill defines documentation standards, schemas, and formatting rules across the Simple AI Assistant project.

---

## 1. OpenAI Function Tool Documentation Standard

When documenting or implementing new tools in [`Simple_AI_Assistant/tools.py`](file:///e:/Agent/Simple_AI_Assistant/tools.py):

1. **Python Function**:
   - Provide a concise docstring explaining arguments, return format, and exceptions.
2. **OpenAI Schema (`TOOLS` list)**:
   - Must specify:
     - `name`: Clean snake_case identifier (e.g. `get_city_weather`).
     - `description`: Clear sentence explaining purpose and when the model should invoke it.
     - `parameters`: JSON schema with `type: "object"`, typed properties, field descriptions, and `required` list.

**Example**:
```python
{
    "type": "function",
    "function": {
        "name": "lookup_employee_directory",
        "description": "Searches for Zorvex employee contact information by name or department.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Full or partial name of the employee."
                }
            },
            "required": ["name"]
        }
    }
}
```

---

## 2. Knowledge Base Document Standards

Knowledge base articles reside in `Simple_AI_Assistant/knowledge_base/` as `.txt` files:

1. **Paragraph-Based Chunking**:
   - The RAG engine splits documents using double newlines (`\n\n`).
   - Every paragraph should form a **self-contained unit of knowledge** (avoid ambiguous pronouns referring across paragraphs).
2. **Header Prefixing**:
   - Begin each chunk with the topic title, e.g.:
     ```text
     Leave Policy - Sick Leave
     Employees are entitled to 12 days of paid sick leave per calendar year...
     ```
3. **Citations Format**:
   - The assistant cites chunks as: `(<source_file> #<chunk_id>)`, e.g. `(leave_policy.txt #2)`.

---

## 3. Web UI vs CLI User Documentation

When documenting features for users:
- **CLI Commands**:
  - `/new`: Reset conversation and start fresh.
  - `/chats`: List all saved conversations.
  - `/resume`: Select and resume a past conversation.
  - `exit` / `quit` / `bye`: Exit the assistant.
- **Web UI Features**:
  - **Sidebar**: View all saved conversations, check message counts and timestamps, or click any conversation to resume immediately.
  - **➕ New Chat**: Resets current view and begins a new chat.
  - **Tool Inspection**: Expand tool badges to view exact parameters and retrieved chunks.
