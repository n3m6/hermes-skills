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

Run `scripts/fetch_dev_diaries.py --game V3=529340 --game ESP=1670650 --out <dir>
--terms technology,research` instead of retyping the pipeline: it strips BBCode,
de-dupes by title keeping the longest body, writes `DD###.txt` + `_index.tsv`,
prints a keyword-ranked table and flags sub-1500-char teasers.

- `maxlength=0` returns the full BBCode body; `count=2000` covered 466 Victoria 3
  items back to the 2020 announcement. Never type an appid from memory: resolve it
  with `https://store.steampowered.com/api/storesearch/?term=<name>&cc=us&l=en`
  and read `items[0].id`.
- **Score the bodies, not the titles.** Most load-bearing diaries never put the
  question's phrase in the title, so a title filter silently misses them. Fetch
  the archive once, regex the stripped body for the terms, and keep ±400 chars of
  context per hit. Titles index the corpus; bodies select from it.
- Strip `[img]...[/img]` first, then remaining `[...]` tags, then `html.unescape`.
- **Dedupe by title, never by diary number.** Paradox publishes multi-part diaries
  under one number ("DD#93 ... Part 1" / "... Part 2") and each part is a distinct
  body, so naming files `DD###.txt` silently overwrote Part 1 with Part 2. The
  bundled script now suffixes collisions (`DD93-2.txt`); keep the longest body only
  when the SAME title repeats (race repost, localisation). Then index by
  `DD number | date | title | size`.
- **Build the reading list from titles, then read bodies.** Patch-note bodies
  dominate any keyword score because they are enormous, so a body-ranked table
  returns changelogs first. Filter `_index.tsv` by domain terms in column 3 while
  excluding changelog-shaped titles:
  `awk -F'\t' 'tolower($3) ~ /war|militar|army|navy|combat|battle|front|division|doctrine|siege/ && $3 !~ /(changelog|patch notes|hotfix|now live|available now|open beta|update 1\.)/' _index.tsv`.
  Then read the mid-sized design diaries in full; use body scores only to catch a
  relevant diary whose title says nothing.
- Keyword-score titles to choose the set, but read the *rework* diaries in full:
  the original reveal describes a system that may have been rebuilt twice.
- **Rank the corpus before reading it.** Count domain terms per body and print
  hits/date/title/size for the top ~20 per app. The longest diary is usually a
  changelog and the most relevant one is usually mid-sized.
- **Steam mirrors Paradox diaries in full only from roughly 2021 onward.** Older
  entries arrive as 150–500-char teasers ending "► Read our Dev Diary #N". A short
  top hit is a teaser, not a thin system: take mechanics from the wiki and label
  the intent as secondary.
- **Never `grep` a raw Steam body.** Patch notes are stored as one enormous single
  line (100–150k chars), so a matching `grep` dumps the whole changelog into the
  context and can eat two calls' budget. Scan in Python (`splitlines`, per-line
  regex) or pipe through `cut -c1-300`; same trap with `grep -A/-B` on these files.
- **The Paradox forum is behind a browser CAPTCHA.** curl returns "Client
  Challenge", a real browser returns an image CAPTCHA, and reader proxies stall on
  "Validating browser…". Do not attempt to solve it: use the Steam mirror for full
  diaries, the wiki for shipped mechanics, and a labelled secondary summary for the
  intent the mirror truncates — then name the gap in the report's sources.
- **A targeted search can return the whole forum post.** The search backend sometimes
  carries the diary's full first post in the result description — several thousand
  characters, enough to quote intent directly. Try `web_search "<exact diary title>"`
  before concluding the text is unreachable.
- **Check whether the game has shipped.**
  `store.steampowered.com/api/appdetails?appids=<id>` gives `release_date`. An
  unreleased title's diaries are all design intent and none of its numbers are
  shipped balance — say that in the verdict, not only in the sources.

Pitfall: **a dev diary is design intent at its date, not shipped state.** A 2021
diary and a 2026 wiki page can describe different games. Establish the current
model from the latest rework diary + current wiki + changelog deltas, and say
which patch the description reflects.

## 2. Wiki mechanics (Paradox wikis)

These wikis answer plain curl with an HTTP 200 JS challenge (`_fs_ch_*`), not the
page. The real browser passes it. Canonical hosts are the short ones — `vic3.`,
`ck3.`, `eu5.` (`victoria3.paradoxwikis.com` does not resolve) — and some concept
pages are redirects: EU5 `Advances` lands on `Age`, so read the redirect target
instead of assuming a dedicated page exists.

1. Open one page in the browser, confirm the article renders. **Do not plan on
   moving the session cookie to curl**: `cdp('Network.getAllCookies')` returns the
   values redacted (`_fs_ch...vVw=`), so a terminal `Cookie:` header cannot be
   rebuilt from it.
2. Fetch from inside the page instead — a same-origin request carries the
   challenge cookie automatically:

```python
js("""(async () => {
  const r = await fetch('/index.php?title=Land_warfare&action=raw',
                        {credentials:'same-origin'});
  window.__wiki = await r.text();
  return JSON.stringify({status: r.status, len: window.__wiki.length});
})()""")
```

   Print it back in slices (`js("window.__wiki.slice(0,12000)")`) or, better, split
   sections in JS and return only the ones a keyword filter selects — a 60–125 KB
   page will not fit one call.
3. `js()` evaluates with a ~5 s budget: **never `await sleep()` inside the
   expression** — four searches with 800 ms sleeps timed out the whole call. Fire
   requests with `Promise.all` and put any pacing sleep in Python between calls.
4. `eu5.paradoxwikis.com` is the exception: its API answers plain curl with JSON,
   no challenge. Try `curl` first there and fall back to the browser only for the
   hosts that return the `_fs_ch_*` page.

```
https://<host>/api.php?action=parse&page=Interest_group&prop=wikitext&format=json
```

- `action=raw` is the cheapest read, but **`api.php?action=parse&prop=text` is the
  only way to get resolved numbers**: raw wikitext is full of define templates
  (`{{rd|NMilitary|REINFORCE_CHANCE}}`, `{{Read define|NCombat|...}}`). Parse the
  returned HTML (`new DOMParser().parseFromString(j.parse.text,'text/html')`) and
  read `textContent`; never report a template name as if it were a value.
- If a define renders as `(Unrecognized define "NCombat.HOURS_PER_PHASE" ...)`, the
  wiki does not know it — quote the formula only and say the constant is unresolved.
  Do not fill the gap from memory.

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
`{{Version|1.x}}`. That tag is the page's age, not the game's — Victoria 3 mechanic
pages can sit on 1.13 while the game is on 1.15, and an EU5 page can still say
`pre-release` a year after ship.

- Before quoting anything, build a **page-version vs shipped-version table** (game
  version from `appdetails` or the latest patch note) and put it in the report:
  page, tag, verdict — current / one patch behind / stale / pre-release.
- **A patch note on the same wiki outranks a mechanic page.** Wikis carry both and
  they contradict: Victoria 3's `Warfare overview` still states the war-support
  floor-at-zero rule that the `Patch_1.15` changelog deletes. Cite the changelog and
  flag the stale table; never split the difference.
- **`pre-release` means the page cannot support a "current" claim** for a shipped
  game, whatever its numbers look like. Quote it as indicative and name the diary or
  patch note as the better source.
- If the wiki itself records an uncertainty (a threshold that changed, "unclear if
  intended"), carry the uncertainty rather than picking a number.

## 2.5 Designer essays (Game Developer / Gamasutra)

Practitioner essays and postmortems are the best source for *why a genre fails*, not
for current coefficients. **Do not rely on the site's own search page**: it ignores
`q` and returns the current article feed (a `?q=grand+strategy` request returned
ambient-occlusion and BAFTA news), so a plausible-looking result list can contain
nothing relevant.

Enumerate the whole archive instead — it is one sitemap index of monthly files:

```bash
curl -sSL -A "Mozilla/5.0" https://www.gamedeveloper.com/articles-archive-index.xml \
  | grep -o "<loc>[^<]*" | sed 's/<loc>//' > art_urls.txt          # ~356 monthly XMLs
mkdir -p gd_archive
cat art_urls.txt | xargs -P 10 -I{} sh -c \
  'f=gd_archive/$(echo "{}" | sed "s#.*/archive/##;s#/#_#g"); curl -sSL -A "Mozilla/5.0" "{}" -o "$f"'
cat gd_archive/*.xml | grep -o "<loc>[^<]*" | sed 's/<loc>//' | sort -u > gd_all.txt
```

That yields the complete corpus (~75k URLs in 2026, ~15k of them under `/design/`).
Filter slugs by topic before fetching —
`grep "/design/" gd_all.txt | grep -Ei "war-|warfare|combat|battle|military|army|navy|naval|tactic|strateg|morale|logistic|attrition|siege|grand-strategy|hearts-of-iron|crusader-kings|paradox"`
— then drop action-game and business-strategy hits by eye. Harvest the archive once
per research round and reuse it; it is far cheaper than guessing slugs from search
results.

- Fallback only: a handful of targeted `site:gamedeveloper.com` searches to catch a
  slug the keyword filter missed.
- **Relevance is loose even in web search** — the engine matches body text, so most
  hits are unrelated. Filter by title before fetching; expect roughly one in ten
  usable.
- Article body: there is no `<article>`. Take the substring from
  `data-testid="article-base-body"`, stop at the footer/related marker, and collect
  `h2|h3|p|li|blockquote`. **If that container is missing or the extract has no body
  paragraphs, the page is client-rendered — one `browser_exec` navigation and
  `document.querySelector('article,main').innerText` gets the full text.** JSON-LD
  supplies metadata (headline, author, dates) but no `articleBody`; never quote the
  article from JSON-LD alone.
- **Author attribution:** the first `data-testid="contributor-name"` and the first
  `/author/` links are site-wide defaults (editors/producers), not the author. The
  *last* `/author/` link is usually the author, but on legacy Gamasutra reprints every
  link can be a site default — the same editor names then recur across unrelated
  pieces. Check the body's own "About the Author" block or JSON-LD `author` before
  trusting position; if neither names an individual, attribute to "Game Developer
  Staff" and say so. Never invent a byline from link order alone.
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

## 2.8 Content-authoring rounds (events, focus trees, flavour, fantasy)

Use when the ask is "how do these games author content" or "what is the role of
fantasy", not "how does system X work". The unit of analysis is the **content
delivery system**, not the prose: the same historical fact can be authored as an
event, a decision, an incident or a situation, and the container decides what the
player is allowed to feel.

**Container → player posture** (EU5 states this routing rule explicitly):

- **Event** — *it happened to you*; forced, reactive, good for misfortune and immersion.
- **Decision** — *you chose it*; player-initiated, visible requirements, converts luck into pursuit.
- **Incident** — *two nations contest it*; sides, end date, ordered outcomes, small scope.
- **Situation / disaster** — *you live inside an era*; persistent panel, per-country actions, win conditions.
- **Journal entry** — *it is on the government's agenda*; active, with progress and failure states.
- **Focus tree / mission** — *this is your nation's programme*; authored in advance, high cost, low iteration.

**What to extract per title.** Asset counts and conversion ratios (EU5: 58 Swedish
DHEs → 14 decisions + 7 incidents); who writes (CK3: no writing team, designers own
features end-to-end, writing ability is a hiring criterion); the test stack and its
gaps; and the rework/retrospective diaries, which are where the admissions live. A
content round's verdict is about **delivery** — visibility, agency, consequence —
not prose quality or volume.

**Fantasy as a four-layer frame** (analysis, not studio doctrine): national (you are
the state), role (you are a person), historical (you author the counterfactual),
operational (you run the machine). The strongest content stacks two; failures cluster
where the container serves a different layer than the one the game sells. "Plausible"
in this genre means *causally traceable*, not historically accurate: the test is
whether the player can state in one sentence why this happened in this run.

**Four rules that decide the report's recommendations:**

- **Counting is not comparable.** A 14-event chain counts as one event in a pack's
  marketing number and as fourteen assets in the authoring budget. Count chains,
  words and art separately; never compare packs on "events".
- **Content ROI is exposure.** Weight by where playtime actually goes. HOI4 telemetry
  put ~40% of players on Germany, which turned a Commonwealth tree into content almost
  nobody saw and produced the studio rule "new content needs to tie back to major
  countries". A minor-nation tree is not wrong — it is expensive per player reached.
- **Aim for "achievable, not accidental".** EU5 removed mission trees, then found
  players wanted their *legibility*, not their determinism: visible, pursuable
  preconditions rather than random rolls. The target is reachable history, not no rails.
- **Ask three questions before choosing a container:** which player fantasy does this
  fulfil, which playstyle does it support, which reward does it give. V3's failure
  sound is a player finishing a long entry and saying "huh, that's it?" — that is a
  fantasy failure, not a balance one.

**The design bottom line is a test set, not a summary**: reach (who sees it), agency
(is there a decision in the first screen), consequence (does another system or country
change), container match, friction (can you lose, and was it foreshadowed), scale
(does the fantasy match the game's one-sentence promise), and visibility (can a player
find it without a dev diary).

Pitfall: **do not infer that a studio has no fantasy language from one corpus slice.**
HOI4 asks "what's your player fantasy?" in 2026 dev corners while most of its diaries
say "alt-history"; the word's absence in a subset is not evidence of absence.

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

For a **multi-game audit**, insert a comparison matrix before item 6 — unit of
research, structure, currency, player agency, gating, diffusion, catch-up, and each
game's failure mode — then a numbered "distilled rules" section after it. The matrix
is what the owner scans; the rules are what he reuses.

For a large multi-game round, partition the corpora across subagents (one per game
or per pair, one for the essay archive) and require each to write
`~/tmp/<topic>/notes/<game>.md` with date, file/URL, mechanism bullets, verbatim
quotes and a labelled analysis section. Read the most decision-critical corpus
yourself. A child's summary is a self-report: cite from the notes file and spot-check
quotes against the source, never from the summary alone.

7. **Sources and confidence** — primary sources, wiki version tags, known gaps.

Delivery — all three, or the round is a transcript:

1. **Local audit**: `~/tmp/<topic>/REPORT.md` with sources and a confidence note.
   List the folder first: the CLI has **no `list` action** — use
   `python3 google_api.py drive search "'<folder-id>' in parents and trashed=false" --raw-query --max 200`.
   `drive download` exports a Google Doc as **PDF** whatever extension you give it;
   run `pdftotext` before grepping, or a binary read makes an existing document look
   empty.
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

**Extending a delivered round: update the same doc, do not create a v2.** When the
owner asks to extend an existing report, re-import the markdown over the existing
Google Doc so the link he already holds keeps working:

```python
drive.files().update(fileId=DOC_ID,
    media_body=MediaFileUpload(path, mimetype="text/markdown")).execute()
```

That preserves the Doc ID and re-converts headings and tables. Verify the same way
— count `HEADING_1`/`HEADING_2`/`table` elements and total text length, then probe
for a phrase from the new section: a successful `files().update` response does not
prove the body was re-imported. (`drive upload --mime-type
application/vnd.google-apps.document` is still refused; only this media-body form
works.)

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
