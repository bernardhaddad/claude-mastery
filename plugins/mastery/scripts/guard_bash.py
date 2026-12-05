#!/usr/bin/env python3
"""PreToolUse(Bash) guard: block the handful of commands that must never run here.

Deterministic, so it holds even when the model is sure. Exit 2 = block, and the
message on stderr is shown to Claude so it can pick another route.
"""

import json
import re
import sys

try:
    cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
except Exception:  # noqa: BLE001 - never break the session over a malformed payload
    sys.exit(0)

# Heredoc bodies are usually data (file contents), not commands: drop them
# before matching. Keep the body when the heredoc feeds something that runs it
# (a shell, ssh, eval, source): there the body is the command. `<<<` is a
# here-string, not a heredoc, so it is never treated as one.
HEREDOC = re.compile(
    r"(?<!<)<<-?(?!<)\s*(['\"]?)(\w+)\1[^\n]*\n.*?\n\s*\2\s*(?=\n|$)", re.DOTALL
)
RUNS_BODY = re.compile(r"(?<![\w.-])(?:(?:ba|z|da|k|fi)?sh|ssh|eval|source)\b")


def _strip(m: re.Match) -> str:
    # The whole opening line: what comes before `<<` and after the delimiter.
    line_start = cmd.rfind("\n", 0, m.start()) + 1
    opening = cmd[line_start : m.start()] + m.group(0).split("\n", 1)[0]
    # A pipe on the opening line may hand the body to anything: fail closed.
    keep = "|" in opening or RUNS_BODY.search(opening)
    return m.group(0) if keep else " "


cmd = HEREDOC.sub(_strip, cmd)

BLOCKED = [
    (
        r"\bgit\s+push\b[^|;&]*\s--force\b(?!-with-lease)",
        "force-push: use --force-with-lease, and only on a branch you own",
    ),
    (
        r"\bgit\s+push\b[^|;&]*\s-f\b",
        "force-push: use --force-with-lease, and only on a branch you own",
    ),
    (
        r"\bgit\s+(reset\s+--hard|clean\s+-[a-z]*f)",
        "destructive git reset/clean: stash or commit first, then ask",
    ),
    (
        r"\brm\s+-[a-z]*r[a-z]*f?\s+(/|~|\$HOME|\.)(\s|$)",
        "recursive delete of a root, home, or the repo",
    ),
    (
        r"\bgit\s+branch\s+-D\b",
        "branch delete with -D: use -d so unmerged work is protected",
    ),
    (r"\bcurl\b.*\|\s*(sudo\s+)?(ba)?sh\b", "piping a download straight into a shell"),
]
for pattern, why in BLOCKED:
    if re.search(pattern, cmd):
        print(
            f"Blocked by the mastery Bash guard: {why}. Command: {cmd[:200]}",
            file=sys.stderr,
        )
        sys.exit(2)
sys.exit(0)
