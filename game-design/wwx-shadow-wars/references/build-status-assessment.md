# Build status and gap assessment

How to answer "how much is done", "what is missing", "what is left after X"
and "what would commercial take" for WWX.

## Rule

Answer from measured repo state, not memory. Lead with the verdict, then the
evidence. Label every judgment percentage as a judgment; label every estimate
with its unit cost and assumption.

## Measure

- `docs/status.md` — current build, crates table, "what is deliberately a
  placeholder", "what is next". Status is informative and can lag a design
  change; cross-check the code before quoting it.
- `docs/design/16-production-scope-risks.md` §16.3 — the numbered build order.
  Count steps built versus not; a lettered step is part of a cluster.
- `python3 tools/evidence.py questions` — the register's pending W-item count.
- Content counts from the JSON: states, provinces, regions, sea zones, research
  nodes, organisations, figures, events. File sizes separate data from
  narrative: a large geometry/province file and a tiny figures/events file is
  the content gap in one line.
- `crates/ai/src` and `crates/ai/src/policy` — what the AI actually is today,
  not what the design says it will be.
- `apps/ui/README.md` — what the client actually is (renderer scaffold versus
  browser app).
- A rough Rust line count per crate is scale, never completion.

## Separate three axes

1. **Design** — sections drafted, pending W-items, rulings still needed.
2. **Simulation** — build-order steps built; code exists and is tested.
3. **Product** — client, onboarding, localisation, content volume, balance,
   legal and ratings, support.

A common honest answer is that simulation is far ahead of product. Say so; do
not average the axes into one number.

## Gap ranking

Rank by what blocks the game, not by what is easy to build:

1. the general AI — an inert world makes every other system decorative;
2. the client and map — the game is unshippable without them;
3. core-loop breadth (missing verbs and content);
4. narrative, anchors and the endgame;
5. the scoreboard and victory at scale;
6. calibration, content volume and onboarding.

Name the one decision that changes the answer. A pending product decision
(commercial versus personal, hosting model) can dominate every engineering gap.

## Commercial question

- Content is the long pole. Estimate in person-years, with unit costs for
  figures, great and regional anchors, fallback templates, authored events,
  research nodes, organisations, localisation words and portraits.
- Compare shapes, not exact counts. Paradox's bill is dominated by per-country
  bespoke content; a template/anchor design is the saving grace and should be
  credited.
- Add the non-content bill: client, AI, localisation infrastructure, legal and
  ratings, QA, marketing and post-launch support.
- Give a range with assumptions and label it. Do not invent precise competitor
  counts.

## Pitfalls

- Do not quote a stale status line as current.
- Do not call a section "built" because a milestone document exists. Find the
  code or say "spec only".
- Do not present a percentage as measured. Say "judgment" and show the measured
  facts beside it.
- Do not answer with a flat list of everything missing. Rank it and name the
  critical path.
