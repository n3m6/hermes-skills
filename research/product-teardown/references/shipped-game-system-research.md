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
- **Recognise a JS-walled wiki by byte count, not status.** A Paradox wiki answers **HTTP 200 with
exactly 3,038 bytes** of CSP shell — for the article, for `api.php?action=parse&prop=wikitext`, and
for `rest.php/v1/page` — so `http=200` is not success and there is no cheap API path. Go straight to
a real browser and dump `document.body.innerText`; a curl hunt is pure waste.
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
