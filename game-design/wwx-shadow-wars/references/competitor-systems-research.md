# Competitor systems research (shipped games)

Use when the owner asks "how is politics/economy/war implemented in <game>" or for
a competitor report that will feed WWX design decisions. Output is a mechanism
audit, not a review.

## Source hierarchy

1. **Official dev diaries and changelogs** — design intent, and *when* each system
   was reworked. Steam mirrors them in full.
2. **Community wiki** — current mechanics and coefficients. Always check its
   version tag before quoting.
3. **Store page, review sample, player counts** — commercial shape and reception,
   never evidence about mechanics.
4. **Inference** — allowed, but labelled as inference in the report.

If the owner says "we investigated this before", run `session_search` first; prior
work may already sit in the Drive folder *Grand strategy competitor research*.

## 1. Dev-diary corpus (Steam news API)

No key, full archive in one response:

```python
url = ("https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/"
       f"?appid={appid}&count=2000&maxlength=0&format=json")
```

- `maxlength=0` returns the full BBCode body; `count=2000` covered 466 Victoria 3
  items back to the 2020 announcement. Confirm the appid against the store URL.
- Strip `[img]...[/img]` first, then remaining `[...]` tags, then `html.unescape`.
- Write one file per diary (`dd/DD###.txt`, keep the longest body when a number
  repeats across changelog parts), then index by `DD number | date | title | size`.
- Keyword-score titles to choose the set, but read the *rework* diaries in full:
  the original reveal describes a system that may have been rebuilt twice.

Pitfall: **a dev diary is design intent at its date, not shipped state.** A 2021
diary and a 2026 wiki page can describe different games. Establish the current
model from the latest rework diary + current wiki + changelog deltas, and say
which patch the description reflects.

## 2. Wiki mechanics (Paradox wikis)

These wikis answer plain curl with an HTTP 200 JS challenge (`_fs_ch_*`), not the
page. The real browser passes it.

1. Open one page in the browser, confirm the article renders.
2. Harvest the session cookie:
   `cdp('Network.getAllCookies')['cookies']` → keep the host's, join `name=value; ...`.
3. Batch-fetch wikitext from the terminal with that Cookie header:

```
https://<host>/api.php?action=parse&page=Interest_group&prop=wikitext&format=json
```

- Discovery: `action=query&list=search&srsearch=<term>&srlimit=8&format=json`.
  `list=allpages` returns at most 500 titles per call — paginate with `apcontinue`
  or use search, and don't assume the first 500 are the whole wiki.
- Save `.wiki` files; navigate by headings (`grep -n '^=\+[^=]'`) and read only
  the sections you need. The prose sections carry the formulas; the huge tables
  are attraction weights and per-law effects.
- Sleep ~0.7-1 s between API calls.

**Version discipline (the main correctness trap):** every page opens with
`{{Version|1.x}}`. That tag is the page's age, not the game's. Quote a coefficient
only together with its version, and list which pages lag in the report's sources
section. If the wiki itself records an uncertainty (a threshold that changed,
"unclear if intended"), carry the uncertainty rather than picking a number.

## 3. Report shape the owner expects

Verdict first, then structure — a mechanism audit, not an essay:

1. **Verdict** — what the system *is* in one paragraph, and whether it competes.
2. **Pipeline** — the causal chain in one line (e.g. pops → political strength →
   clout → government/legitimacy → law enactment).
3. **Layer by layer** — mechanics, thresholds and concrete numbers. This is the
   body; every claim traceable to a source.
4. **Design history** — which patch reworked what, with the designers' own words
   where they explain a failure.
5. **Design read** — explicitly labelled *analysis*: what works, where it leaks.
6. **What WWX could take / avoid** — each item a rule, not a vibe.
7. **Sources and confidence** — primary sources, wiki version tags, known gaps.

Delivery: save the full markdown under `~/tmp/<topic>/REPORT.md`, attach it, and
put a condensed verdict + the numbers that change decisions in the chat message
(Telegram caps around 4096 characters; do not paste the whole document).

## 4. Pitfalls

- Don't reconstruct a formula from prose when the wiki has a "Formulas" section;
  grep for it first. Prose paraphrases, the formula block is exact.
- Don't quote counts (number of laws, groups, party types) without re-reading the
  current page's opening sentence — they change between patches.
- Don't treat a wiki page's silence as "this mechanic does not exist"; check the
  changelog for the patch that introduced it.
- Keep the report's analysis section separate from mechanics. The owner reads the
  verdict first and checks the numbers; mixing inference into the mechanics
  section destroys the audit trail.
