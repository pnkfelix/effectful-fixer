#!/usr/bin/env python3
"""PreToolUse guard for Bash: this project writes to its own repository only.

Denies a command that commits, pushes, or writes through the GitHub API
anywhere but pnkfelix/effectful-fixer. See CLAUDE.md, "Write only here".
It reads the command's text, so it is a seat belt, not a wall: a command
built to dodge it will dodge it.
"""
import json, os, re, subprocess, sys

OWN = "pnkfelix/effectful-fixer"
WRITES = r"\bgit\b[^|;&\n]*\b(push|commit|merge|rebase|cherry-pick|revert|am|apply|tag|reset)\b"


def deny(why):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason":
            why + " This project writes only to " + OWN + " (CLAUDE.md). "
            "A request for another team goes in this repo's docs/requests/."}}))
    sys.exit(0)


def repo_of(path):
    try:
        url = subprocess.run(["git", "-C", path, "remote", "get-url", "origin"],
                             capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        return None
    m = re.search(r"github\.com[:/]+([^/]+/[^/\s]+?)(?:\.git)?/?$", url)
    return m.group(1) if m else (url or None)


def main():
    data = json.load(sys.stdin)
    cmd = (data.get("tool_input") or {}).get("command") or ""
    cwd = data.get("cwd") or os.getcwd()

    if re.search(WRITES, cmd):
        dirs = [cwd]
        for m in re.finditer(r"(?:\bcd\s+|\s-C\s+|--git-dir[= ]|--work-tree[= ])"
                             r"(\"[^\"]+\"|'[^']+'|[^\s;&|)]+)", cmd):
            d = os.path.expanduser(m.group(1).strip("\"'"))
            dirs.append(d if os.path.isabs(d) else os.path.join(cwd, d))
        for d in dirs:
            r = repo_of(d)
            if r != OWN:
                deny("Refused: a git write in %s (%s)." % (d, r or "no repository"))
        # a push to a URL or a second remote, rather than origin
        if re.search(r"\bgit\b[^|;&\n]*\bpush\b[^|;&\n]*(https?://|git@)", cmd) and OWN not in cmd:
            deny("Refused: a push to a URL that is not this repository.")
        if re.search(r"\bgit\b[^|;&\n]*\bremote\s+(add|set-url)\b", cmd):
            deny("Refused: changing remotes in the same command as a git write.")

    if re.search(r"\bgh\s+api\b", cmd):
        writing = re.search(r"(-X|--method)[= ]*(POST|PUT|PATCH|DELETE)\b|\s(-f|-F|--field|--raw-field|--input)\b", cmd, re.I)
        reading = re.search(r"(-X|--method)[= ]*GET\b", cmd, re.I)
        if writing and not reading:
            for m in re.finditer(r"\brepos/([^/\s'\"]+/[^/\s'\"]+)", cmd):
                if m.group(1).lower() != OWN:
                    deny("Refused: a GitHub API write to %s." % m.group(1))
            if re.search(r"\b(user|orgs/[^/\s]+)/repos\b", cmd):
                deny("Refused: creating a repository.")
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)
