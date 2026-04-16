#!/usr/bin/env python3
"""Telegram notification helper — significance-tier-aware with rate limiting."""
import argparse
import json
import os
import time
from pathlib import Path

import urllib.request
import urllib.parse

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

BRAIN = Path.home() / ".brain"
STATE = BRAIN / "state"
THROTTLE_FILE = STATE / "tg_throttle.json"
TIER3_BATCH = STATE / "tier3_batch.json"
ENV_FILE = BRAIN / ".env"
BRAIN_MD = BRAIN / "BRAIN.md"

MAX_PER_HOUR = 10

def load_env() -> dict:
    env = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, _, v = line.partition("=")
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env

def get_config() -> dict:
    env = load_env()
    token = env.get("TELEGRAM_BOT_TOKEN", "")
    thread_id = env.get("TELEGRAM_THREAD_ID", "")
    chat_id = env.get("TELEGRAM_CHAT_ID", "")
    quiet_start = env.get("QUIET_HOURS_START", "")
    quiet_end = env.get("QUIET_HOURS_END", "")
    return {
        "token": token, "thread_id": thread_id, "chat_id": chat_id,
        "quiet_start": quiet_start, "quiet_end": quiet_end
    }

def is_quiet_hours(config: dict) -> bool:
    if not config.get("quiet_start") or not config.get("quiet_end"):
        return False
    try:
        from datetime import datetime
        now = datetime.now()
        current = now.hour * 60 + now.minute
        qs = config["quiet_start"].split(":")
        qe = config["quiet_end"].split(":")
        start_min = int(qs[0]) * 60 + int(qs[1])
        end_min = int(qe[0]) * 60 + int(qe[1])
        if start_min <= end_min:
            return start_min <= current < end_min
        else:
            return current >= start_min or current < end_min
    except Exception:
        return False

def check_rate_limit() -> bool:
    """Return True if allowed to send (under rate limit)."""
    STATE.mkdir(parents=True, exist_ok=True)
    throttle = {"sends": []}
    if THROTTLE_FILE.exists():
        try:
            throttle = json.loads(THROTTLE_FILE.read_text())
        except Exception:
            pass
    now = time.time()
    window = 3600  # 1 hour
    throttle["sends"] = [t for t in throttle["sends"] if now - t < window]
    if len(throttle["sends"]) >= MAX_PER_HOUR:
        return False
    throttle["sends"].append(now)
    THROTTLE_FILE.write_text(json.dumps(throttle))
    return True

def add_to_tier3_batch(message: str):
    STATE.mkdir(parents=True, exist_ok=True)
    batch = []
    if TIER3_BATCH.exists():
        try:
            batch = json.loads(TIER3_BATCH.read_text())
        except Exception:
            pass
    batch.append(message)
    TIER3_BATCH.write_text(json.dumps(batch))

def send_telegram(token: str, chat_id: str, message: str, thread_id: str = "") -> bool:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown"
    }
    if thread_id:
        payload["message_thread_id"] = int(thread_id)

    if HAS_REQUESTS:
        try:
            r = requests.post(url, json=payload, timeout=10)
            return r.status_code == 200
        except Exception:
            return False

    # urllib fallback (no external deps required)
    try:
        data = urllib.parse.urlencode(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200
    except Exception:
        return False

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tier", type=int, required=True, choices=[1, 2, 3, 4])
    parser.add_argument("--message", type=str, required=True)
    args = parser.parse_args()

    tier = args.tier
    message = args.message

    # Tier 4 = silent always
    if tier == 4:
        return

    config = get_config()
    if not config["token"] or not config["chat_id"]:
        return  # Telegram not configured

    # Tier 3 = batch at session end (queue and exit)
    if tier == 3:
        add_to_tier3_batch(message)
        return

    # Tier 1 = always send (bypass quiet hours and rate limits)
    if tier == 1:
        send_telegram(config["token"], config["chat_id"], f"🔴 *CRITICAL*\n{message}", config["thread_id"])
        return

    # Tier 2 = send if not in quiet hours and under rate limit
    if is_quiet_hours(config):
        add_to_tier3_batch(f"[queued from quiet hours] {message}")
        return
    if not check_rate_limit():
        add_to_tier3_batch(f"[rate-limited] {message}")
        return
    send_telegram(config["token"], config["chat_id"], f"🔵 {message}", config["thread_id"])

if __name__ == "__main__":
    main()
