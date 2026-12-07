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
  items back to the 2020 announcement. Never type an appid from memory: resolve it
  with `https://store.steampowered.com/api/storesearch/?term=<name>&cc=us&l=en`
  and read `items[0].id`.
- **Score the bodies, not the titles.** Most load-bearing diaries never put the
  question's phrase in the title, so a title filter silently misses them. Fetch
  the archive once, regex the stripped body for the terms, and keep ±400 chars of
  context per hit. Titles index the corpus; bodies select from it.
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

**Fandom-hosted wikis need no browser.** They answer the MediaWiki API directly —
`https://<host>/api.php?action=parse&page=<page>&prop=wikitext&format=json&formatversion=2` —
even when the HTML page returns 403. Try the API first and reserve the cookie
handoff for the Paradox wikis; if a Paradox wiki's API returns the client challenge
instead of JSON, fall back to the browser step above rather than retrying.

**Version discipline (the main correctness trap):** every page opens with
`{{Version|1.x}}`. That tag is the page's age, not the game's. Quote a coefficient
only together with its version, and list which pages lag in the report's sources
section. If the wiki itself records an uncertainty (a threshold that changed,
"unclear if intended"), carry the uncertainty rather than picking a number.

## 2.5 Designer essays (Game Developer / Gamasutra)

Practitioner essays and postmortems are the best source for *why a genre fails*, not
for current coefficients. The search page is server-rendered; parse it rather than
driving a browser:

```
https://www.gamedeveloper.com/search?q=<terms>&types=article&types=document&terms=%2Fdesign
```

- Results: `data-testid="preview-default-title" href="...">Title</a>`, dates in
  `data-testid="list-preview-date"`. Paginate with `&page=N`; five pages is ~125 unique
  items.
- **Relevance is loose** — the query matches body text, so most hits are unrelated.
  Filter by title before fetching; expect roughly one in ten usable.
- Article body: there is no `<article>`. Take the substring from
  `data-testid="article-base-body"`, stop at the footer/related marker, and collect
  `h2|h3|p|li|blockquote`. **If that container is missing or the extract has no body
  paragraphs, the page is client-rendered — one `browser_exec` navigation and
  `document.querySelector('article,main').innerText` gets the full text.** JSON-LD
  supplies metadata (headline, author, dates) but no `articleBody`; never quote the
  article from JSON-LD alone.
- **Author attribution:** the first `data-testid="contributor-name"` and the first
  `/author/` links are site-wide defaults (editors/producers), not the author. The real
  author is the *last* `/author/` link on the page, or the bio paragraph at the end.
  Verify before writing "X argues".
- Prefer the original URL over a Steam/RPS mirror; third-party items are syndicated as
  teasers.

## 2.6 Mod documentation sites (HOI4 / Paradox mods)

A large total-conversion mod usually ships a static docs site (Astro, Docusaurus,
mkdocs) under `<org>.github.io/<Mod>/`. These are plain HTML — no JS challenge, no
consent wall — so harvest them in one pass instead of driving a browser:

1. `curl -sSL <site>/sitemap-index.xml`, then the `sitemap-N.xml` it names. The
   sitemap is the complete page list and the nav omits most of it (country pages,
   dev resources, changelogs). Filter by path prefix.
2. Per page: cut `<main …>` to `</main>`, drop `script`/`style`, turn `h1..h6` into
   `#` lines and `li`/`tr` into lines, strip tags, `html.unescape`, collapse blank
   lines. Write one `.txt` per page.
3. Read **headings first** (`grep '^#' <file>`), then print only the sections that
   answer the question. A player guide is 70–100 KB of tables; three sections carry
   the mechanism.
4. Skip pages whose body is under ~1 KB of prose — they are stubs and citing one
   wastes a claim.

**What to read, in value order for design work:**

- `dev-resources/` — the mod team's own design rules and balance-change logs with a
  dated *why* and the measured side effect. Rarer and more load-bearing than any
  mechanic page: a published "quality over quantity, 200 meaningful focuses beat 700
  padded" or "a cross-nation effect must give the target player a choice" is the
  team telling you what they learned the hard way.
- `dev-diaries/` and `changelogs/` — intent and rework history. Read the **latest**
  diary for stated priorities; a post-release "what we do next" entry names the
  systems the team knows are thin, which is the single best source on a mod's real
  weaknesses.
- `player-tutorials/` — current mechanics and coefficients, in prose. Carry the
  uncertainty; do not reconstruct arithmetic the page never states.
- `countries/` — content inventory, useful for scale, useless for mechanism.

A mod's pages carry no per-page version tag, so anchor every quote to the release
its site documents (the changelog page is the version oracle) and name that release
in the report's sources.

## 2.7 Market signals and "why is it popular"

Popularity is not one number. Name the metric before answering, because a title
leads on one and loses on another:

- **All-time peak concurrent** — launch/event spikes, not current health.
- **24-hour peak and 30-day average** — current health.
- **Copies sold** — official press releases only; third-party trackers
  (steamdata.ai, VG Insights) are estimates and must be labelled as such.

```bash
curl -sS -A "$UA" "https://steamcharts.com/app/<appid>" -o sc.html
```

Strip tags, collapse whitespace, then read
`([\d,]+) playing ([\d,]+) 24-hour peak ([\d,]+) all-time peak`; the
`Last 30 Days` row gives the average and peak. Appids: CK3 1158310, HOI4 394360,
EU4 236850, Stellaris 281990, Victoria 3 529340.

Then explain the *why* from first-party design statements — dev diaries, GDC talks,
designer interviews — never from reviews (reviews prove it worked, designers say
what they traded). The durable shape of the answer: the unit of play, how causality
is made legible, the genre grammar used as an on-ramp, what was deliberately cut,
and how post-launch retains players. The lesson is nearly always scope discipline
and legibility, not "more systems".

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

Delivery — all three, or the round is a transcript:

1. **Local audit**: `~/tmp/<topic>/REPORT.md` with sources and a confidence note.
2. **Google Doc** in *Grand strategy competitor research*
   (`1HPPYDhY7QpZDnXaB-81xrCJNHRux0E08`). `docs create` takes no `--parent`, and
   `drive upload --mime-type application/vnd.google-apps.document` is refused with
   "Invalid MIME type provided for the uploaded content" because the script sets
   the *media* type, not the file metadata. Convert through the Drive API:

```python
meta = {"name": "<title>", "parents": [FOLDER_ID],
        "mimeType": "application/vnd.google-apps.document"}
drive.files().create(body=meta,
    media_body=MediaFileUpload(path, mimetype="text/markdown")).execute()
```

Markdown converts properly through this call (H1 title, H2 sections, real tables);
it is not a plain-text import. **The interpreter matters:** `googleapiclient` is not
installed in the Hermes `python3` (3.14, and it has no `pip`) or in `/usr/bin/python3`;
run the snippet with `/home/faraz/.hermes/hermes-agent/venv/bin/python3`, which has it.
Verify with the Docs API, not text export alone: `docs.documents().get()` and count
`HEADING_1`/`HEADING_2` styles and `table` elements — a text export renders headings
and body identically.

3. **Verify**: re-list the folder (`'<folder>' in parents and trashed=false`) and
   read the created document's text back; report its character count. A
   `files().create` response alone does not prove the body landed.
4. **Chat**: condensed verdict + only the numbers that change a decision
   (Telegram caps around 4096 characters; never paste the whole document).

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
- **Steam's mirror of a press article is a teaser**, ending in "visit site to read
  more". Official dev diaries are mirrored in full; third-party pieces are not —
  fetch the original URL when the item is a review or news post.
- **Dedupe by title before reading.** The archive carries the same item under
  several dates and languages (announcement, release, localisation), so an
  undeduped index makes the corpus look larger and repeats the same quote.
- **A community's recruitment post is evidence about bargaining surfaces, not about
  popularity.** What a multiplayer server advertises — "play Cuba and invite
  competing foreign investment offers", "get an OPEC room to agree an embargo",
  "Ostpolitik with an actual person across the border" — names the levers humans
  will negotiate over, which is directly usable. Its score, comment count and
  member claims are not evidence of anything; say so in the report rather than
  implying traction.
