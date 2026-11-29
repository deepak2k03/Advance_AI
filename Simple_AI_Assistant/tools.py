from datetime import datetime
import requests
import json
from rag import search
from Utilities.utilities import log
import os
import subprocess
from pathlib import Path

WORKSPACES_ROOT = Path(__file__).resolve().parent / "workspaces"

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S");

# print(get_current_time())

def get_city_weather(city):
    url=f"https://wttr.in/{city}?format=3"
    response=requests.get(url,timeout=10)
    response.raise_for_status() #this will raise HTTP Error if something goes wrong
    return response.text


def get_user_city():
    return "Noida"

def search_knowledge_base(query):
    results = search(query, top_k=2)

    log(f"📚 Knowledge base search: {query}")
    for r in results:
        log(f"   {r['score']:.2f} - {r['source']} #{r['chunk_id']}")

    blocks = []
    for r in results:
        sourceFileName = r['source']
        chunkId = r['chunk_id']
        chunkText = r['text']

        header = f"[{sourceFileName} #{chunkId}]"
        block = f"{header}\n{chunkText}"
        blocks.append(block)

    return "\n\n".join(blocks)

TOOLS=[
    {
        "type":"function",
        "function":{
            "name":"get_current_time",
            "description":"Returns the current date and time as a formatted string.",
            "parameters":{
                "type":"object",
                "properties":{},
            }
        }
    },

    {
        "type":"function",
        "function":{
            "name":"get_city_weather",
            "description":"Returns the current weather for a given city.",
            "parameters":{
                "type":"object",
                "properties":{
                    "city":{
                        "type":"string",
                        "description":"City to get weather for."
                    }
                },
                "required":["city"]    
            }
        }
    },

    {
        "type":"function",
        "function":{
            "name":"get_user_city",
            "description":"Returns the current city where the user lives.",
            "parameters":{
                "type":"object",
                "properties":{},
            }
        }
    },

    {
        "type":"function",
        "function":{
            "name":"search_knowledge_base",
            "description":"Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident "
                          "reports and travel expense policies. Use it for any question about company policies or documents. "
                          "Returns the most relevant passages with their source.",
            "parameters":{
                "type":"object",
                "properties":{
                    "query":{
                        "type":"string",
                        "description":"The user's question, rewritten as short self contained search query.",
                    }
                },
                "required":["query"],
            }
        }
    }
]

FUNCTION_NAME_TO_FUNCTION_MAP={
    "get_current_time":get_current_time,
    "get_city_weather":get_city_weather,
    "get_user_city":get_user_city,
    "search_knowledge_base":search_knowledge_base,
}

def run_tool(tool_call):
    func_name=tool_call.function.name
    func_args={}

    try:
        func_args=json.loads(tool_call.function.arguments or "{}")
        log(f"🔧 {func_name}({func_args})")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result = fn(**func_args)
    except Exception as e:
        result=f"Error while running {func_name} : {e}"

    log(f"   ⤷ {result}")
    return result
    

def _resolve_workspace_path(repo_name: str, relative_path: str = "") -> Path:
    """Keep all file operations strictly inside workspaces/<repo_name>."""
    repo_root = (WORKSPACES_ROOT / repo_name).resolve()
    target = (repo_root / relative_path).resolve()
    if repo_root != target and repo_root not in target.parents:
        raise ValueError(f"Access denied outside workspace: {relative_path}")
    return target


def sync_github_repo(repo_url: str, branch: str = "main") -> str:
    """Clone or pull a GitHub repository into an isolated local workspace folder.

    Args:
        repo_url: HTTPS or SSH GitHub repository URL.
        branch: Git branch name to sync (defaults to main).

    Returns:
        Status message with the local workspace path and latest commit info.
    """
    WORKSPACES_ROOT.mkdir(parents=True, exist_ok=True)
    repo_name = repo_url.rstrip("/").split("/")[-1].removesuffix(".git")
    repo_dir = WORKSPACES_ROOT / repo_name

    try:
        if not (repo_dir / ".git").exists():
            subprocess.run(
                ["git", "clone", "--branch", branch, "--single-branch", repo_url, str(repo_dir)],
                capture_output=True,
                text=True,
                check=True,
                timeout=60,
            )
        else:
            subprocess.run(["git", "-C", str(repo_dir), "fetch", "origin", branch], check=True, timeout=30)
            subprocess.run(["git", "-C", str(repo_dir), "reset", "--hard", f"origin/{branch}"], check=True, timeout=30)

        head = subprocess.run(
            ["git", "-C", str(repo_dir), "log", "-1", "--oneline"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        return f"Synced repo '{repo_name}' at {repo_dir}. Latest commit: {head}"
    except Exception as exc:
        return f"Failed to sync repo: {exc}"


def run_repo_tests(repo_name: str, test_command: str = "pytest") -> str:
    """Run build or test commands inside a synced workspace repository.

    Args:
        repo_name: Name of the repository folder inside workspaces/.
        test_command: Command to run (e.g., 'pytest' or 'g++ -std=c++17 main.cpp -o app.exe && app.exe').

    Returns:
        Exit status and stdout/stderr logs from the test run.
    """
    try:
        repo_dir = _resolve_workspace_path(repo_name)
        if not repo_dir.exists():
            return f"Workspace '{repo_name}' not found. Call sync_github_repo first."

        proc = subprocess.run(
            test_command,
            cwd=str(repo_dir),
            shell=True,
            capture_output=True,
            text=True,
            timeout=60,
        )
        logs = (proc.stdout + "\n" + proc.stderr).strip()
        status = "PASSED" if proc.returncode == 0 else f"FAILED (exit code {proc.returncode})"
        return f"Status: {status}\nLogs:\n{logs[-2500:]}"
    except Exception as exc:
        return f"Test execution error: {exc}"


def read_and_write_repo_doc(
    repo_name: str,
    target_code_file: str,
    doc_file: str = "README.md",
    doc_content: str = "",
) -> str:
    """Read a source code file from the synced repo, or write updated Markdown documentation.

    Args:
        repo_name: Name of the repository folder inside workspaces/.
        target_code_file: Relative path to the source file to inspect (e.g., 'main.cpp').
        doc_file: Relative path to the Markdown file to write (e.g., 'README.md').
        doc_content: If non-empty, writes this Markdown content to doc_file; if empty, returns target_code_file contents.

    Returns:
        Source file content (when reading) or confirmation message (when writing).
    """
    try:
        if not doc_content.strip():
            code_path = _resolve_workspace_path(repo_name, target_code_file)
            if not code_path.exists():
                return f"File not found: {target_code_file}"
            return code_path.read_text(encoding="utf-8")[:6000]

        if not doc_file.endswith(".md"):
            return "Error: Only .md documentation files can be written."

        doc_path = _resolve_workspace_path(repo_name, doc_file)
        doc_path.parent.mkdir(parents=True, exist_ok=True)
        doc_path.write_text(doc_content.strip() + "\n", encoding="utf-8")
        return f"Successfully wrote documentation to {doc_path}"
    except Exception as exc:
        return f"File operation error: {exc}"