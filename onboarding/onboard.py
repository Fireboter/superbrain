#!/usr/bin/env python3
"""SuperBrain Onboarding — 7-question interactive setup."""
from __future__ import annotations
import argparse
import os
import re
import subprocess
from pathlib import Path
from typing import List, Optional

def ask(question: str, options: Optional[List[str]] = None, default: str = "") -> str:
    print(f"\n{question}")
    if options:
        for opt in options:
            print(f"  {opt}")
    if default:
        prompt = f"  → [{default}]: "
    else:
        prompt = "  → "
    try:
        answer = input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        answer = ""
    return answer or default

def update_brain_md(brain_dir: Path, section: str, key: str, value: str):
    brain_md = brain_dir / "BRAIN.md"
    content = brain_md.read_text()
    pattern = rf"(# \[{re.escape(section)}\][^\n]*\n)"
    # Find the section and insert/update key
    if f"{key}:" in content:
        content = re.sub(rf"{re.escape(key)}:.*", f"{key}: {value}", content)
    else:
        content = re.sub(pattern, rf"\g<1>{key}: {value}\n", content, count=1)
    brain_md.write_text(content)

def update_index_md(brain_dir: Path, section: str, line: str):
    index_md = brain_dir / "INDEX.md"
    content = index_md.read_text()
    # Replace CONFIGURE_AT_INSTALL lines in the relevant section
    lines = content.splitlines()
    in_section = False
    result = []
    for l in lines:
        if l.strip() == f"## {section}":
            in_section = True
        elif l.startswith("## ") and in_section:
            in_section = False
        if in_section and "CONFIGURE_AT_INSTALL" in l:
            result.append(line)
        else:
            result.append(l)
    index_md.write_text("\n".join(result) + "\n")

def write_env(brain_dir: Path, key: str, value: str):
    env_file = brain_dir / ".env"
    env = {}
    if env_file.exists():
        for l in env_file.read_text().splitlines():
            if "=" in l:
                k, _, v = l.partition("=")
                env[k.strip()] = v.strip()
    env[key] = value
    env_file.write_text("\n".join(f"{k}={v}" for k, v in env.items()) + "\n")
    # Ensure .env is in gitignore
    gitignore = brain_dir / ".gitignore"
    if gitignore.exists() and ".env" not in gitignore.read_text():
        with open(gitignore, "a") as f:
            f.write("\n.env\n")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--brain-dir", type=str, default=str(Path.home() / ".brain"))
    args = parser.parse_args()
    brain_dir = Path(args.brain_dir)

    print("\n" + "=" * 50)
    print("🧠 SuperBrain Onboarding")
    print("=" * 50)
    print("7 quick questions to personalize your brain.")
    print("Press Enter to accept defaults.\n")

    # Q1 — Main use case
    q1 = ask(
        "Q1. What is your main use case?",
        ["[1] Software development", "[2] Research", "[3] Business / productivity",
         "[4] Creative work", "[5] Mixed / everything"],
        default="1"
    )
    use_case_map = {"1": "software development", "2": "research",
                    "3": "business/productivity", "4": "creative", "5": "mixed"}
    use_case = use_case_map.get(q1, "software development")

    # Q2 — Languages and frameworks
    q2 = ask(
        "Q2. What languages or frameworks do you use? (comma-separated, or Enter to skip)",
        default=""
    )

    # Q3 — Telegram bot
    q3 = ask(
        "Q3. Set up Telegram notifications? (y/n)",
        default="n"
    )
    if q3.lower() == "y":
        bot_token = ask("  Paste your Telegram bot token:", default="")
        chat_id = ask("  Paste your Telegram chat ID:", default="")
        thread_id = ask("  Forum topic thread ID (or Enter to skip):", default="")
        if bot_token and chat_id:
            write_env(brain_dir, "TELEGRAM_BOT_TOKEN", bot_token)
            write_env(brain_dir, "TELEGRAM_CHAT_ID", chat_id)
            if thread_id:
                write_env(brain_dir, "TELEGRAM_THREAD_ID", thread_id)
            update_index_md(brain_dir, "Telegram",
                f"- configured: yes | thread: {thread_id or 'none'} | quiet_hours: none")
            print("  ✅ Telegram configured.")

    # Q4 — Quiet hours
    q4 = ask(
        "Q4. Quiet hours? (no non-critical messages during these hours)\n  Format: HH:MM-HH:MM, e.g. 23:00-08:00 | or Enter to skip",
        default=""
    )
    if q4 and re.match(r"\d{2}:\d{2}-\d{2}:\d{2}", q4):
        start, end = q4.split("-")
        write_env(brain_dir, "QUIET_HOURS_START", start)
        write_env(brain_dir, "QUIET_HOURS_END", end)
        print(f"  ✅ Quiet hours set: {q4}")

    # Q5 — Verification style
    q5 = ask(
        "Q5. Verification style?",
        ["[1] Screenshots (computer MCP)", "[2] Tests (pytest/jest)", "[3] Both", "[4] Minimal"],
        default="3"
    )
    verify_map = {"1": "screenshots", "2": "tests", "3": "both", "4": "minimal"}
    verify_style = verify_map.get(q5, "both")

    # Q6 — Multi-machine sync
    q6 = ask(
        "Q6. Sync brain across machines via private git? (y/n)",
        default="n"
    )
    if q6.lower() == "y":
        remote_url = ask("  Paste your private git remote URL (ssh or https):", default="")
        if remote_url:
            try:
                subprocess.run(["git", "-C", str(brain_dir), "remote", "add", "origin", remote_url],
                               capture_output=True, check=True)
                print(f"  ✅ Remote set: {remote_url}")
                push = ask("  Push initial commit now? (y/n)", default="y")
                if push.lower() == "y":
                    subprocess.run(["git", "-C", str(brain_dir), "push", "-u", "origin", "main"],
                                   capture_output=True)
            except Exception as e:
                print(f"  ⚠️  Could not set remote: {e}. Set it manually: git remote add origin [url]")

    # Q7 — Research topics
    print("\nQ7. Any recurring research topics? (one per line, blank to finish)")
    print("  Examples: 'Claude Code new features weekly', 'AI agent papers monthly'")
    topics = []
    while True:
        t = input("  → ").strip()
        if not t:
            break
        topics.append(t)

    # Write collected answers to config files
    brain_md = brain_dir / "BRAIN.md"
    content = brain_md.read_text()
    content = content.replace("CONFIGURE_AT_INSTALL", "configured")
    brain_md.write_text(content)

    # Update research topics
    if topics:
        topics_file = brain_dir / "agents" / "researcher" / "topics.md"
        existing = topics_file.read_text() if topics_file.exists() else ""
        with open(topics_file, "a") as f:
            for t in topics:
                freq_match = re.search(r"\b(daily|weekly|monthly)\b", t, re.I)
                freq = freq_match.group(1).lower() if freq_match else "weekly"
                topic_clean = re.sub(r"\b(daily|weekly|monthly)\b", "", t, flags=re.I).strip()
                f.write(f"- {topic_clean} | {freq} | user-configured\n")
        print(f"  ✅ Added {len(topics)} research topic(s).")

    # Summary
    print("\n" + "=" * 50)
    print("✅ Onboarding complete!")
    print(f"   Use case: {use_case}")
    print(f"   Languages: {q2 or 'not set'}")
    print(f"   Telegram: {'configured' if q3.lower() == 'y' else 'not set'}")
    print(f"   Quiet hours: {q4 or 'none'}")
    print(f"   Verification: {verify_style}")
    print(f"   Sync: {'configured' if q6.lower() == 'y' else 'local only'}")
    print(f"   Research topics: {len(topics)}")
    print("")
    print("Customize further: edit ~/.brain/BRAIN.md")
    print("=" * 50)

if __name__ == "__main__":
    main()
