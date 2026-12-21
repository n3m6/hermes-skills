# Design review against the build (procedure)

Use when the owner asks for a game-design review, an appeal analysis, a
"what is working / not working / what should I improve" answer, an options paper
about a system, a "how big would switching X to Y be / what would it imply"
scoping question, or supplies feature notes and asks for design ideas. The
design docs are only half the evidence: the review must
distinguish **designed**, **built**, and **passes its own acceptance axes**, or it
will praise systems the build does not have.

## Procedure

1. **Read the owning sections, not the whole set.** Vision (01), the core framework
   (02), and the section that owns the question (05 population, 06 economy, 07
   military, 08 covert, 09 diplomacy, 12 UX, 15 balance, 16 build order). Then read
   `docs/status.md` and the **milestone acceptance record** for the system in
   question. The acceptance table, not the status bullet, says which axes fail.
2. **Build and probe.** `python3 tools/job build -p wwx-cli` (ci profile) and run a
   short surface probe with piped stdin: `printf 'open iran\n\nquit\n' |
   target/ci/wwx play --seed 3`. Each blank line advances a month. Three to six
   months is enough to see the opening, the decision surface and the world feed.
   Do not call it a playtest; it is a surface read.
3. **Name the playable surface explicitly.** The scenario's date range, the verbs
   with `slice: true`, the number of authored opponents, and what is unbuilt. The
   content file's 21 verbs are not 21 playable verbs; a century design is not a
   century build.
4. **Check the acceptance axes before praising a system.** An economy can be 138
   law revisions deep and still fail its price, basics, weak-state-tail or recovery
   rows. Quote the failing axes; do not call a milestone finished because its
   implementation landed.
5. **Score depth on the right properties.** State richness, coupling, trade-offs,
   counter-play, legibility and variance. A high state count with low legibility is
   a simulation, not a deep game.
6. **Write the result as a dated `docs/*-review-*.md`** with **Status: analysis,
   not normative**, the reviewed revision and pins, the evidence numbers, and a
   prioritised improvement list ending in an acceptance sketch. A review is not a
   design document: do not add it to the numbered `docs/design/` set, do not mirror
   its items into the register, and do not edit a design section to carry it.
7. **Separate the three states in every claim.** "Designed but unbuilt", "built
   but failing its acceptance", "built and witnessed" are different sentences.
   Do not let the first become the third by prose.

## Options paper (a different deliverable)

When the ask is "what are my options", do not answer with a single recommendation.
Write the paper in this order: (1) what the code does today, with the exact write
sites; (2) what the thing should be — the design frame; (3) the option/path menu,
each with its gate, cost, risk, reuse and implementation weight; (4) the
architecture choices and their trade-offs; (5) the recommended package; (6) an
acceptance sketch; (7) the open questions only the owner can answer. Put the
headline and the recommendation in the chat reply as well — the owner should not
have to open the file to find the answer.

## Change-impact scoping ("how big would switching X to Y be?")

A scoping question is a chat answer unless the owner asks for a written record:
a size verdict, the implications across the system, and the cheapest path that
would satisfy the owner's actual goal. Do not write a build plan or options
paper unless asked.

1. **Read the owning design section before the code — status tags and
   arithmetic included.** A `[DECIDED]` block often already priced the
   alternative: `02-core-framework.md` §2.2's tick table says a daily world tick
   is 36,500 ticks, 0.79 s/tick at the 8-hour century target, "the world
   outruns the player's ability to read a notification". Quote the decided
   target the change would break rather than re-deriving it.
2. **Split the question into its readings before costing one.** "Switch to a
   daily clock" is at least three changes: a display-only calendar day, a
   sub-month operation tier, or the world tick itself. Give each a rough size
   and analyse the expensive one. Check whether the cheap reading is a seam the
   design already declared (a tier that exists as a shell — see
   `docs/status.md`) and make implementing that seam the recommendation.
3. **Count the blast radius before writing prose.** Per-crate concept counts,
   files against total `.rs`, `#[test]` count, the unit's keys in `content/`,
   balance leaves, and the horizon bounds:

   ```sh
   for d in crates/*; do
     printf '%s %s\n' "$(grep -rn '\bTick\b' --include='*.rs' "$d" | wc -l)" "$d"
   done | sort -rn
   grep -rl '\bTick\b' --include='*.rs' crates | wc -l
   find crates -name '*.rs' | wc -l
   grep -rn '#\[test\]' --include='*.rs' crates | wc -l
   grep -rho '"[a-z_]*months[a-z_]*"' content --include='*.json' | sort | uniq -c
   ```

   For scale, the clock question measured `Tick` in 393 of 855 `.rs` files
   (5,749 occurrences), 655 files mentioning month, 4,123 tests, 238
   `*_months` keys in content (145 of 1,285 balance leaves). Re-measure and say
   what was counted.
4. **Walk the layers that carry the assumption**: the time type and its
   accessors/week mapping (a 365-day year still needs a leap-year and stray-day
   rule); the phase loop and its content phase contract; the settlement owner
   (`systems/economy.rs::month` — monthly postings, commitments, bounds, exact
   closures); the per-system rate laws and durations (population drift,
   one-battle-per-month in four weekly rounds, politics terms, research flows,
   AI cadence); the wire protocol and clients; determinism and saves; pacing
   and the measured performance gates.
5. **The determinism break is the one-way door.** Draws are
   `hash(seed, purpose_tag, entity_id, tick)` (design §13.1,
   `docs/determinism.md`), so a tick-basis change alters every draw on the same
   calendar date: replays, continuity checkpoints, stored campaigns and golden
   fixtures all break. Old saves refuse by name or run frozen content
   (§13.6). Call it a campaign-contract bump, not a migration.
6. **Quote the benchmark and the felt cost, not one.** Design §13.8 and
   `docs/build-and-test.md` hold the release numbers (ms/tick, late/early
   ratio, memory, journal); the live `wwx play` session is seconds per month and
   superlinear (see the playtest traps). The benchmark was taken on another box
   and is not what the player feels.
7. **Close with the cheaper path and a spike.** If the full change is still
   wanted, name the smallest experiment that would de-risk it (step one law at
   the new cadence; measure drift and cost) before committing.

### Sub-month tiers: the weekly operation clock

When the option is the weekly operation clock (the two-tier design's second
tier, §13.2) rather than a daily world tick, the monthly world, its rates and
the 13-phase contract stay put; scope it on these points.

- **It is a shell today.** `time.rs` has `Week`, `weeks_in_month`,
  `weeks_before`, `week_of`, 5,200 weeks a century; `Sim::week()` exists;
  `Sim::operations_running()` returns `false`; `Crisis` carries `week` and
  `active_weeks` (never incremented). §17.15.4 already puts
  `advance_operation_clock()` after the phase loop.
- **A closed weekly set**: only running programme stages and crises — cost
  tracks activity, not world size. War's four weekly rounds live inside the
  monthly war phase, not this clock. Economy, pops, research, elections and AI
  strategic planning stay monthly; no rate rebalance.
- **The month is the session/save transaction boundary — the real work.**
  `Session::advance(months)` completes whole months and
  `PlayerSession::advance_with_observation` observes only between months; the
  continuation envelope records decisions by month, keeps one hash per month
  (`monthly_hashes`/`checkpoints`, 1,200-month cap) and rebuilds the whole
  month prefix on failure. A stop at week k of month m needs week-stamped
  decisions, per-week checkpoints, week-granular advance/stop and a new
  continuation format — the "mid-month weekly clock/save architecture" that is
  one of the three blockers holding B5 (with step 8a and step 8).
- **Programmes go week-stepped.** `Stage.months` + `months_served` (9
  programmes, 21 stages, 1–18 months) are re-authored in weeks or mapped onto
  the 4/5-week month. Monthly charges, upkeep and `exposure_a_month_ppm` stay
  monthly accounting — charge on the month, not per week. A week-timed
  resolution draw needs a week-qualified key.
- **Crises are the main customer and already decided** (§9a.6, W-284): weekly
  posture, offers live at week start, 13 active weeks, freeze/reopen, no
  per-week prompt. Today threshold crises settle on the monthly tick
  (`systems/war/crisis.rs::month`). Weekly crisis actions need a scoped weekly
  AI path for participants — W-044's AI budget is inside the monthly tick, so
  do not run the whole AI weekly.
- **The week mapping becomes player-visible.** `weeks_in_month` gives
  Mar/Jun/Sep/Dec five weeks and the rest four (4×8+5×4=52) and `decisions.md`
  still records this mapping as an implementation decision the design has not
  confirmed. Ratify it before a weekly deadline ("13 active weeks" is not three
  months) reaches the player.
- **Interrupts and wire.** INTERRUPT hooks at week boundaries; `advance N
  months` must be able to stop mid-month; `unrun_months`, `months_ran` and stop
  reasons need a week position; protocol version bump (`wwx/87`).
  `Calendar.week` already exists in the view.
- **Performance holds if the tier stays sparse** (the hook returns false
  today; 5,200 idle checks a century cost nothing), but it sits outside the
  13-phase CI order contract and needs its own read/write contract. §2.2 prices
  it at 5.5 s/step at 8 h — four invisible steps inside the 24 s/month decision
  budget.

**Pitfall — `content/balance/balance.json` floods grep.** Its `$comment` is
tens of KB of calibration rationale on one line; a grep on the file returns the
whole comment. Load it with Python and walk the leaves (e.g. count keys
containing `month`) instead.

## Phased build plan (after the choice)

When the owner has chosen an option and asks for a plan, write
`docs/*-build-plan-YYYY-MM-DD.md`. The shape that worked:

1. **Rulings implemented** — the owner's answers as a table (R1..Rn), each with its
   consequence. No plan starts from an unmade decision.
2. **Invariants** — the contract in numbered I1..In (what `patron`/`senior` mean, what a
   coup/treaty/election/press writes, what coverage/extraction read, what is public).
3. **Data model** — fields, enums, hash, loader derivation, migration/refusal.
4. **The algorithm** — the consent formula or rule, its terms, refusal vocabulary and
   precedence, the zero-first state.
5. **Commands** — name, phase, issuer, cost, resolution, effects, refusals.
6. **Rights per rung** — each rung's capability, its reader and its measurement; a rung with
   no reader is cut.
7. **Deliveries and phases** — A0..An, each with a deliverable and a *measured* exit; the
   first delivery contains every path the owner asked for; later deliveries add the treadmill
   and the other currencies.
8. **Version and evidence ledger** — one phase, one bump; truth/save when truth grows,
   campaign when a command is added, view/map/protocol when the projection changes, content
   when a balance key is added; re-record after every law-moving phase; the paired
   observable-series comparison, not the hash.
9. **Content/balance keys**, **projection/map/REPL**, **AI parity**, **acceptance** (machine +
   human), **degenerate strategies**, **risks**, and **what the plan does not do**.
10. **Appendix** — the exact design-section amendment text and the first three commits.

Before writing it, ask 3–5 scope questions that would change the phase structure, each with
the recommended option first. The owner answers in bulk; the plan must follow the answers,
not re-open them. Store the plan in `docs/` and commit it with a `docs:` prefix; the owner
expects a pushed document, not a chat-only answer.

## Proposing a new system from feature notes

When the owner supplies feature notes and asks for ideas, the deliverable is a
design argument that docks into the settled design, not a feature list.

1. **Read the owning section, its code map and the register first.** Name which
   existing section owns each adjacent mechanism and what the new layer does NOT
   replace. A proposal that re-opens a settled ruling is rejected on sight.
2. **Map every note onto an existing substrate.** The mechanic is the smallest
   change to fields the build already has (`senior`, `tier`, `Relationship`,
   legitimacy, beliefs, budget lines). If a note needs a new economy, a second
   loyalty model, a second clock or a new resource, the proposal is wrong — say so
   rather than inventing the substrate.
3. **Name the failure shape the proposal must avoid.** "A stored cohesion meter
   will drift from the members it summarises"; "a crisis minigame with its own
   meters duplicates the diplomacy it is meant to serve". The owner accepts real
   complexity for systems he judges genre-necessary, but not a second scoreboard.
4. **Present numbered decisions, each with a recommended default.** He answers in
   bulk ("1-3 and 5-7 I like"). Make each item a ruling that changes code, keep
   the block small, and put the recommendation inline — not in a closing summary.
5. **When he questions one item, verify the system fact in the code before
   defending it.** He may use a different term (world tick vs operation clock) or
   remember an older build. Cite the file that proves the distinction, then revise
   the mechanism, not the goal. The correction is the useful part.
6. **Write the approved set into the owning design section, not a chat-only note.**
   Owner-approved items become `[DECIDED]` with a date; everything else stays
   `[PROPOSED]`. Six approvals out of seven is not approval of the seventh — leave
   it `[PROPOSED]`/`[OPEN]` and mirror it into the register. Never write "Ruling"
   for an item he did not answer.
7. **Keep the build order honest.** Separate what can be built now from what is
   gated by an unbuilt milestone (a crisis by the military step, arms control by
   the technology/nuclear steps). A design that assumes an unbuilt gate is a plan
   wearing a design's clothes.

## Gap review ("what else should we cover")

When the owner asks what is missing from a system, the deliverable is a
prioritised gap list, not a feature catalogue.

1. **Verify the gap against the docs.** Grep for the mechanism and its likely
   vocabulary. "No model" can mean prose only, a named table with no entities,
   or a real omission; say which. Do not list a gap the design already closes
   under another name.
2. **Separate missing systems from missing depth.** List only work that changes a
   decision. Detail that changes only the spreadsheet is a content pass.
3. **Cap the list.** Three major gaps, then three smaller ones that ride existing
   systems. An exhaustive list is a backlog, not an answer.
4. **For each gap:** why it matters, the smallest model that closes it, and what
   it must not become. The last clause is the scope guard.
5. **Name what you would NOT build and why.** This is part of the answer, not a
   caveat; it proves the list was prioritised rather than generated.
6. **Give an order and one recommendation.** The owner wants a verdict, not a
   menu of equals.
7. **If he parks the work,** write deferred briefs (see
   `design-change-propagation.md`) rather than leaving the gaps in chat.

Lead with the verdict. If the owner's proposal is half-right, name the wrong half
and the asymmetry that fixes it; agreement without the correction is not useful.

## Pitfalls

- **Another agent's diagnosis is a hypothesis until the write site is grepped.**
  Verify which function writes the field, not only what the docs or the other
  agent say. A symptom can be right while the cause is wrong, and a fix built on
  the wrong cause adds a verb that duplicates the existing path.
- **Content's verb count is not the playable verb count.** Read `slice: true` and
  `mechanic` in `content/verbs/verbs.json`; `mechanic: null` is unbuilt, and even a
  non-null mechanic is not necessarily exposed by the scenario.
- **The world feed is evidence about legibility.** In a short probe, count what the
  ledger prints, how many lines are the same event repeated per state, and whether
  the player's own orders are the largest category. A feed dominated by systemic
  chatter is a legibility finding, not a content finding.
- **A player-facing recommendation must name the action.** "Improve legibility" is
  not a finding. "Default every assessment to its binding term, put the other seven
  behind a detail command" is.
- **Do not review from the design alone when a binary exists.** The design says
  what the game intends; the probe says what the player sees. Cite the probe's
  numbers as readings, not thresholds.
- **Do not use the review to smuggle a design ruling.** Keep recommendations as
  recommendations; the owner rules, and the register records it.
- **Scope drift is the failure mode of an options paper.** When the owner names a scope
  ("only the verbs that move alignment"), park adjacent systems in a "later" section; do not
  let the paper grow into tech/military/UI.
- **A plan that promises an unchanged hash after adding persisted fields is wrong.** Use the
  paired observable-series comparison; the hash moves because truth grew.
- **A phase that ships live weights is not zero-first.** Ship weights zero and a named
  refusal, prove the formula with a test-only calibrated fixture, then activate after a
  matched control.
