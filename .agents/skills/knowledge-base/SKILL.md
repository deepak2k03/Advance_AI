---
name: knowledge-base
description: >-
  Use this skill when adding, modifying, or re-indexing documents in the knowledge base, updating vector embeddings, or optimizing semantic search chunks.
---

# Knowledge Base & Vector Indexing Skill

This skill outlines the process for authoring documents, building embeddings, and tuning retrieval in the Simple AI Assistant.

---

## Document Layout & Indexing Pipeline

1. **Source Documents**: Located at `Simple_AI_Assistant/knowledge_base/*.txt`.
2. **Chunking Strategy**: Double newline separation (`\n\n`) via `chunk_document()` in `rag.py`.
3. **Vector Cache**: `Simple_AI_Assistant/knowledge_base/vector_store.json`.

```
[knowledge_base/*.txt]
         │
         ▼  (chunk by \n\n)
[Chunk Dicts: source, chunk_id, text]
         │
         ▼  (embed via nomic-embed-text)
[vector_store.json: cached vectors & metadata]
         │
         ▼  (cosine_similarity via NumPy)
[Top-k Retrieved Context Chunks]
```

---

## How to Add New Documents

1. Create a `.txt` file inside `Simple_AI_Assistant/knowledge_base/` (e.g. `onboarding_guide.txt`).
2. Format paragraphs so each block is self-contained and separated by a blank line (`\n\n`).
3. Rebuild the vector cache.

---

## Rebuilding the Vector Store

To re-index all documents after adding or editing `.txt` files:

```powershell
& "e:\Agent\Simple_AI_Assistant\.venv\Scripts\python.exe" -c "import sys; sys.path.append('e:/Agent/Simple_AI_Assistant'); import os, rag; os.remove(rag.VECTOR_STORE_FILE) if os.path.exists(rag.VECTOR_STORE_FILE) else None; rag.chunks = rag.load_chunks(); print(f'Successfully re-indexed {len(rag.chunks)} chunks!')"
```

*(Note: Requires Ollama running with `nomic-embed-text` installed).*

---

## Testing Semantic Retrieval

To test retrieval accuracy for a specific query without running the full chat interface:

```powershell
& "e:\Agent\Simple_AI_Assistant\.venv\Scripts\python.exe" -c "import sys; sys.path.append('e:/Agent/Simple_AI_Assistant'); from rag import test; test('maternity benefits', top_k=2)"
```
