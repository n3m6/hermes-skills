# Status and completion audit (WWX)

Use when the owner asks how much is built, what remains, what the biggest gaps
are, or what to do next. Answer from the repo's own instruments, not memory:
status prose lags the build, and LOC is not progress.

## Read, in this order

1. `docs/status.md` — "Current build", "What is deliberately a placeholder",
   "What is next", and the crate table. It is informative, not a source of
   rules. Its placeholder block is the stalest part: cross-check every claim
   against §16.3 and the code before repeating it.
2. `docs/design/16-production-scope-risks.md` §16.3 — the authoritative build
   order, including lettered sub-steps (7b, 7d, 7e, 8a). A step is done only
   when its milestone doc says so; "D1–D9 implemented" is not "accepted".
3. `python3 tools/evidence.py questions` — parse the JSON and count `pending`.
   Run it; do not quote a remembered count. The pending items are the decision
   debt, not the build debt.
4. The owning milestone docs for the step in question (`docs/milestone-*.md`):
   phase list, acceptance tests, and what is explicitly deferred.

## Verify a system is built, not merely specified

- Use `search_files` over `crates/` for the system's named type, command or
  phase. A design section with no type and no command is a spec.
- Search the tests and the content schema for the same names; a type with no
  acceptance test is unqualified.
- Check `apps/ui/README.md` for the client's real state. A renderer module is
  not a client; no transport, navigation or map means no playable product.

## Scale, not completion

`for d in crates/* apps/*; do printf '%s ' "$d"; find "$d" -name '*.rs' -print0 | xargs -0 wc -l | awk '$2=="total"{print $1}'; done`
gives size. Use it to say the simulation is large, never as a completion
percentage. LOC counts tests and scaffolding.

## Answer shape

- Lead with one verdict sentence: what is built, what the last big system is,
  and whether the remaining work is simulation or product.
- Separate MEASURED facts (build step, pending count, placeholder list, LOC)
  from JUDGMENT estimates (percent complete, gap ranking). Label every estimate.
- Give two completion readings when they differ: simulation systems vs
  shippable game. The gap between them is the product work.
- Name remaining work as build steps and blockers, not themes. "Step 8, then the
  general AI, then the client" beats "polish".
- Rank gaps by what unblocks the most other work. The general AI and the client
  usually outrank more mechanics; say so and defend it.
- Flag decision debt that sits on the critical path (commercial-vs-personal,
  win rate, hosting and transport) and say it is cheap now, expensive after the
  dependent build.

## Pitfalls

- **Status prose is dated.** A line can still say a system is not started after
  its milestone landed. Verify before repeating.
- **"Implemented" is not "accepted".** Milestone docs distinguish machine
  acceptance from owner review; keep the distinction.
- **A design doc is not a build.** This repo is design-first; a complete section
  with no Rust type is the normal state before a step, not evidence of
  completion.
- **Do not average percentages.** Weighted-by-systems and weighted-by-product
  answers are both honest; one blended number hides the asymmetry that matters.
