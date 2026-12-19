"""Fail if code that runs by itself, or known injected code, is in the repo.

Run: python scripts/check_injected_code.py
It only reads files. It never runs them.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SELF = Path(__file__).resolve()
PATTERNS = {
    "VS Code task that starts when the folder opens": rb'"runOn"\s*:\s*"folderOpen"',
    "VS Code automatic tasks turned on": rb'"task\.allowAutomaticTasks"\s*:\s*(true|"on")',
    "code fetched from a blockchain address": rb"ethplorer\.io|ethereum\.publicnode\.com|api\.trongrid\.io|bsc-dataseed|aptoslabs\.com",
    "code hidden behind a long run of spaces or tabs": rb"[ \t]{200,}\S",
}
BAD_NAMES = re.compile(r"(^|/)(\.vscode/(ini|inj|init)|config\.bat|temp_(auto|interactive)_push\.bat)$")
TEXT = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".json", ".yml", ".yaml", ".bat", ".sh", ".ps1", ".toml", ""}


def main() -> int:
    files = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True
    ).stdout.decode().split("\0")
    problems = []
    for name in filter(None, files):
        path = ROOT / name
        if path.resolve() == SELF or not path.is_file():
            continue
        if BAD_NAMES.search(name):
            problems.append(f"{name}: file name used by known malware")
        if path.suffix.lower() in TEXT:
            data = path.read_bytes()
            problems += [f"{name}: {why}" for why, rx in PATTERNS.items() if re.search(rx, data)]
    for line in problems:
        print("FOUND", line)
    print("Failed: do not open this folder in VS Code." if problems else "OK: no injected code found.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
