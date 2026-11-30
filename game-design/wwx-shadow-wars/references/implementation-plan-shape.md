# Implementation-plan shape (self-contained handoff)

Use when the owner asks for a plan, build brief or handoff for a WWX change.
The document is written to `docs/`, gets a row in `docs/index.md`'s plan table,
and must let another agent start without reading the chat transcript.

## Non-negotiables

- **Verify every "today" claim in code**, not from the design doc or `status.md`.
  Label anything that exists only in a design data model as **design-only**.
- **Name the owner rulings** this plan depends on, with the date, and say where
  each is recorded (owning design section + register). A plan that silently
  assumes a ruling is how a build contradicts the design.
- **Do not promise an unchanged hash** when adding persisted fields. State that
  hashes move, and use a paired observable-series comparison as the proof.
- **Choose names that cannot collide.** Check the content tree and the command
  vocabulary before writing: `content/policies` is AI policy, `law`/`pact/NN` is
  the simulation-law version, `content/schema/politics.schema.json` is state
  politics. A new political law type may need a distinct word (`Statute`).
- **One schema bump per plan**, up front: define the shapes for every phase in
  Phase 1 so later phases add data, not schema.
- **Do not add a tick phase** unless no existing phase can host the work. Check
  `content/balance/phases.json` and what each phase already reads/writes.
- **Bump truth/view/protocol/campaign/save versions** as fields and views land;
  the plan lists which per phase, not just at the end.

## Required sections

1. **Status line** — plan/owner-ruled/Normative, the revision it was written
   against, and the one-sentence purpose.
2. **Purpose and audience** — who can execute it, what they can assume.
3. **Context pack** — the game in one paragraph; a reading-order table with
   exact paths; a code map of the files the plan touches; **what exists**
   (verified) and **what is missing** (with evidence: a grep result, an absent
   type, a zero hit count).
4. **Owner rulings** — numbered decisions, each with the choice made and where
   it will be recorded. Include a Phase 0 task for the recording itself.
5. **Shared engineering contract** — determinism, truth vs derived, phase
   contracts, hash/version bumps, content schema, performance budget, fixtures,
   tests, gate, naming collisions. One place, applies to every phase.
6. **Target model** — concrete structs and formulas, in the repo's idioms
   (fixed-point ppm, `Id<T>`, stable string ids), enough to implement without
   inventing arithmetic.
7. **Phase 0 + N playable phases**, each with:
   - a playable promise (what the player can now do or see);
   - exact rules and formulas;
   - data and content added;
   - code touchpoints (paths);
   - tests (unit, CLI, determinism, campaign);
   - exit criteria and **not in this phase**;
   - what the player-facing surface is called.
8. **Cross-phase verification matrix** — rows for tests, CLI, determinism,
   hash, campaign re-record, gate, AI.
9. **Traps** — the repo-specific ones that cost time, each with its mechanism.
10. **Handoff checklist** — what to read and run before starting; per-phase
    completion list including the playable walkthrough and the commit note.
11. **Appendices** — the external reference model in condensed form, and a
    glossary of new terms, so the plan does not depend on another document.

## Shape rules for the phases

- **Playable** means a named CLI surface plus a player-visible consequence, not
  "the model exists". Each phase must be demonstrable in one session.
- **Order by dependency, not by ambition.** A movement's payoff is pressure on a
  bill, so the bill lands first. Say the sequencing constraint explicitly.
- **Keep each phase's non-goals explicit.** The repo's failure mode is scope
  creep inside a phase, not a missing phase.
- **Put acceptance in observable terms** (shares sum to 1e6, a band changes, a
  law fails after three setbacks, the same votes produce different clout) rather
  than "implemented".

## Delivery checklist

- [ ] Plan written under `docs/` and added to `docs/index.md`'s plan table.
- [ ] No design-doc tags or stamps touched (this is not a design document).
- [ ] Every numeric/structural claim about the current build verified in code.
- [ ] The owner rulings named, with the Phase 0 recording task.
- [ ] Cold-read test: could an agent who has never seen the chat start Phase 0
      from this document alone?
