#!/usr/bin/env python3
"""Daily maintenance runner — triggered by CronCreate at 02:00.
This is the entry point; it spawns Claude Code to execute agents/maintenance/daily.md."""
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

BRAIN = Path.home() / ".brain"
LOGS = BRAIN / "logs"
ERRORS = BRAIN / "logs" / "errors.jsonl"
HEARTBEAT = BRAIN / "state" / "heartbeats" / "agent_maintenance.json"
TG = BRAIN / "tools" / "scripts" / "tg_notify.py"
DAILY_AGENT = BRAIN / "agents" / "maintenance" / "daily.md"

def log_error(msg: str):
    ERRORS.parent.mkdir(parents=True, exist_ok=True)
    with open(ERRORS, "a") as f:
        f.write(json.dumps({"error": msg, "ts": time.time(), "agent": "maintenance"}) + "\n")

def update_heartbeat(status: str):
    HEARTBEAT.parent.mkdir(parents=True, exist_ok=True)
    HEARTBEAT.write_text(json.dumps({
        "agent": "maintenance",
        "last_run": datetime.now().isoformat(),
        "status": status,
        "ts": time.time()
    }))

def send_tg(tier: int, message: str):
    try:
        if TG.exists():
            subprocess.run(
                [sys.executable, str(TG), "--tier", str(tier), "--message", message],
                capture_output=True, timeout=10
            )
    except Exception:
        pass

def run_maintenance():
    """Execute the maintenance agent via Claude Code CLI."""
    if not DAILY_AGENT.exists():
        log_error(f"maintenance_daily.py: daily.md not found at {DAILY_AGENT}")
        send_tg(1, "Maintenance failed: agents/maintenance/daily.md not found.")
        return False

    prompt = f"""Run the full daily maintenance task list defined in {DAILY_AGENT}.
Execute every step in order. Write the maintenance report to knowledge/wiki/maintenance/{datetime.now().strftime('%Y-%m-%d')}.md.
At the end, send the appropriate Telegram notification based on whether issues were found."""

    # Launch via claude CLI with the brain dir as working directory
    result = subprocess.run(
        ["claude", "--dangerously-skip-permissions", "--print", prompt],
        capture_output=True, text=True, timeout=600,  # 10 min max
        cwd=str(BRAIN)
    )

    if result.returncode != 0:
        error_msg = result.stderr[:500] if result.stderr else "unknown error"
        log_error(f"maintenance_daily: claude returned {result.returncode}: {error_msg}")
        send_tg(2, f"Maintenance agent failed (exit {result.returncode}). Error logged.")
        return False

    return True

def main():
    update_heartbeat("running")
    try:
        success = run_maintenance()
        update_heartbeat("ok" if success else "failed")
    except Exception as e:
        log_error(f"maintenance_daily.py crashed: {e}")
        update_heartbeat("crashed")
        send_tg(2, f"Maintenance agent crashed: {e}")

if __name__ == "__main__":
    main()
