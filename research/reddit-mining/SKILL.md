---
name: reddit-mining
description: "Use when mining Reddit at scale from a blocked IP."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Reddit, Arctic Shift, Pushshift, Corpora]
    category: research
    related_skills: [blocked-page-recovery, grounded-citations]
---

# Reddit Mining

**Reddit will not let a server in the front door.** From a datacenter IP, `reddit.com`,
`old.reddit.com`, `api.reddit.com` and every `.json` endpoint return `403 Blocked`, and
the real browser is blocked too ("You've been blocked by network security") — the block
is on the IP, not on the client or the User-Agent. Do not burn calls discovering this:
go straight to the **Arctic Shift** mirror API and pull a bulk corpus from there.

## When to Use

- "What do people say about X" where the answer lives in threads and comment sections
- Gathering user feedback / sentiment / design debate at scale across subreddits
- Any task needing Reddit posts or comments as a corpus for analysis

For a single known thread, don't sweep: `/posts/ids?ids=<id>` gets the submission and
`/comments/search?link_id=<id>` gets the replies (or use `blocked-page-recovery`).

## The Access Ladder

Try in this order; stop at the first that works.

1. **Arctic Shift** — `arctic-shift.photon-reddit.com/api`. Pushshift-style, no auth, bulk
   posts + comments. The workhorse for **time-window sweeps** and comment hydration by
   `link_id`.
2. **Pullpush** — `api.pullpush.io`. Same shape, but frequently `429` from shared IPs.
   Use it as the **search** route when Arctic Shift's full-text index times out, and as
   the comment fallback when a `link_id` call 422s. It accepts `sort_type=score` and
   `sort_type=num_comments`; Arctic Shift does not.
3. **Search-engine extract for a known thread** — when both archives are down or
   rate-limited, a `web_search` naming the subreddit and the exact thread title often
   returns the post body plus several top comments with scores, because the search backend
   serves extracted page text. This is a per-thread fallback, not a corpus: you get the OP
   and a handful of comments, not the tree. Cite the thread and state in the writeup that
   comment coverage was partial.
4. **Redlib / teddit mirrors** — mostly `429`, `410 Gone`, or an Anubis JS challenge
   ("Verifying your browser"/"Making sure you're not a bot"). Do not build a pipeline on
   them; they rotate and die.
5. **Jina Reader** — only with `JINA_API_KEY` set (anonymous access is `403`).
6. **reddit.com direct** — assumed blocked from a server. Only try it from a residential
   path; never loop on it.

## API Quick Reference (verified)

Base: `https://arctic-shift.photon-reddit.com/api` — all GET, return `{"data": [...]}`.

| Endpoint | Purpose |
|---|---|
| `/posts/ids` | resolve known post ids (`?ids=a,b`) |
| `/posts/search` | submissions |
| `/comments/search` | comments |
| `/subreddits/search` | sub metadata (`subreddit_prefix=`) |

Params that matter:

- `subreddit`, `author` — filters (single value).
- `ids` — **`/posts/ids` only**, comma-separated post ids. This is how you resolve a post
  from a thread URL; `ids` is not a valid param on `/posts/search` (it answers 400).
- `query` — full-text on **posts** only.
- `body` — full-text on **comments**. There is no `query`/`q`/`text` on comments; using
  the wrong name returns `400 Unknown query parameter: 'x'` (the error tells you the truth).
- `link_id` — pull a thread's comments (pass the `t3_...` id or the bare post id).
- `limit` — **max 100** per request.
- `sort` = `asc`|`desc`; `sort_type` = `default`|`created_utc` only.
- `after` / `before` — `YYYY-MM-DD` or unix epoch. Half-open window.

**There is no score sort.** To approximate "top posts", page time windows and sort locally
by `score`. Post fields: `id, subreddit, title, selftext, score, num_comments, created_utc,
permalink, link_flair_text, upvote_ratio`. Comment fields: `id, link_id, parent_id, score,
body, created_utc, author, depth`.

Error meanings:

- `422 {"error":"Timeout. Maybe slow down a bit"}` — the query is too heavy. On a big
  sub this is the **full-text index**, not the window: shrinking a three-month search to
  two weeks still 422s. Do not keep narrowing. Either drop `query`/`body` and sweep by
  time window, or move the search to Pullpush `q`. A `link_id` comment call can 422 on a
  large thread too — retry that id against Pullpush before giving up on the thread.
- `429` — rate limited. Back off exponentially.
- `400` — bad param name or value; read the message, it names the offender.

## Procedure

1. **Probe once** with a tiny request (`subreddit=...&limit=2`) to confirm the mirror is up.
2. **Sweep posts by time window, sized by post count.** Choose a window that holds roughly
   200-300 posts, page with `sort=desc&sort_type=created_utc`, and use the oldest
   `created_utc` seen as the next `before` cursor. Size it from the sub: a ~270k sub runs
   ~200-560 posts a month, so monthly windows; a small sub takes quarters. A page of fewer
   than `limit` posts means the window is exhausted. Write each post to a JSONL immediately.
3. **Select threads, not posts.** Rank by `num_comments` and by design-keyword title match.
   Ranking by `score` returns memes, not arguments.
4. **Pull comments** per selected thread with `link_id=<id>&limit=100`, paging with `before`.
   Comments are where the reasoning is; the submissions are mostly jokes and questions.
   A bare `link_id` query can answer 422 on a very fresh or very large thread — if a narrow
   `after`/`before` around the thread's own date does not fix it, fetch that id from
   Pullpush `reddit/search/comment` (see `references/pullpush-api.md`) rather than dropping
   the thread. Zero comments on a post minutes old is a real reading, not a fetch failure:
   check `created_utc` and `num_comments` first.
5. **Analyse** (see `scripts/reddit_analyze.py`).

### Make every sweep resumable and budgeted

A single tool call will not finish a real corpus. Pass a wall-clock budget (e.g. 240s) and
keep a state file of completed `(subreddit, window)` / thread ids; on timeout the script
prints remaining work and exits clean. Re-invoke it to continue. Append-only JSONL means a
killed run never loses data. This is the difference between a corpus and a re-scrape.

## Selecting Signal

- **Top-by-score is a trap.** Front-page hits are memes, screenshots and jokes.
  Use `num_comments` (argument volume) plus keyword-matched titles.
- **Full-text search (`query` on Arctic Shift, `q` on Pullpush) is relevance-loose, not a
  filter.** It returns patch notes, memes and unrelated threads; a topic query can dump
  hundreds of off-topic posts into the corpus. Sweep with it, then filter titles locally
  with a topic regex before ranking by `num_comments`.
- **Drop short comments.** Filter to `len(body) >= 180` to bias away from one-liners.
- **Join comments to their post** via `link_id` (strip `t3_`) to recover the thread title
  and subreddit for context — a quote without its thread is unusable.
- Sweep the **general** subs too (`r/gamedesign`, `r/truegaming`, `r/4Xgaming`), not just the
  product subs: the durable design theory usually comes from there, while the product subs
  give concrete complaints.

## Analysis

- **Build theme regexes as simple, escaped alternations — and compile-check before the run.**
  One unbalanced group or stray quantifier in a bucket pattern aborts the whole
  `execute_code` cell (`re._parser.parse` error) and burns the call. If the patterns come
  from a keyword list, `re.escape` each term and join with `|` inside one non-capturing
  group; `for rx in THEMES.values(): re.compile(rx)` up front makes it fail cheaply.
- Bucket comments by regex theme, then read the **highest-scored substantive** comment per
  theme — that is where the load-bearing argument is.
- **Theme counts are candidate-selection, not evidence.** Buckets are multi-label and
  keyword-matched, so one comment lands in four themes and incidental words ("war",
  "economy") inflate a tally. Never report a bucket count as a finding or a share of
  opinion; use counts to choose what to read, then cite the quote and its score.
- Quote verbatim and keep the thread permalink; Reddit quotes are evidence and need provenance.
- Separate **what the community says** from **your synthesis**. Label the synthesis.

## Distilling into product feedback

When the ask is "find complaints that help us build X", the deliverable is not a summary.

- **One line for the complaint, then the design error underneath it.** The complaint names
  a symptom ("the AI is bad"); the value is the mechanism ("the player cannot predict what
  the AI will do, so every rival move reads as noise"). The second is what a design can act on.
- **One verbatim quote, its score, and the thread permalink** per theme. Paraphrase loses
  the wording that makes the complaint credible.
- **Report the split, not the verdict.** Name the opposing camp with its own quote; the
  loudest thread is not the community.
- **Map each gem onto the product's own documents and decisions**, and say which are
  already answered versus exposed. A gem the design already implements is a confirmation to
  state once, not a finding to pad with.
- **Open with scope and freshness**: posts swept, date range, threads and comments read,
  and the target post's age and comment count. A two-hour-old post with zero replies is one
  person's argument, not a consensus — saying so is part of the answer.

## Caveats to carry into any writeup

- **Selection bias.** Top-comment and keyword-thread sampling over-represents vocal critics.
- **Upvotes reward jokes and confident contrarians**, not correctness.
- **The mirror can lag** a few days at the edges, and some threads may be missing.
- **`num_comments` counts deleted and removed replies.** Fetching fewer comments than
  the post declares is normal, not a broken sweep; report the readable count separately
  from the declared count.
- **Factions are real.** A loud complaint ("the war system is bad") often has a substantial
  silent-but-upvoted opposing camp ("the micromanagement was worse"). Report the split as a
  tension, never as a verdict.

## Files

- `scripts/reddit_sweep.py` — resumable, budgeted posts + comments sweeper.
- `scripts/reddit_analyze.py` — dedupe, theme-bucket, extract top quotes with thread context.
- `references/arctic-shift-api.md` — full endpoint/param reference and worked URLs.
- `references/pullpush-api.md` — submission/comment search fallback, score sorting, and
  the field set to normalize to.
