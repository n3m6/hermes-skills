---
name: grounded-citations
description: "Ground answers and documents in cited, verifiable sources."
version: 1.4.0
author: Hermes Agent + Teknium
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Citations, Grounding, Sources, Web, Reports]
    category: research
    related_skills: [arxiv, pdf, reddit-reading, rss-feeds, youtube-content]
---

# Grounded Citations

Every claim taken from an outside source gets an inline numbered citation and a
`Sources:` list, Perplexity-style. A ledger script owns the `url → [n]` mapping
so the numbers and URLs come from retrieval, never from memory — the model only
ever emits small integers it was handed.

For high-stakes work the same ledger doubles as a fact-checking chain: verbatim
quotes are attached to each source (rejected unless they literally appear in
the fetched page text), claims from model knowledge are flagged `[unverified]`,
and `verify --evidence` fails any draft whose cited sources carry no evidence.

This skill covers answers in chat, written documents (markdown, PDF, docx,
slides), and research reports. It does not cover academic BibTeX pipelines —
for conference papers use the `arxiv` skill, which this skill
feeds (see `references/citation-formats.md`).

## When to Use

Use whenever an answer or artifact rests on information you fetched rather than
knew:

- Research, comparisons, news summaries, "what is the current state of X"
- Any deliverable you write to disk that quotes, paraphrases, or reports
  outside facts — reports, briefs, docs, decks, wiki pages
- Fact-finding where the user will want to check your work
- Multi-source synthesis where conflicting sources must be attributed

Skip inline citations when the retrieval is incidental to another task — a
quick syntax/version lookup mid-coding, casual conversation, creative writing.
Mention a URL only if the user would plausibly want the link.

## Prerequisites

None beyond the standard toolset. `scripts/sources.py` is stdlib-only Python 3.
Retrieval comes from whatever is configured: `web_search`, `web_extract`,
`browser_exec`, or `terminal` (curl, CLIs).

Ledger location: `$HERMES_HOME/cache/citations/ledger.json` (profile-aware).
Override per task with `--ledger <path>` or `HERMES_CITATION_LEDGER`. `--ledger` is a
**global** option: put it before the subcommand (`sources.py --ledger <path> add <url>`),
never after (`sources.py add <url> --ledger <path>` is rejected by argparse). Give each
new report its own ledger file rather than resetting when an earlier report's ids may
still be referenced.

## How to Run

```bash
S=~/.hermes/skills/research/grounded-citations/scripts/sources.py

python "$S" reset                                  # start a clean ledger
python "$S" add https://example.com/a --title "A"  # prints: [1]
python "$S" add https://example.com/b --title "B"  # prints: [2]
python "$S" list                                   # ledger table
python "$S" render                                 # Sources: block
python "$S" verify draft.md                        # catch bad citations
```

`add` is idempotent and URL-normalized: the same page always returns the same
id within a ledger, so ids stay stable across many search/extract rounds.

## Quick Reference

| Action | Command |
|---|---|
| Fresh ledger for a new task | `sources.py reset` |
| Register a source, get its id | `sources.py add <url> [--title T]` |
| Register several at once | `sources.py add <url1> <url2> ...` |
| Register from JSON tool output | `sources.py ingest results.json` |
| Attach verbatim evidence to a source | `sources.py quote <id> --text "exact wording" --from page.txt` |
| Show ledger | `sources.py list [--json]` |
| Render the Sources block | `sources.py render [--style markdown\|plain\|footnotes\|bibtex\|evidence] [--only 1,3]` |
| Render only what a draft cites | `sources.py render --cited-in draft.md` |
| Rewrite a draft's Sources block in place | `sources.py render --replace-in draft.md` |
| Check a draft's citations | `sources.py verify draft.md [--strict] [--min-coverage 0.6] [--evidence]` |

## Procedure

① **Reset the ledger** at the start of a task that will produce a grounded
answer or document. Skip the reset when continuing work whose ids are already
in a draft — reusing the ledger keeps the numbering stable.

② **Register every source at retrieval time.** After each `web_search` /
`web_extract` / `browser_exec` / fetch, pass the URLs to `sources.py add`
(or pipe the raw JSON through `sources.py ingest`). Do this *before* writing
prose. Registering later, from memory, is the failure mode this skill exists to
prevent.

③ **Write cite-while-drafting.** Place the bracketed id(s) immediately after
each sentence the source supports:

```
Ice floats because it is less dense than liquid water.[1][2]
```

- No space before the bracket; each id in its own brackets.
- Max 3 ids per sentence. Cite per sentence, not one dump at the end.
- Only ids the ledger returned. Never invent an id or a URL.
- Claims from your own knowledge get no citation.
- Conflicting sources: present both readings, each with its own id.
- Quote exact figures, dates, and names as the source states them; flag gaps
  explicitly ("no source found for X") instead of smoothing them over.

④ **Append the Sources block** with `sources.py render --cited-in <draft>` so
the id → URL mapping is generated mechanically from the ledger, not retyped.
For non-markdown targets pick the matching `--style` and follow
`references/citation-formats.md` for placement (footnotes in docx, endnotes in
PDF/LaTeX, a Sources slide in decks, per-page source lists in wiki output).

⑤ **Verify before delivering** — `sources.py verify <draft>` exits non-zero on
unknown ids, on a Sources block that disagrees with the ledger, or (with
`--min-coverage`) on prose that is too thinly cited. Fix and re-run.

⑥ **Chat answers** follow the same steps with the draft in your reply: register
sources, cite inline, end with the rendered `Sources:` list. For a short answer
you may render the block from `sources.py render --only <ids>` instead of
writing to a file.

## Multi-Platform Sweeps

"What are people saying about X" / "research X across the web" is not one
`web_search`. Fan out across source types, collect in parallel, then synthesise
with every claim attributed to the platform it came from:

| Source type | Route | What it adds |
|---|---|---|
| Open web | `web_search` → `web_extract` | official docs, articles, announcements |
| Community discussion | `reddit-reading` (`search`, `thread`) | real user experience, complaints, workarounds |
| Blogs / releases / changelogs | `rss-feeds` (`read`, `discover`) | dated primary posts, version history |
| Video | `youtube-content` | walkthroughs, demos, talks |
| Code | `terminal` with `gh search repos` / `gh search issues` | implementations, open bugs |
| X/Twitter | `xurl` when API access exists; otherwise the keyless mirror APIs in the `xurl` skill | the post itself, announcements, developer chatter |

The `reddit-reading` and `rss-feeds` skills are optional. If absent, install with
`hermes skills install official/social-media/reddit-reading` or
`hermes skills install official/research/rss-feeds` before using them.

Register every URL from every route in the ledger as it arrives (step ②). Keep
opinion and measurement apart: a Reddit thread is evidence that users *report*
something, not that it is true; pair it with a primary source or label it as
sentiment. Report per-platform coverage gaps ("Reddit search returned nothing
newer than March") rather than silently narrowing to what worked.

For game-system research specifically — mechanics from a current wiki, design intent
from dev diaries, sentiment from the community — the `product-teardown` skill's
`shipped-game-system-research` reference layers this sweep onto a report structure
and names the version traps.

## Fact-Checking Mode

For work where the reader must be able to check the chain — medical, legal,
financial, safety, disputed claims, or when the user asks for fact-checking —
upgrade from citations to evidence:

① **Attach a verbatim quote per source.** After extracting a page, save its
text to a file and attach the sentence(s) that carry each claim:

```bash
python "$S" quote 1 --text "Ice is about 9% less dense than liquid water." --from page1.txt
```

The quote is rejected unless it appears verbatim in the evidence text
(insensitive to whitespace, case, and markdown markup — inline links like
`_[ERAP1](https://…)_` in extracted text match the plain prose a reader sees),
so a paraphrase or misremembered figure cannot masquerade as evidence.
Copy-paste from the fetched text; never retype. Quote the sentence as the
reader sees it — the matcher sees through the extractor's markup for you, so
you don't have to reproduce link syntax or escaped asterisks in your quote.

② **Flag model-knowledge claims with `[unverified]`.** A load-bearing claim
you could not source gets an explicit marker instead of a citation:

```
The refactor likely predates the 2.0 release.[unverified]
```

`verify --min-coverage` counts `[unverified]` sentences as covered — the goal
is declared provenance for every claim, not a citation on every sentence.
If a key claim can be checked, check it; `[unverified]` is for what genuinely
cannot be, and a fact-check deliverable dominated by `[unverified]` markers
should say so in its summary.

③ **Cross-check disputed facts against a second independent source.** When two
sources disagree, cite both readings with their own ids and quotes, and say
which you weight and why. One source is reporting; two independent sources are
corroboration.

④ **Verify with the evidence gate and render the evidence block:**

```bash
python "$S" verify report.md --evidence --min-coverage 0.5
python "$S" render --style evidence --replace-in report.md
```

`--evidence` fails the draft if any cited source has no attached quote. The
`evidence` render style prints each source's quotes beneath its URL, so the
deliverable shows claim → source → exact supporting text with nothing taken on
faith. Use `--replace-in <draft>` to rewrite an existing Sources block in place
(idempotent — safe to re-run after attaching more quotes); `--cited-in` prints
to stdout instead. Both emit the heading `## Sources` (`--style plain` emits
`Sources:`).

**What `--min-coverage` counts.** Coverage is
`sentences with declared provenance / prose sentences`. A prose sentence is a
non-empty line fragment of 4+ words after the Sources block, headings (`#`),
table rows (`|`), and fenced code are dropped; blockquote markers are stripped.
Provenance is declared by either a `[n]` citation or an `[unverified]` marker,
so a sentence carrying both counts once. Run `verify` without a threshold first
and read the `info: stats:` line to see the counts before picking a number.

## Auditing a Claim Thread

When the user hands you someone else's post, thread, or viral claim and asks
what it means, the deliverable is a verdict, not a summary: what is asserted,
which parts replicate, where the reasoning outruns the evidence, and what would
settle it. These four rules carry most of the weight:

- **Split the post into reported facts and inference.** Venues, dates,
  organizations, quoted people and their stated roles are checkable. "This
  implies", "expect an announcement", and crescendos about the future are not.
  Audit the first set, then judge the second as interpretation and label it so.
- **Open every source the post quotes, and read its opening lines.** Viral
  posts lift the middle of a thread and drop the caveat that frames it: a
  "here is what we should prepare for" thread reads as "it has already
  happened" once the first line — the one saying the rumors are "some blown
  up, others flat out wrong" — is omitted. The opening line is where the
  author's actual stance lives.
- **Count every "N of N" claim.** Enumerate the names yourself against the
  source list. Near-total overlap is usually real; exact tallies often are not.
  Reporting the precise number is the cheapest proof the audit happened.
- **Calibrate to the most credible named source's own hedge, not the loudest
  quote.** If a researcher's blog says the breakthrough "will not lead to
  imminent danger for any currently deployed systems", that sentence is the
  finding and the poster's extrapolation is commentary.

Also check the primary page's status rather than the post's description of it
(an organization's "forthcoming statement" link either resolves to text or it
does not), and translate technical claims into blast radius — which deployed
systems actually depend on the primitive in question, and which do not.

- **Gloss every term the verdict relies on.** "Lattice", "KEM", "estimator",
  "module-LWE" carry no meaning for most readers. One clause of definition at
  first use costs a line; skipping it costs a whole follow-up turn that starts
  from zero.

### Technical and Scientific Claims

When the post asserts a result — an algorithm, a benchmark, a proof, a break —
the verdict turns on provenance, not on how confident the poster sounds. Walk
the claim to its weakest premise and score it there:

- **Place the claim on the ladder before weighing it:** vendor announcement →
  preprint → peer-reviewed → independently replicated → proven against a public
  challenge. Name the rung in the first line. A vendor's own scope disclaimer
  ("does not affect deployed standards") outranks every speedup figure in the
  same release.
- **Formal verification proves the implication, not the premise.** A Lean or
  Coq-checked theorem conditional on an unreviewed result establishes only that
  the authors derived their corollary correctly. Find the imported axiom and
  check *that*; a chain of machine-checked lemmas routinely sits on one
  unchecked assumption carrying the entire claim.
- **Convert asymptotic claims to a number at the deployed parameter size.**
  O(·), "subexponential", and p^o(1) say nothing until evaluated where the
  system actually runs. A result can be worse than the best existing attack at
  every deployed size and still be a real asymptotic advance — a galactic
  algorithm. Compute the cost at the deployed size and locate the crossover
  instead of repeating the headline.
- **Sort a cryptanalysis claim by what it actually broke:** implementation bug
  → reduced rounds → benchmark or challenge instance → retired or never-deployed
  scheme → deployed system at full parameters. Only the last is a security
  event. Saying which rung it occupies *is* the answer to "is this bad".

Fresh primary artifacts have no secondary coverage yet, and a summarizer asked
about one will often deny it exists. For anything hours or days old, go to the
artifact itself — repo, preprint, commit log — and date it from the commit, not
from the post's "just published".

When the ask is "what does this mean / what are the implications" rather than
"is it true", deliver the implications brief, not the audit: verdict first,
then what the artifact actually is, then the parts the poster underplays, then
consequences by category, who gains and loses, and what would change the
picture. Full method, sorting tables and the report skeleton:
`references/technical-claim-triage.md`.

### Inferring an Undisclosed Result

When the claim is credible but its content is withheld — a lab confirms work, a
committee convenes, nobody says what — the audit becomes an inference problem
and the metadata is the evidence. Four moves carry it:

- **Read the agenda as a pipeline**, not a programme: group sessions by
  function (what to attack / how to attack / how to measure / how the cost is
  computed). The function that appears last names the shape of the claim — a
  session on estimators means a cost model moved, not that a scheme fell.
- **Weight roster absences above presences.** Presences are noisy; organizers
  invite friends. Absences are informative — a disclosure body for one class of
  break is not staffed entirely with specialists in another. The missing
  specialties are the strongest single argument available.
- **Borrow the attack style from the same actors' last demonstrated result.**
  Capability generalises before targets do.
- **Score candidates against the field's own published significance
  threshold** — a named researcher's "this would matter if it cost N bits" —
  rather than against the volume of the surrounding hype.

Deliver ranked hypotheses with coarse probability bands, each carrying its
supporting observation and its falsifier. A lone confident answer, or a
hypothesis with no falsifier, is the wrong shape. Full method and report
template: `references/inferring-undisclosed-results.md`.

`references/auditing-claim-threads.md` holds the fetch and page-history
recipes (mirror APIs, Wayback CDX and compressed raw replays) and the report
shape to deliver.

## Pitfalls

- **Registering after writing.** The ledger must be populated from tool output,
  not reconstructed from the draft — that reintroduces exactly the hallucinated
  -URL risk the numbering removes.
- **Renumbering mid-task.** Never hand-edit ids in a draft. Ids are ledger
  identities; if a draft cites `[4]`, `[4]` must stay that source. Run `reset`
  only between tasks.
- **Retyping URLs into the Sources block.** Always `render`. A hand-typed URL
  is an unverified claim.
- **Citing a search snippet as if you read the page.** A `web_search`
  description supports only what it literally says. Cite the extracted page
  when the claim needs the body — `web_extract` it first.
- **Over-citing.** Three ids on a sentence is the ceiling; a citation on every
  clause makes text unreadable and hides which source carries the load.
- **Taking a post's date from its content.** Read `datePublished` (or
  `<time datetime>`) out of the fetched HTML — not the release the post discusses,
  and not the date you happened to file it under. A dev blog written a year after
  the patch it analyses mentions that patch's year in every paragraph, so a
  context-inferred date can be off by a year and silently corrupts every "as of"
  claim downstream.
- **Citing the ledger in code/config artifacts.** Source comments belong in
  prose deliverables and doc headers, not inside generated code.
- **Parallel subagents.** Each subagent has its own working directory; point
  them all at one ledger with `--ledger` (or `HERMES_CITATION_LEDGER`) if their
  outputs get merged, otherwise their ids will collide.
- **Quoting from a snippet instead of the page.** Evidence quotes must come
  from the extracted page text, not a search-result description — `web_extract`
  first, save the text, then `quote --from` that file.
- **Paraphrasing into `quote --text`.** The verbatim check will reject it; the
  fix is to find the actual sentence, not to reword until something matches.
- **Using `[unverified]` as an escape hatch.** It marks the rare claim that
  genuinely cannot be sourced; if most sentences carry it, the task needed more
  retrieval, not more markers.
- **Hand-editing the Sources block.** Use `render --replace-in <draft>`; slicing
  the file yourself risks a stale or duplicated block that `verify` then flags.

## Verification

```bash
python "$S" verify report.md --strict --min-coverage 0.5
```

Green means: every `[n]` in the draft exists in the ledger, the Sources block
lists exactly the cited ids with the ledger's URLs, and the cited share of
source-bearing sentences meets the threshold. Read the warnings even when the
exit code is 0 — uncited registered sources usually mean a claim lost its
attribution during editing.
