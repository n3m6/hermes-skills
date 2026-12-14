#!/usr/bin/env python3
"""Reflow Steam news bodies into readable paragraphs.

Steam's `contents` field is effectively one enormous line: read_file shows the first
~1 KB and reports truncated_lines, so a full dev diary looks like a three-line file.
This strips BBCode/image markup and splits long lines at sentence boundaries.

Usage:
    python3 reflow_steam_body.py <file.md> [<file.md> ...]

Writes <file>.flow.md next to each input and keeps the first three header lines
(title / game / source) untouched.
"""
import os
import re
import sys

IMG = re.compile(r"\[img[^\]]*\]", re.I)
TAG = re.compile(r"\[/?[a-zA-Z0-9=*\"#.\-]+\]")
HTML = re.compile(r"<[^>]+>")


def reflow(text: str, width: int = 900) -> str:
    text = HTML.sub("", TAG.sub("", IMG.sub("", text)))
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if len(line) <= width:
            out.append(line)
            continue
        buf = ""
        for part in re.split(r"(?<=[.!?])\s+", line):
            if buf and len(buf) + len(part) + 1 > width:
                out.append(buf.strip())
                buf = part
            else:
                buf = (buf + " " + part).strip()
        if buf:
            out.append(buf)
    return "\n\n".join(out)


def main(paths) -> None:
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        header, body = "\n".join(lines[:3]), "\n".join(lines[3:])
        dst = path[:-3] + ".flow.md" if path.endswith(".md") else path + ".flow.md"
        with open(dst, "w", encoding="utf-8") as fh:
            fh.write(header + "\n\n" + reflow(body))
        print(dst, os.path.getsize(dst))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
