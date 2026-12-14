#!/usr/bin/env python3
"""Fetch, de-duplicate and keyword-score a Paradox dev-diary corpus from Steam.

Usage:
  python3 fetch_dev_diaries.py --game V3=529340 --game ESP=1670650 \
      --out ~/tmp/tech-trees/corpus --terms paradig,technology,research

Writes <out>/<GAME>/DD###.txt (one per unique TITLE, longest body wins; parts of a
multi-part diary that share one number get DD###-2.txt, DD###-3.txt ...),
<out>/<GAME>/_index.tsv (num, date, title, size) and prints a ranked table.
No API key. maxlength=0 returns the full BBCode body.

Notes baked in from experience:
  - Older Paradox announcements (pre-2021) are truncated teasers on Steam; the
    script flags bodies under 1500 chars so a "top hit" that is a teaser is
    visible rather than mistaken for a thin system.
  - Never grep these files downstream: patch notes land as one enormous line.
"""
import argparse
import html
import json
import os
import re
import time
import urllib.request


def strip_bb(s: str) -> str:
    s = re.sub(r"\[img\].*?\[/img\]", " ", s, flags=re.S | re.I)
    s = re.sub(r"\[/?[^\]]{1,40}\]", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def fetch(appid: int):
    url = ("https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/"
           f"?appid={appid}&count=2000&maxlength=0&format=json")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=60)).get("appnews", {}).get("newsitems", [])


def build(tag: str, appid: int, out: str):
    items = fetch(appid)
    best = {}
    for it in items:
        title = re.sub(r"\s+", " ", it.get("title", "")).strip()
        key = re.sub(r"[^a-z0-9]+", "", title.lower())[:90]
        body = strip_bb(it.get("contents", ""))
        if key not in best or len(body) > len(best[key]["body"]):
            best[key] = {"title": title, "body": body, "date": it.get("date", 0)}
    d = os.path.join(out, tag)
    os.makedirs(d, exist_ok=True)
    rows = []
    for i, v in enumerate(sorted(best.values(), key=lambda x: x["date"])):
        m = re.search(r"dev diary\s*#?\s*(\d+)", v["title"], re.I)
        num = m.group(1) if m else f"x{i:03d}"
        date = time.strftime("%Y-%m-%d", time.gmtime(v["date"]))
        # Multi-part diaries share one number ("DD#93 ... Part 1" / "Part 2").
        # Naming every part DD###.txt silently overwrote the earlier part.
        path = os.path.join(d, f"DD{num}.txt")
        npart = 2
        while os.path.exists(path):
            path = os.path.join(d, f"DD{num}-{npart}.txt")
            npart += 1
        with open(path, "w") as f:
            f.write(f"TITLE: {v['title']}\nDATE: {date}\n\n{v['body']}\n")
        rows.append((num, date, v["title"], len(v["body"]), path))
    with open(os.path.join(d, "_index.tsv"), "w") as f:
        for r in rows:
            f.write("\t".join(str(x) for x in r[:4]) + "\n")
    print(f"{tag}: {len(items)} raw -> {len(rows)} unique -> {d}")
    return d, rows


def score(d: str, rows, terms):
    scored = []
    for num, date, title, size, path in rows:
        txt = open(path, errors="ignore").read().lower()
        hits = sum(txt.count(t.lower()) for t in terms)
        if hits:
            scored.append((hits, date, num, size, title, path))
    scored.sort(reverse=True)
    print(f"  {'hits':>5} {'date':10} {'file':10} {'size':>7}  title")
    for h, dt, num, size, title, path in scored[:22]:
        flag = "  <-- teaser?" if size < 1500 else ""
        print(f"  {h:5d} {dt:10} {os.path.basename(path):10} {size:7d}  {title[:80]}{flag}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", action="append", required=True,
                    help="TAG=APPID, repeatable (e.g. V3=529340)")
    ap.add_argument("--out", default=os.path.expanduser("~/tmp/dev-diaries"))
    ap.add_argument("--terms", default="technology,research,innovation",
                    help="comma-separated scoring terms")
    a = ap.parse_args()
    terms = [t for t in a.terms.split(",") if t]
    for spec in a.game:
        tag, appid = spec.split("=", 1)
        d, rows = build(tag.strip(), int(appid), a.out)
        if terms:
            score(d, rows, terms)


if __name__ == "__main__":
    main()
