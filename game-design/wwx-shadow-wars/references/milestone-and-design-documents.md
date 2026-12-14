# Milestone and design documents

Procedure for adding a design section, a companion document, a milestone brief
and its shape/preplan in WWX.

## When to use

- Adding a new design section or a companion to an existing one.
- Writing a milestone brief and its preplan.
- Parking work the owner has explicitly deferred.

## First read

1. `docs/design/index.md` — section list and status legend.
2. `docs/design/16-production-scope-risks.md` §16.3 — the numbered build order.
3. The most recent milestone of the same shape (`docs/milestone-8a-technology.md`
   and its preplan) — copy the structure, not the content.
4. `docs/design/00-open-questions.md` — the PENDING section and the
   "SECTIONS AND THEIR PENDING ITEMS" index.
5. `docs/design-docs.md` — the document table.

## Choose the shape

- **Companion design doc** (`NNx-topic.md`) when the owning section carries a
  long deferral history or many dated amendments. Do not rewrite that history.
  Add a one-line pointer at the top of the owning section and put the new design
  in the companion. The record survives and the new authority is explicit.
- **New numbered section** only when no existing section owns the topic.
- **Deferred brief** when the owner says the work comes later: state what is
  already decided, the scope guard, what the document owns and does not own, the
  questions to answer when it opens, a data-model sketch, dependencies and a
  start condition. Mark `[PROPOSED - DEFERRED YYYY-MM-DD]`. Do not design the
  system in advance — a parked brief is scope control, not a half-build.
- Deferred docs are **not** W-items. Put them in a "DEFERRED DESIGN DOCUMENTS"
  block in the register and in the index; their questions enter PENDING only
  when work starts.

## Milestone brief shape

- Header: `Status: Normative when started` (or `Normative for the build`).
- Design home and seams; scenario; the line that the design is the source of
  truth and wins any disagreement.
- Baseline versions with "re-read at build time; a version quoted after the first
  code change is wrong".
- §1 what it is; §2 what it is not (the trap list); §3 build specification;
  §4 phases D1–D9 with a deliverable and an exit each; §5 acceptance (machine,
  human walk, what it does not prove); §6 balance keys; §7 out of scope; §8 risks;
  §9 hand-off.
- Name the owner rulings the build needs; keep the doc a proposal until they are
  ruled.

## Preplan shape

- Why now; what the current code actually is (measure it); the design problems;
  the chosen shape; what was rejected and why; the rulings needed with a
  recommendation each; build order and file map; acceptance shape; content
  pilot; risks; hand-off.
- It is the argument, not a second spec. It may differ from the milestone on
  detail; it may not differ from the design.

## Registration checklist

1. `docs/design/index.md` — add the section line; update the status prose when a
   deferral is lifted.
2. `docs/design-docs.md` — add the table row; use `— (authored in-repo,
   YYYY-MM-DD)` when there is no Drive document.
3. `docs/design/00-open-questions.md` — add new owner decisions to PENDING (see
   the pitfall below) and add the IDs to the "SECTIONS AND THEIR PENDING ITEMS"
   line.
4. `docs/decisions.md` — one settled entry for the scheduling or authorisation,
   with links; do not record unsettled mechanics as settled.
5. `docs/design/16-production-scope-risks.md` §16.3 — insert the step in the
   build order.
6. The owning design section — a top pointer to the companion.
7. Verify with `python3 tools/evidence.py questions` (pending count and new IDs)
   and `python3 -B tools/check_agents.py`. A docs-only commit skips the Rust
   gate; do not report a Rust check as a receipt.

## Pitfalls

- **A new W-item must sit inside the PENDING section.** `tools/evidence.py
  questions` cuts the PENDING block at the first line matching `^CLOSED` after
  the `PENDING - NEEDS THE OWNER'S DECISION` heading. Items added near the
  "BLOCKING RULES" block, after any CLOSED block, are silently not counted.
  Insert before the first CLOSED block and verify the pending count moved.
- **Design docs use two trailing spaces for hard line breaks.** A multi-line
  patch anchor copied without them will not match. Anchor on a distinctive
  single line, or a short span with no trailing whitespace.
- **Do not renumber steps.** A cross-cutting milestone inserted after step 8 is
  `8b`; steps 9 and 10 keep their numbers. A companion is `07a`/`11a`, not a
  renumber of the owning section.
- **Do not encode binding rules only in a milestone.** The design owns each
  rule; the milestone points to the section that owns it.
- **Do not add a field without a reader.** Every field in a data-model sketch
  needs a consumer or an explicit sketch marker.
- **Do not let a deferred doc grow into a design.** If the owner said later, the
  brief stays a brief; the questions are the deliverable.

## Commit

One docs commit on `main`; `git pull --rebase --autostash origin main`, then
push. Message scopes as `docs(design):` and names the new authority.
