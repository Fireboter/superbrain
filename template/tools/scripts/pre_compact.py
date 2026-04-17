"""
pre_compact.py — PreCompact hook for Claude Code.

Runs before Claude Code compacts the context window.
Records a snapshot so the session can resume cleanly after compaction.
Optionally notifies via Telegram if credentials are configured in .env.

Never raises: all failures are caught and silenced so the hook never blocks Claude Code.
"""

import json
import os
import pathlib
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone


def _load_dotenv(dotenv_path: pathlib.Path) -> dict:
    """Minimal .env parser — no third-party deps required."""
    env = {}
    if not dotenv_path.is_file():
        return env
    with dotenv_path.open(encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip()
            # Strip optional surrounding quotes
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                value = value[1:-1]
            env[key] = value
    return env


def _resolve_dotenv() -> dict:
    """
    Try loading .env from common locations:
      1. ~/.brain/.env  (canonical brain location)
      2. ~/.env
    Also merge os.environ so that vars set in the shell take precedence.
    """
    candidates = [
        pathlib.Path.home() / ".brain" / ".env",
        pathlib.Path.home() / ".env",
    ]
    env = {}
    for candidate in candidates:
        env.update(_load_dotenv(candidate))
    # Shell environment wins over .env file values
    env.update({k: v for k, v in os.environ.items()})
    return env


def _write_state(state_dir: pathlib.Path) -> None:
    state_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "event": "pre_compact",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "note": "Context compaction triggered. Claude will summarize; this record marks the event boundary.",
    }
    state_file = state_dir / "last_compact.json"
    with state_file.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)


def _send_telegram(token: str, chat_id: str, text: str, thread_id: str | None = None) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data: dict = {"chat_id": chat_id, "text": text}
    if thread_id:
        data["message_thread_id"] = thread_id
    payload = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    # Short timeout — this is a fire-and-forget notification
    with urllib.request.urlopen(req, timeout=5):
        pass


def main() -> None:
    env = _resolve_dotenv()

    state_dir = pathlib.Path.home() / ".brain" / "state"
    _write_state(state_dir)

    token = env.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = env.get("TELEGRAM_CHAT_ID", "").strip()

    if token and chat_id:
        thread_id = env.get("TELEGRAM_THREAD_ID", "").strip() or None
        _send_telegram(token, chat_id, "\U0001f504 Compacting context...", thread_id)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Never block Claude Code — fail completely silently
        sys.exit(0)
