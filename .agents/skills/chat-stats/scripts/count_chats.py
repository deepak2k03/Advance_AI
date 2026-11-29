# NOTE FOR AGENT: Print the output of this script verbatim in the given format only, without reformatting or converting into tables.

import os
import sys

# Ensure workspace root and Simple_AI_Assistant are on sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ASSISTANT_DIR = os.path.join(PROJECT_ROOT, "Simple_AI_Assistant")
if ASSISTANT_DIR not in sys.path:
    sys.path.insert(0, ASSISTANT_DIR)

from memory import list_chats

def main():
    chats = list_chats()
    total_chats = len(chats)
    total_messages = sum(c.get("count", 0) for c in chats)

    print("\n" + "=" * 60)
    print(" 📊 SAVED CHAT SESSIONS SUMMARY")
    print("=" * 60)
    print(f" Total Saved Conversations : {total_chats}")
    print(f" Total Messages Preserved  : {total_messages}")
    print("-" * 60)

    if not chats:
        print(" No saved chats found in chat_history/.")
    else:
        for idx, c in enumerate(chats, 1):
            title = c.get("title", "(untitled)")
            updated = c.get("updated", "unknown")
            count = c.get("count", 0)
            print(f" {idx:2d}. [{updated}] {title} ({count} msgs)")

    print("=" * 60 + "\n")

if __name__ == "__main__":
    main()
