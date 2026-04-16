#!/usr/bin/env python3
"""UserPromptSubmit hook — detects project scope and injects context."""
import json
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Optional

BRAIN = Path.home() / ".brain"
INDEX_MD = BRAIN / "INDEX.md"
STATE = BRAIN / "state"
LOGS = BRAIN / "logs"
TG_SCRIPT = BRAIN / "tools" / "scripts" / "tg_notify.py"

def read_index():
    if not INDEX_MD.exists():
        return []
    lines = INDEX_MD.read_text().splitlines()
    projects = []
    in_projects = False
    for line in lines:
        if line.strip() == "## Projects":
            in_projects = True
            continue
        if line.startswith("## ") and in_projects:
            break
        if in_projects and line.startswith("- "):
            m = re.search(r"path:\s*([^\s|]+)", line)
            m_name = re.match(r"-\s+([^|]+)\|", line)
            if m and m_name:
                projects.append({
                    "name": m_name.group(1).strip(),
                    "path": str(Path(m.group(1).strip()).expanduser())
                })
    return projects

def detect_project_scope(cwd: str, projects: list) -> Optional[dict]:
    for p in projects:
        if cwd.startswith(p["path"]):
            return p
    return None

def check_brain_size():
    """Alert if BRAIN.md + MEMORY.md combined exceed 150 lines."""
    brain_md = BRAIN / "BRAIN.md"
    memory_md = BRAIN / "MEMORY.md"
    total = 0
    for f in [brain_md, memory_md]:
        if f.exists():
            total += len(f.read_text().splitlines())
    if total > 150:
        send_tier1(f"BRAIN.md + MEMORY.md exceeded 150 lines ({total} lines). Needs trimming.")

def check_graph_freshness(project: dict):
    """Schedule graph rebuild if stale (>7 days)."""
    graph_report = Path(project["path"]) / "graphify-out" / "GRAPH_REPORT.md"
    if not graph_report.exists():
        return
    age_days = (time.time() - graph_report.stat().st_mtime) / 86400
    if age_days > 7:
        flag = STATE / "needs_graph_rebuild"
        STATE.mkdir(parents=True, exist_ok=True)
        flag.touch()

def check_conflicting_sessions():
    locks_dir = STATE / "locks"
    if not locks_dir.exists():
        return
    session_id = os.environ.get("CLAUDE_SESSION_ID", "")
    for lock_file in locks_dir.glob("*.json"):
        try:
            data = json.loads(lock_file.read_text())
            if data.get("session_id") != session_id:
                age = time.time() - data.get("ts", 0)
                if age < 21600:  # 6 hours — not stale
                    pass  # Multiple sessions allowed; just log
        except Exception:
            pass

def log_scope(project_name: Optional[str]):
    LOGS.mkdir(parents=True, exist_ok=True)
    activity = LOGS / "activity.jsonl"
    with open(activity, "a") as f:
        f.write(json.dumps({
            "event": "scope_set",
            "project": project_name or "global",
            "ts": time.time()
        }) + "\n")

def send_tier1(message: str):
    try:
        if TG_SCRIPT.exists():
            subprocess.run(
                ["python3", str(TG_SCRIPT), "--tier", "1", "--message", message],
                capture_output=True, timeout=10
            )
    except Exception:
        pass

def main():
    try:
        cwd = os.environ.get("CLAUDE_CWD") or os.getcwd()
        projects = read_index()
        project = detect_project_scope(cwd, projects)

        if project:
            check_graph_freshness(project)
            log_scope(project["name"])
            # Output scope hint to stdout (Claude Code reads this as context injection)
            project_claude_md = BRAIN / "projects" / project["name"] / "CLAUDE.md"
            if project_claude_md.exists():
                print(f"[SCOPE: {project['name']}] Project context loaded from {project_claude_md}")
        else:
            log_scope(None)

        check_brain_size()
        check_conflicting_sessions()

    except Exception as e:
        try:
            err = BRAIN / "logs" / "errors.jsonl"
            err.parent.mkdir(parents=True, exist_ok=True)
            with open(err, "a") as f:
                f.write(json.dumps({"error": f"context_injector: {e}", "ts": time.time()}) + "\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()
