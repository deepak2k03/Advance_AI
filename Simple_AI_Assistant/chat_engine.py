import os
import json
from types import SimpleNamespace
from openai import OpenAI
from dotenv import load_dotenv

from tools import TOOLS, run_tool
from Utilities.utilities import log

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

def get_client():
    return OpenAI(
        base_url=os.getenv("BASE_URL", "http://127.0.0.1:11434/v1"),
        api_key=os.getenv("API_KEY", "dummy"),
    )

MAX_STEPS = 5

SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are a helpful, humble assistant for Zorvex Technologies employees. "
        "Answer general questions (programming, science, advice) from your own knowledge. "
        "Use get_current_time, get_city_weather and get_user_city only for the current time, the weather, or the user's city. "
        "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, "
        "you MUST first call search_knowledge_base. "
        "Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. "
        "After the answer, cite the source like (leave_policy.txt #3). "
        "If the returned text does not contain the answer, say exactly: I could not find this in the knowledge base. "
        "Keep answers under 100 words."
    ),
}

def build_tool_calls_payload(tool_calls):
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments,
            },
        }
        payload.append(tool_call_dict)
    return payload


def stream_agent_turn(messages, client=None):
    """
    Generator that executes a complete agentic turn (up to MAX_STEPS),
    yielding event dictionaries as steps unfold:
    - {"type": "tool_start", "name": ..., "arguments": ..., "id": ...}
    - {"type": "tool_end", "name": ..., "result": ..., "id": ...}
    - {"type": "chunk", "content": ...}
    - {"type": "done", "content": ...}
    - {"type": "fallback", "content": ...}
    - {"type": "error", "error": ...}
    """
    if client is None:
        client = get_client()

    model_name = os.getenv("MODEL", "qwen3:4b")

    for step in range(MAX_STEPS):
        try:
            stream = client.chat.completions.create(
                model=model_name,
                messages=messages,
                tools=TOOLS,
                stream=True,
            )
        except Exception as e:
            err_msg = f"LLM API Error: {e}"
            log(f"❌ {err_msg}")
            yield {"type": "error", "error": err_msg}
            return

        full_response = ""
        calls = {}

        try:
            for chunk in stream:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta

                if delta.content:
                    full_response += delta.content
                    yield {"type": "chunk", "content": delta.content}

                for tc in (delta.tool_calls or []):
                    obj = calls.setdefault(
                        tc.index,
                        SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")),
                    )
                    if tc.id:
                        obj.id = tc.id
                    if tc.function and tc.function.name:
                        obj.function.name += tc.function.name
                    if tc.function and tc.function.arguments:
                        obj.function.arguments += tc.function.arguments
        except KeyboardInterrupt:
            yield {"type": "error", "error": "Interrupted by user"}
            return
        except Exception as e:
            err_msg = f"Streaming Error: {e}"
            log(f"❌ {err_msg}")
            yield {"type": "error", "error": err_msg}
            return

        calls_list = [calls[key] for key in sorted(calls)]

        # If no tool calls requested, we have our final assistant response
        if not calls_list:
            messages.append({
                "role": "assistant",
                "content": full_response,
            })
            yield {"type": "done", "content": full_response}
            return

        # Model requested one or more tool calls
        log(f"Step {step+1}: model requested {len(calls_list)} tool call(s)")
        messages.append({
            "role": "assistant",
            "content": full_response,
            "tool_calls": build_tool_calls_payload(calls_list),
        })

        for tool_call in calls_list:
            yield {
                "type": "tool_start",
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments,
                "id": tool_call.id,
            }

            result = run_tool(tool_call)

            yield {
                "type": "tool_end",
                "name": tool_call.function.name,
                "result": result,
                "id": tool_call.id,
            }

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            })

    # If MAX_STEPS reached without final answer
    fallback = "Sorry! I couldn't finish this within the step limit."
    messages.append({
        "role": "assistant",
        "content": fallback,
    })
    yield {"type": "fallback", "content": fallback}
