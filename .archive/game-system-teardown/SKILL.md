---
name: game-system-teardown
description: "Use when researching how a shipped game system works."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Game Design, Systems, Dev Diaries, Community]
    category: game-design
    related_skills: [grounded-citations, reddit-mining, blocked-page-recovery]
---

# Game System Teardown

Research a shipped game's subsystem — diplomacy, economy, combat, progression — from
three independent strata: what the mechanics do, what the developers intended, and what
players report. Deliver a verdict-first report, not a wiki summary.

## When to Use

- "How does X work in <game>", "is it any good", "what do players think of X"
- Competitor research for design work: extract the system, its costs, and its failure modes
- Any request that names a wiki, dev diaries, and community feedback as sources

## Procedure

1. **Pin the version before reading anything — and pin two of them.** The page banner
   ("last verified for version X") dates the *page*, not the game. Get the live patch from
   the wiki front page's latest-news block or the dev-diary index's hotfix entries, then
   treat every page older than it as stale. Use the official wiki, not the Fandom mirror —
   mirrors routinely sit several major versions behind. For a stale page, take the
   structure and thresholds from it and the delta from the newest patch-notes/changelog
   dev diary; say in the report which numbers are page-version and which are current.
   Every mechanic claim is only true for the version you actually read.

2. **Harvest mechanics into scratch files, one page per component.** If the wiki is
   JS-walled, use `browser_exec` plus `document.body.innerText` (see
   `blocked-page-recovery`). Recognise the wall by size: a Paradox wiki answers **HTTP 200
   with exactly 3,038 bytes** of CSP shell — including `api.php` and `rest.php`, so there is
   no cheap API path; go straight to the browser (details in
   `references/paradox-scraping.md`). Read the page's own contents list, then the sections it
   names. Capture exact numbers, thresholds and gates — those are the spine of the
   answer. Do not summarize from the intro paragraph; the tables carry the mechanics.

3. **Find the developer diary index.** Paradox-style wikis have a `Developer_diaries`
   page listing every diary with a one-line topic and date. Use it to pick three: the
   diary that introduced the system, the diary for its major rework, and the most recent
   diary touching it. Diaries give design intent and admitted problems; patch notes give
   the current state. A diary describes the patch it shipped with, not today's game. If
   the linked forum thread is captcha-walled, the same post is usually mirrored on Steam
   News; the feed URL
   `https://store.steampowered.com/news/posts/?appids=<appid>&enddate=<unix-ts>&feed=steam_community_announcements`
   returns the diary body and is curl-friendly. Parsing recipe (feed block markup,
   externalpost links, app IDs): `references/paradox-scraping.md`.

4. **Mine community feedback by era.** Use `reddit-mining`. Sweep the game sub plus
   general design subs (e.g. `r/4Xgaming`, `r/paradoxplaza`, `r/gamedesign`). Deliberately
   sample the original-era complaint, the rework-era complaint, and the last year —
   otherwise you get only the current outrage or only nostalgia. Rank by
   `num_comments`, read top substantive comments, and keep verbatim quote + score +
   permalink for every claim you might use.

5. **Keep a three-strata ledger.** Mechanics claims cite the wiki or patch notes; intent
   claims cite the diary; sentiment claims cite the thread. Never let a Reddit quote
   stand as a mechanics fact, and never let a dev's stated intent stand as the shipped
   behaviour.

6. **Write the requested shape, in order.** Default: verdict → how it works as two to
   four nested layers (not a feature list) → features/components → pros → cons → what
   players say (including the opposing camp) → bottom line. Answer the user's exact
   bullets first; the framing is yours.

7. **Cite with `grounded-citations`.** Register every URL at retrieval time. If the wiki
   contradicts itself — prose says one number, the modifier table says another — cite
   both and flag the conflict. Do not silently pick the cleaner number.

8. **Deliver for the platform.** Write the full report to a markdown file and verify its
   citations; send a condensed version in chat with sources named and the file attached.
   A thirty-link Sources block pasted into a chat message is unreadable and defeats the
   point of the citation.

## Report Shape

```
## Verdict            one paragraph, the answer before the evidence
## How it works       the model as nested layers, with thresholds
## Features           the components, grouped, not a dump
## Pros               what the design buys, with the mechanism
## Cons               what it costs, with the mechanism
## What players say   eras, split, verbatim quotes with scores
## Bottom line        what to change or what it means for our design
```

## Pitfalls

- **Wikis lag the shipped game — sometimes by a whole subsystem.** The page banner dates
  the page, not the patch; read the front page's latest-news or the dev-diary index's
  hotfix rows for the live version, and take the delta from the newest changelog diary.
  A wiki two minor patches behind can describe a model that no longer ships. Prefer the
  official host over Fandom mirrors, which lag further.
- **Dev diaries are dated design intent.** A diary explaining a system may predate two
  reworks of it. Date every intent claim to its diary, and check the current wiki before
  repeating any number from the diary.
- **Wiki pages contradict themselves.** Prose summaries and modifier tables drift apart.
  When they do, report both values and say which table carries the current patch.
- **Community search is relevance-loose.** Full-text `q`/`query` returns patch notes,
  memes and unrelated threads. Filter titles locally by a topic regex, then rank by
  `num_comments`; never treat the search result set as the corpus.
- **The loudest thread is not consensus.** Name the opposing camp with its own quote and
  score. A high-upvote complaint often has a substantial upvoted minority defending the
  system.
- **DLC gating changes the answer.** Note which subsystems are expansion-only, or you
  describe a game the base-game buyer does not have.
- **"Best in class" is relative to a low bar.** In 4X and grand strategy, the comparison
  class is weak; say what it is before calling a system good.
