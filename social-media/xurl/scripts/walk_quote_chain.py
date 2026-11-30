#!/usr/bin/env python3
"""Walk an X/Twitter quote chain via the public fxtwitter JSON mirror.

Usage:
    python3 walk_quote_chain.py https://x.com/user/status/1234567890
    python3 walk_quote_chain.py 1234567890 --max-hops 10 --out chain.json

Read-only. Prints a JSON array of hops, newest first, and optionally writes it.
"""
import argparse
import json
import re
import subprocess
import sys


def fetch(tweet_id):
    proc = subprocess.run(
        ["curl", "-sS", "-m", "25", f"https://api.fxtwitter.com/i/status/{tweet_id}"],
        capture_output=True,
        text=True,
    )
    raw = proc.stdout
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        raise SystemExit(f"non-JSON response for {tweet_id}: {raw[:300]}")
    if obj.get("code") != 200 or "tweet" not in obj:
        raise SystemExit(f"fetch failed for {tweet_id}: {raw[:300]}")
    return obj["tweet"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="status URL or numeric post ID")
    ap.add_argument("--max-hops", type=int, default=8)
    ap.add_argument("--out", help="write the chain JSON here as well")
    args = ap.parse_args()

    m = re.search(r"status/(\d+)", args.target)
    tweet_id = m.group(1) if m else args.target.strip()

    chain, seen = [], set()
    while tweet_id and tweet_id not in seen and len(chain) < args.max_hops:
        seen.add(tweet_id)
        t = fetch(tweet_id)
        author = t.get("author", {})
        chain.append(
            {
                "id": t.get("id"),
                "url": t.get("url"),
                "author": author.get("screen_name"),
                "name": author.get("name"),
                "followers": author.get("followers"),
                "description": author.get("description"),
                "created_at": t.get("created_at"),
                "text": t.get("text"),
                "likes": t.get("likes"),
                "views": t.get("views"),
                "media": [m.get("url") for m in (t.get("media") or {}).get("all", [])],
                "quote_url": (t.get("quote") or {}).get("url"),
            }
        )
        tweet_id = (t.get("quote") or {}).get("id")

    out = json.dumps(chain, indent=2, ensure_ascii=False)
    print(out)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out + "\n")
        print(f"wrote {args.out} ({len(chain)} hops)", file=sys.stderr)


if __name__ == "__main__":
    main()
