#!/usr/bin/env python3
"""Stop hook — runs when agent finishes a session."""
import json
import os
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

BRAIN = Path.home() / ".brain"
LOGS = BRAIN / "logs"
STATE = BRAIN / "state"
ARCHIVE_LOGS = BRAIN / "archive" / "logs"
TG_SCRIPT = BRAIN / "tools" / "scripts" / "tg_notify.py"

def archive_session_log():
    sessions_dir = LOGS / "sessions"
    now = datetime.now()
    dest = ARCHIVE_LOGS / "sessions" / now.strftime("%Y/%m")
    # Move any .log or .jsonl files from today to archive (older than 1h)
    if not sessions_dir.exists():
        return
    cutoff = time.time() - 3600
    for f in sessions_dir.glob("*.jsonl"):
        try:
            if f.stat().st_mtime < cutoff:
                dest.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f), str(dest / f.name))
        except Exception:
            pass

def run_graphify_if_needed():
    flag = STATE / "needs_graph_rebuild"
    if not flag.exists():
        return
    try:
        result = subprocess.run(
            ["python3", "-c",
             "from graphify.watch import _rebuild_code; from pathlib import Path; _rebuild_code(Path('.'))"],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            flag.unlink(missing_ok=True)
    except Exception:
        pass

def clear_cache():
    cache = STATE / "cache"
    if cache.exists():
        try:
            shutil.rmtree(str(cache))
            cache.mkdir(exist_ok=True)
        except Exception:
            pass

def send_tier3_summary():
    """Send batched Tier 3 Telegram notification at session end."""
    batch_file = STATE / "tier3_batch.json"
    if not batch_file.exists():
        return
    try:
        items = json.loads(batch_file.read_text())
        if not items:
            return
        msg = "Session wrap: " + " | ".join(items[:5])
        if TG_SCRIPT.exists():
            subprocess.run(
                ["python3", str(TG_SCRIPT), "--tier", "3", "--message", msg],
                capture_output=True, timeout=10
            )
        batch_file.unlink(missing_ok=True)
    except Exception:
        pass

def git_commit_if_modified():
    """Auto-commit any modified tracked files in ~/.brain/"""
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True, text=True, cwd=str(BRAIN), timeout=10
        )
        if result.stdout.strip():
            subprocess.run(
                ["git", "add", "-A"],
                capture_output=True, cwd=str(BRAIN), timeout=10
            )
            subprocess.run(
                ["git", "commit", "-m", f"brain: auto-save session {datetime.now().strftime('%Y-%m-%d %H:%M')} (auto)"],
                capture_output=True, cwd=str(BRAIN), timeout=10
            )
    except Exception:
        pass

def main():
    try:
        archive_session_log()
        run_graphify_if_needed()
        clear_cache()
        git_commit_if_modified()
        send_tier3_summary()
    except Exception as e:
        try:
            err_log = BRAIN / "logs" / "errors.jsonl"
            err_log.parent.mkdir(parents=True, exist_ok=True)
            with open(err_log, "a") as f:
                f.write(json.dumps({"error": f"session_close: {e}", "ts": time.time()}) + "\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()
