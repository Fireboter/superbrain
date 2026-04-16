#!/usr/bin/env python3
"""SuperBrain CLI — manage your brain from the terminal."""
import argparse
import subprocess
import sys
from pathlib import Path

BRAIN_DIR = Path.home() / ".brain"
REPO_DIR = Path(__file__).parent

def cmd_status():
    print("🧠 SuperBrain Status\n")
    print(f"Brain dir:   {BRAIN_DIR} {'✅' if BRAIN_DIR.exists() else '❌ not installed'}")

    if not BRAIN_DIR.exists():
        print("\nRun ./install.sh to install SuperBrain.")
        return

    brain_md = BRAIN_DIR / "BRAIN.md"
    index_md = BRAIN_DIR / "INDEX.md"
    memory_md = BRAIN_DIR / "MEMORY.md"
    memory_db = BRAIN_DIR / "memory.db"

    brain_lines = len(brain_md.read_text().splitlines()) if brain_md.exists() else 0
    index_lines = len(index_md.read_text().splitlines()) if index_md.exists() else 0
    memory_lines = len(memory_md.read_text().splitlines()) if memory_md.exists() else 0
    total_lines = brain_lines + memory_lines

    print(f"BRAIN.md:    {brain_lines} lines")
    print(f"INDEX.md:    {index_lines} lines")
    print(f"MEMORY.md:   {memory_lines} lines")
    print(f"Combined:    {total_lines}/150 lines {'✅' if total_lines <= 150 else '⚠️  OVER LIMIT'}")
    print(f"memory.db:   {'✅ exists' if memory_db.exists() else '⚠️  not created yet'}")

    # Git status
    result = subprocess.run(
        ["git", "log", "--oneline", "-3"],
        capture_output=True, text=True, cwd=str(BRAIN_DIR)
    )
    if result.returncode == 0 and result.stdout:
        print(f"\nRecent commits:")
        for line in result.stdout.splitlines():
            print(f"  {line}")

def cmd_update():
    print("🔄 Updating SuperBrain...\n")
    result = subprocess.run(["git", "pull"], cwd=str(REPO_DIR))
    if result.returncode != 0:
        print("❌ git pull failed. Check your connection.")
        sys.exit(1)
    print("\nRunning update-only install...")
    if sys.platform == "win32":
        subprocess.run(["powershell", str(REPO_DIR / "install.ps1"), "-UpdateOnly"])
    else:
        subprocess.run(["bash", str(REPO_DIR / "install.sh"), "--update-only"])

def cmd_rollback():
    print("⏪ Rolling back last brain change...\n")
    result = subprocess.run(
        ["git", "log", "--oneline", "-5"],
        capture_output=True, text=True, cwd=str(BRAIN_DIR)
    )
    if result.returncode != 0:
        print("❌ No git history found in ~/.brain/")
        sys.exit(1)
    print("Recent commits:")
    print(result.stdout)
    confirm = input("Revert the most recent commit? [y/N]: ").strip().lower()
    if confirm == "y":
        subprocess.run(["git", "revert", "HEAD", "--no-edit"], cwd=str(BRAIN_DIR))
        print("✅ Rolled back.")
    else:
        print("Cancelled.")

def cmd_log():
    subprocess.run(["git", "log", "--oneline", "-20"], cwd=str(BRAIN_DIR))

def main():
    parser = argparse.ArgumentParser(
        prog="superbrain",
        description="SuperBrain CLI — manage your Claude Code brain"
    )
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("status", help="Show brain status and line counts")
    sub.add_parser("update", help="Update SuperBrain to latest version")
    sub.add_parser("rollback", help="Revert last self-modification")
    sub.add_parser("log", help="Show recent brain modification history")

    args = parser.parse_args()

    if args.command == "status" or args.command is None:
        cmd_status()
    elif args.command == "update":
        cmd_update()
    elif args.command == "rollback":
        cmd_rollback()
    elif args.command == "log":
        cmd_log()

if __name__ == "__main__":
    main()
