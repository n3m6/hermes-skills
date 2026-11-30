# Auditing a Claim Thread

Procedure for "explain this thread / post" when the post asserts facts about the
world. The goal is a verdict the reader can act on: what is asserted, what
replicates, where the argument outruns the evidence, and what would settle it.

## 1. Retrieve the post, its thread, and its images

- Mirror APIs give the full post as JSON with no auth: `api.fxtwitter.com/HANDLE/status/ID`,
  fallback `api.vxtwitter.com/...`. Take `text` (untruncated), `created_at`,
  `author`, engagement counts, `media.all[].url`.
- A self-thread is separate post IDs. Find the continuations by searching the
  root URL or `from:HANDLE`; posts often also land in web search results with
  their text, which is enough to identify a "Receipts" follow-up.
- Download every image with `?name=orig` and run it through `vision_analyze`.
  In receipt-style threads the screenshots *are* the argument.

## 2. Inventory before judging

Write the claim out as two lists:

- **Replicated facts** — event, venue, date, organization, named people, their
  roles, quoted sentences, a page's current wording.
- **Inference** — "this implies", "I expect an announcement", "everything will
  break".

Audit list one exhaustively. Then state what list two is: interpretation, and
whether it is supported by list one or merely adjacent to it.

The most common shape of a misleading thread is accurate list one, borrowed
credibility, then an unearned leap in list two. Naming that structure is more
useful to the reader than debunking any single fact.

## 3. Verify each load-bearing fact at its own primary source

| Claim shape | Where to check |
|---|---|
| A conference / workshop happened | Its own site: program, venue, organizers, hosts. The live program is the truth for "what it says now". |
| "Every speaker at X is a member of Y" | Fetch both rosters and enumerate the intersection in code. Report `n of m`, not "all". |
| An organization exists and is poised to say something | Its own domain, and the statement URL itself rather than the homepage blurb. "Forthcoming" means unsaid. |
| Someone said a sentence | Open their actual thread/article; read the first post and the last, not just the excerpt. |
| A person's role / prior work | Their own post or page beats a third-party summary. |

## 4. "The page said X before it was edited"

The Wayback CDX API lists captures; the `id_` modifier returns the unmodified
original. Raw replays arrive compressed, so detect and decompress before
parsing — otherwise you get mojibake and wrongly conclude the capture is empty.

```bash
curl -s "https://web.archive.org/cdx/search/cdx?url=DOMAIN&output=text&fl=timestamp,statuscode,digest&collapse=digest"
curl -s -L "https://web.archive.org/web/TSid_/https://DOMAIN/" -o snap.bin
file snap.bin                                  # gzip or zstd
(gunzip -c snap.bin || zstd -dc snap.bin) > snap.html
```

Limits worth stating in the answer:

- A capture taken *after* the edit only proves the current state.
- Inline JS-rendered pages archive poorly; a 200 with a tiny body is a shell,
  not a snapshot.
- When the only earlier capture predates the event or is absent, say plainly
  that the old wording rests on the poster's own screenshot and is not
  independently archived. Do not quietly promote a screenshot to a verified
  archive.

## 5. Find the independent read

- Wire coverage of the same rumor usually states what *nobody* has shown yet.
  That negative sentence is the most valuable line in the whole search.
- Look for the named experts' own words rather than the quotes about them.
- Look for practitioners explaining why their system is or isn't exposed. It
  converts an abstract claim into blast radius: which deployed systems depend
  on the primitive in question, which do not.

## 6. Report shape

Six blocks, in this order — it front-loads the answer and keeps the verdict
separable from the evidence:

1. **What it claims** — the post's assertions as bullets, attributed and dated.
2. **What actually checks out** — each verified fact, with the primary source
   named in-line. Include the near-misses ("the wording changed, but the old
   version exists only in his screenshot").
3. **Where it overreaches** — the omitted caveat, the miscounted roster, the
   clarification the poster skipped, the leap from fact to implication.
4. **The defensible version** — what a careful reader should actually believe,
   usually narrower and sourced to the calmest credible voice.
5. **Why it spreads** — the surrounding real context that makes the leap feel
   plausible. One or two lines; this is what the reader came for.
6. **Bottom line** — what to watch to settle it (the blank statement page, the
   next publication) and whether anything needs doing today.

Keep quotes short and exact. Name the account's incentives only if they are
load-bearing; the reader usually wants the facts separated from the spin, not a
character assessment.
