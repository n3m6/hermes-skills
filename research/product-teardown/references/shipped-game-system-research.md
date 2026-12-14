# Researching a shipped game's system

For "how does <system> work in <shipped game>", "is it any good", "what do players think of it".
A verdict-first report from three independent strata — **mechanics** (what the build does),
**intent** (what the developers said they meant), **community** (what players report) — never a
wiki summary. Wiki/patch-note detail verifies mechanics; dev diaries verify intent; threads verify
sentiment. Never let a Reddit quote stand as a mechanics fact, and never let a dev's stated intent
stand as shipped behaviour.

## Version discipline: pin two versions before reading anything

The page banner ("last verified for version X") dates the **page**, not the game. Get the live patch
from the wiki front page's latest-news block or the dev-diary index's hotfix rows, then treat every
page older than that as stale. Use the official wiki, never the Fandom mirror (mirrors lag several
major versions). For a stale page take the *structure* and thresholds from it and the *delta* from
the newest changelog post — and say in the report which numbers are page-version and which current.
A wiki two minor patches behind can describe a model that no longer ships.

## Reaching the mechanics

- **Read the page's own contents list first, then the sections it names.** The intro paragraph omits
the gates; the tables carry them. Capture exact numbers, thresholds and preconditions — that spine is
the answer.
- **Recognise a JS-walled host by byte count, not status.** A Paradox wiki answers **HTTP 200 with
exactly 3,038 bytes** of CSP shell — for the article, for `api.php?action=parse&prop=wikitext`, and
for `rest.php/v1/page` — so `http=200` is not success and there is no cheap API path. Go straight to
a real browser and dump `document.body.innerText`; a curl hunt is pure waste. **The forum shares
the signature**: `forum.paradoxplaza.com/forum/developer-diary/<slug>.<id>/` returned the same
200 + 3,038 bytes with `<title>Client Challenge` on 2026-12-07 (two URLs), so one byte-count check
covers wiki and forum alike — the index anchor is not a fallback, the Steam mirror is.
- **Harvest into scratch files, one per component**, and keep them — they are the evidence base.

## Developer diaries: dated design intent

`https://<game>.paradoxwikis.com/Developer_diaries` lists No., Title, Description and Date, grouped by
expansion/patch. Pick four: the diary that **introduced** the system, the one for its **major rework**,
the newest **patch-notes/changelog** post, and any **AI/behaviour** diary when AI is the system's weak
point. Index anchors point at `forum.paradoxplaza.com/threads/<id>`, which is captcha-walled; the same
post is usually mirrored on Steam News and curl-friendly:

```
https://store.steampowered.com/news/posts/?appids=<appid>&enddate=<unix-ts>&feed=steam_community_announcements
```

Compute `enddate` at 12:00 UTC of the post date
(`calendar.timegm(datetime.strptime(d,"%Y-%m-%d").replace(hour=12).timetuple())`). Parse blocks by
splitting on `<div class="newsPostBlock`, take `class="posttitle"><a href="…">title</a>` and the
`<div class="body">` section, strip tags, `html.unescape`. The title anchor is an
`steamstore.akamaihd.net/news/externalpost/...` redirect that resolves and is citable.

App IDs used so far: Stellaris `281990`, Victoria 3 `529340`.

- A feed returns several posts — match the diary number or exact title, never the first block.
- The same patch appears as a **preview changelog** and a **live patchnotes** post; only the patchnotes
  is shipped state.
- A search-engine description of the feed is not the body; parse the block.

### Bulk corpus: several titles at once

For "go through the dev logs for A, B and C", the per-post feed page is the slow path. The
News API pages the archive newest-first with full bodies. **`count` is a request, not a
guarantee** — the cap moves (a `count=1500` call returned 928 HOI4 and 733 CK3 items in one
response, where the old 300 cap would have hidden two thirds of the archive). Read the returned
array length; paginate with `enddate` only when the oldest item is still above your floor:

```bash
# first page
curl -s "https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=529340&count=300&maxlength=0&format=json"
# next page: enddate = oldest item's date - 1; repeat until you pass your floor
curl -s "...&count=300&enddate=<unix-ts>"
```

- Find an appid with `https://store.steampowered.com/api/storesearch/?term=<title>&l=english&cc=us`.
  Known: CK3 `1158310`, HOI4 `394360`, EU5 `3450310`.
- `maxlength=0` keeps the full body. Dedupe pages by `gid` and sort by `date` before analysis;
  pagination reaches launch for all four titles (HOI4 back to 2016 took four pages, 928 posts).
  Anything the feed never carried is forum-only — go to Wayback.
- **The feed is not only dev diaries.** It mixes in third-party press (PC Gamer, PCGamesN) whose
  titles hit the same keyword filter. Official posts are long-bodied and signed with a Paradox
  handle (`PDX-*` or the dev's forum alias); press items are short and quote another outlet. Filter
  on `author` plus body length, not title alone, or the corpus fills with resale copy.
- **Old posts are truncated on Steam.** Pre-2019 entries can arrive as sub-2 KB teasers with the
  body hosted elsewhere; treat those as index rows and recover the text from Wayback.
- Save one JSON per app, then rank posts locally by keyword count over the **body**. Titles are
  not topic labels: the diary that explains AI behaviour is often called "Military Improvements"
  or "Realm Maintenance", while a post titled "AI" is usually about generative AI in production.
  Filter and rank on content, and say which subject the report covers.
- Bodies are BBCode, and image tags usually carry attributes — `[img src="{STEAM_CLAN_IMAGE}/…"]`,
  often with no closing tag. Strip with `\[img[^\]]*\]`, not `\[img\]…\[/img\]`, or the cleaned
  file is still full of markup.
- **Reflow before reading.** Steam bodies are effectively one enormous line: `read_file` shows the
  first ~1 KB and reports `truncated_lines`, so a 40 KB diary looks like a three-line file and you
  silently read only its opening. Split on sentence boundaries into ~900-character paragraphs
  first — `python3 scripts/reflow_steam_body.py <file.md>` writes `<file>.flow.md` — then read by
  line. Reflow also restores the paragraph structure that tag-stripping flattened.
- An item's `url` is a `steamstore.akamaihd.net/.../externalpost/...` redirect; `curl -sIL` on it
  resolves to `steamcommunity.com/games/<appid>/announcements/detail/<id>`, which is the stable
  citable URL. Register the resolved one.

Forum-only threads via Wayback: XenForo puts `message-body js-selectToQuote` on the `<article>`
element itself, so select `//article` by `text_content()` length (>1000 chars) rather than looking
for a nested `.message-body` div; drop `.//blockquote` first or quoted replies inflate the text
and break paragraph splitting.

### Trade-press archive: gamedeveloper.com

Site search is client-side — `/search?q=` returns navigation and recent headlines, never results,
so do not scrape it. Enumerate the whole archive instead:

```bash
curl -sL https://www.gamedeveloper.com/articles-archive-index.xml    # ~356 monthly sitemaps
# then /article/archive/1997/june.xml … — download in parallel and grep the <loc> slugs
```

Slugs carry the title, so filter on them (`strategy`, `ai`, `opponent`, `postmortem`) before
fetching anything. Article pages are server-rendered and free: the body is
`//div[@data-testid="article-base-body-content"]`, the date is the `article:published_time` meta.
Legacy Gamasutra reprints often ship without that meta, so fall back to the archive month whose
sitemap produced the URL, or to a dateline in the body — never infer a date from position in the
list. Legacy pieces sometimes put the entire article in one `<p>`, so splitting on newlines
yields a single enormous line — iterate block elements, dedupe by prefix, and read long bodies in
fixed character chunks.


## Community feedback, sampled by era

Sweep the game's sub plus general design subs (e.g. `r/4Xgaming`, `r/paradoxplaza`, `r/gamedesign`) —
operational tooling is the `reddit-mining` skill, the reading method is `forum-corpus-mining.md` here.
Sample deliberately: the **original-era** complaint, the **rework-era** complaint, and the **last year** —
otherwise you get only current outrage or only nostalgia. Filter titles locally by a topic regex first
(full-text search returns patch notes and memes), rank by `num_comments`, read top substantive comments,
and keep verbatim quote + score + permalink for every claim.

- **The loudest thread is not consensus.** Name the opposing camp with its own quote and score; a
  high-upvote complaint often has a substantial upvoted minority defending the system.
- **DLC gating changes the answer** — note which subsystems are expansion-only, or you describe a game
  the base-game buyer does not have.
- **"Best in class" is relative to a low bar.** In 4X and grand strategy the comparison class is weak;
  say what it is before calling a system good.

## Cite, then deliver

Register every URL at retrieval (`grounded-citations`). When the wiki contradicts itself — prose says
one number, the modifier table another — cite both and flag the conflict; do not silently pick the
cleaner number. Write the full report to a markdown file, verify its citations, and send a condensed
version in chat with sources named and the file attached — a thirty-link Sources block pasted into a
chat message is unreadable.

## Report shape

```
## Verdict            one paragraph, the answer before the evidence
## How it works       the model as 2-4 nested layers, with thresholds (not a feature list)
## Features           the components, grouped, not a dump
## Pros               what the design buys, with the mechanism
## Cons               what it costs, with the mechanism
## What players say   eras, split, verbatim quotes with scores
## Bottom line        what to change, or what it means for our own design
```

Answer the user's exact bullets first; the framing is yours. When the ask is competitor research for
design work, the bottom line is the lesson, and a note that has no owner ruling yet opens with an
explicit "analysis only" status line rather than implying a decision.

## Comparative multi-title report shape

"What works, what doesn't, what did they learn" across several titles is not the single-system
shape above:

```
## Verdict in N lines     numbered claims, one line each, each load-bearing
## Per-title record       design intent → admitted failure → fix, per studio
## What works             mechanism + who shipped it + why it works
## What doesn't           failure mode + mechanism + evidence
## Lessons                ordered by the order you would apply them
## Failure catalogue      each item rewritten as a testable acceptance test
## What the sources do not settle
```

- **An absence claim is scoped to the child's partition.** "Term X never appears" means "not in
  the files I was given"; re-grep the full corpus before repeating it, because the term usually sits
  in a diary outside that reading list.

Two rules keep it honest: quote the post-mortem sentence rather than the marketing sentence
(studios admit failure only in rework diaries and patch notes), and state the coverage gap in the
document — which titles, which years, which sources you could not reach.
