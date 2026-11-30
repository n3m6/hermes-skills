#!/usr/bin/env python3
"""Time one interactive WWX turn: startup apart from per-month deltas.

The REPL prints a literal "\\n> " prompt, so a PTY is the honest surface. One
newline = one month; the delta from sending it to the next prompt is that turn
as the player feels it, screen included.

  python3 scripts/turn_time.py
  python3 scripts/turn_time.py --turns 40 --out ~/tmp/wwx/screens.txt
  python3 scripts/turn_time.py --bin target/ci/wwx --seed 3 --turns 15

Startup alone, no PTY needed:  printf 'quit\\n' | target/ci/wwx play --seed 3
"""
from __future__ import annotations

import argparse
import fcntl
import os
import pty
import re
import select
import signal
import struct
import subprocess
import sys
import termios
import time

PROMPT = b"> "
MONTH = re.compile(r"\u2500\u2500\u2500\u2500 (\d{4}-\d{2})  month (\d+) of")


def winsize(fd: int, rows: int, cols: int) -> None:
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))


def read_to_prompt(fd: int, buf: bytearray, deadline: float) -> bool:
    """Read until the buffer ends with the prompt.

    Suffix-match `CONTAINS` the trailing space: `buf.rstrip().endswith(b"> ")`
    never fires because rstrip eats the very character being matched.
    """
    while True:
        if bytes(buf).endswith(PROMPT):
            return True
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return False
        ready, _, _ = select.select([fd], [], [], min(remaining, 1.0))
        if not ready:
            continue
        try:
            chunk = os.read(fd, 1 << 16)
        except OSError:
            return False
        if not chunk:
            return False
        buf.extend(chunk)


def main() -> int:
    ap = argparse.ArgumentParser(description="time one interactive WWX month")
    ap.add_argument("--bin", default="target/ci/wwx")
    ap.add_argument("--seed", default="3")
    ap.add_argument("--turns", type=int, default=15)
    ap.add_argument("--timeout", type=float, default=180.0, help="per-prompt second budget")
    ap.add_argument("--settle", type=float, default=0.05,
                    help="pause after a prompt before sending the next newline")
    ap.add_argument("--rows", type=int, default=50)
    ap.add_argument("--cols", type=int, default=120)
    ap.add_argument("--out", default=None, help="write every captured screen here")
    args = ap.parse_args()

    master, slave = pty.openpty()
    winsize(slave, args.rows, args.cols)
    env = dict(os.environ, TERM="xterm-256color",
               COLUMNS=str(args.cols), LINES=str(args.rows))
    proc = subprocess.Popen(
        [args.bin, "play", "--seed", args.seed],
        stdin=slave, stdout=slave, stderr=slave,
        env=env, close_fds=True, start_new_session=True,
    )
    os.close(slave)

    buf = bytearray()
    screens: list[str] = []
    turns: list[float] = []

    def kill() -> None:
        if proc.poll() is None:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except OSError:
                proc.kill()

    started = time.monotonic()
    if not read_to_prompt(master, buf, started + args.timeout):
        print("no first prompt; tail follows", file=sys.stderr)
        print(bytes(buf).decode("utf-8", "replace")[-2000:], file=sys.stderr)
        kill()
        return 2
    startup = time.monotonic() - started
    screens.append(bytes(buf).decode("utf-8", "replace"))
    buf.clear()

    for i in range(args.turns):
        time.sleep(args.settle)
        t = time.monotonic()
        os.write(master, b"\n")
        if not read_to_prompt(master, buf, t + args.timeout):
            print(f"turn {i + 1}: no prompt within {args.timeout:.0f}s; tail follows",
                  file=sys.stderr)
            print(bytes(buf).decode("utf-8", "replace")[-2000:], file=sys.stderr)
            break
        turns.append(time.monotonic() - t)
        screens.append(bytes(buf).decode("utf-8", "replace"))
        buf.clear()
        print(f"turn {i + 1}: {turns[-1]:.3f}s", flush=True)

    try:
        os.write(master, b"quit\n")
    except OSError:
        pass
    try:
        proc.wait(timeout=30)
    except subprocess.TimeoutExpired:
        kill()

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            for i, screen in enumerate(screens):
                fh.write(f"===== screen {i} =====\n{screen}\n")

    if not turns:
        return 2
    ordered = sorted(turns)
    median = ordered[len(ordered) // 2]
    print(f"\nstartup to first prompt: {startup:.2f}s")
    print(f"{len(turns)} turns: min {min(turns):.2f}s  median {median:.2f}s  "
          f"mean {sum(turns) / len(turns):.2f}s  max {max(turns):.2f}s  "
          f"total {sum(turns):.2f}s")
    months = [m.group(0) for s in screens for m in [MONTH.search(s)] if m]
    if months:
        print(f"first screen: {months[0]}\nlast screen:  {months[-1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
