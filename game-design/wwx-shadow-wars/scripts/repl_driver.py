#!/usr/bin/env python3
"""Drive the WWX REPL in a detached tmux session.

Prompt detection assumes the REPL prompt is a bare `>` on its own line (verify on the
first live screen). Snapshots are written under ./snaps/ next to this checkout of the
driver's working copy.

Usage:
  python3 repl_driver.py start <command to run>
  python3 repl_driver.py send <line> [<line> ...]
  python3 repl_driver.py cap [N]
  python3 repl_driver.py snap <name>
  python3 repl_driver.py alive
  python3 repl_driver.py kill

Set WWX_TMUX to use a named session (default: wwxplay). Keep the session alive for the
whole run; killing the driver never kills the game, so `kill` the session explicitly.
"""
import os
import re
import subprocess
import sys
import time

SESSION = os.environ.get("WWX_TMUX", "wwxplay")
BASE = os.path.dirname(os.path.abspath(__file__))
SNAPS = os.path.join(BASE, "snaps")
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\x1b[()][A-Za-z0-9]")
PROMPT = re.compile(r"^\s*>\s?$")


def tmux(*args, check=True):
    return subprocess.run(["tmux", *args], capture_output=True, text=True, check=check)


def pane():
    r = tmux("capture-pane", "-p", "-J", "-t", SESSION, "-S", "-2000")
    return ANSI.sub("", r.stdout).rstrip("\n")


def last_line(text):
    for line in reversed(text.splitlines()):
        if line.strip():
            return line.rstrip()
    return ""


def wait_ready(timeout=90.0):
    """Wait until the prompt is the last non-empty line and the pane is stable."""
    deadline = time.time() + timeout
    prev = None
    stable = 0.0
    while time.time() < deadline:
        p = pane()
        if PROMPT.match(last_line(p)):
            if p == prev:
                stable += 0.25
                if stable >= 0.5:
                    return p
            else:
                stable = 0.0
        prev = p
        time.sleep(0.25)
    return pane()


def start(cmd):
    if tmux("has-session", "-t", SESSION, check=False).returncode == 0:
        tmux("kill-session", "-t", SESSION)
    tmux("new-session", "-d", "-s", SESSION, "-x", "110", "-y", "50")
    tmux("send-keys", "-t", SESSION, cmd, "C-m")
    return wait_ready(180)


def send_line(line, timeout=120.0):
    tmux("send-keys", "-t", SESSION, "-l", line)
    tmux("send-keys", "-t", SESSION, "Enter")
    return wait_ready(timeout)


def main():
    os.makedirs(SNAPS, exist_ok=True)
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    what = sys.argv[1]
    if what == "start":
        print(start(" ".join(sys.argv[2:])))
    elif what == "send":
        lines = sys.argv[2:] or [""]
        for line in lines:
            send_line(line)
            print("=== after: %r ===" % line)
            print(pane())
    elif what == "cap":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 120
        print("\n".join(pane().splitlines()[-n:]))
    elif what == "snap":
        path = os.path.join(SNAPS, "%s.txt" % sys.argv[2])
        with open(path, "w") as f:
            f.write(pane() + "\n")
        print(path)
    elif what == "alive":
        sys.exit(0 if tmux("has-session", "-t", SESSION, check=False).returncode == 0 else 1)
    elif what == "kill":
        tmux("kill-session", "-t", SESSION, check=False)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
