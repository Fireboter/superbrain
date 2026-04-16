#!/usr/bin/env python3
"""PostToolUse hook — runs after every tool call. Always silent."""
import json
import os
import time
from pathlib import Path

BRAIN = Path.home() / ".brain"
ACTIVITY_LOG = BRAIN / "logs" / "activity.jsonl"
ERRORS_LOG = BRAIN / "logs" / "errors.jsonl"
CACHE_DIR = BRAIN / "state" / "cache"
LOCKS_DIR = BRAIN / "state" / "locks"
STATE_DIR = BRAIN / "state"

def log_activity(event: dict):
    ACTIVITY_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(ACTIVITY_LOG, "a") as f:
        f.write(json.dumps({**event, "ts": time.time()}) + "\n")

def log_error(msg: str):
    ERRORS_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(ERRORS_LOG, "a") as f:
        f.write(json.dumps({"error": msg, "ts": time.time()}) + "\n")

def cleanup_cache():
    if not CACHE_DIR.exists():
        return
    cutoff = time.time() - 3600
    for f in CACHE_DIR.iterdir():
        try:
            if f.is_file() and f.stat().st_mtime < cutoff:
                f.unlink()
        except Exception:
            pass

def cleanup_stale_locks():
    if not LOCKS_DIR.exists():
        return
    cutoff = time.time() - 21600  # 6 hours
    for f in LOCKS_DIR.iterdir():
        try:
            if f.is_file() and f.stat().st_mtime < cutoff:
                f.unlink()
        except Exception:
            pass

def mark_needs_graph_rebuild(tool_input: dict):
    """If a file-writing tool ran, flag this project for graph rebuild."""
    if not tool_input:
        return
    path_str = tool_input.get("file_path") or tool_input.get("path", "")
    if not path_str:
        return
    flag = STATE_DIR / "needs_graph_rebuild"
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    flag.touch()

def main():
    try:
        tool_input = {}
        tool_name = os.environ.get("CLAUDE_TOOL_NAME", "")
        raw = os.environ.get("CLAUDE_TOOL_INPUT", "{}")
        try:
            tool_input = json.loads(raw)
        except Exception:
            pass

        file_writing_tools = {"Write", "Edit", "Bash", "NotebookEdit"}
        if tool_name in file_writing_tools:
            mark_needs_graph_rebuild(tool_input)

        log_activity({"tool": tool_name, "has_input": bool(tool_input)})
        cleanup_cache()
        cleanup_stale_locks()

    except Exception as e:
        try:
            log_error(f"post_tool_cleanup failed: {e}")
        except Exception:
            pass

if __name__ == "__main__":
    main()
