# Design-change propagation (WWX)

Use when a change alters a RULED mechanic, a constant, or a model - not for prose
fixes. The design is duplicated across the design docs, the two milestone docs,
the balance doc and the decision record by design; the cost is that a partial
update leaves the old rule alive.

## The file set

| Layer | File | What must change |
| --- | --- | --- |
| Owning design section | `docs/design/07-military-deterrence.md` (or the relevant `NN-*.md`) | The model, its reasoning, constants, entities |
| Binding cross-reference | `docs/design/03-world-map.md` | Any sentence that states the old resolution; R2/W-026 binds 03.6 |
| Research/capability owner | `docs/design/10-technology-proliferation.md` | Gates, capability exceptions, tree constraints |
| Covert interface | `docs/design/08-covert-action.md` | Operations that target the new objects |
| Diplomacy/verification | `docs/design/09a-bloc-and-crisis.md` | Treaties, inspections, guarantees |
| Balance surface | `docs/design/15-balance-tuning.md` | Levers, constants, target metrics |
| Build spec | `docs/milestone-8-military-preplan.md` | Phase order, data, acceptance tests, build order |
| Build schema | `docs/milestone-8-military-deterrence.md` | Structs, keys, views, orders, versions |
| Record | `docs/decisions.md` | A settled-decision entry with the rationale |
| Status glance | `docs/design/00-open-questions.md` | The W-item line and any "WHAT RULED" note |
| Index | `docs/design/index.md` | The one-line section description |
| Glossary | `docs/glossary.md` | A coined term, or a term whose meaning changed |
| Document registry | `docs/design-docs.md` | A new design document, including a deferred one |

If the change coins or redefines a term, add or amend it in the glossary; two
names for one concept is a defect. A new document also needs a row in
`docs/design-docs.md`. If the change touches research availability, also update
`docs/milestone-8a-technology-preplan.md`; it is easy to miss because it is a
separate milestone.

## Procedure

1. Read the owning section and the binding section end to end. List every
   sentence that states the OLD rule before writing the new one.
2. Set status honestly. `[DECIDED YYYY-MM-DD - owner ruling]` only for what the
   owner actually ruled. Mechanical choices you made are `[PROPOSED]`, even when
   the request implied them. Never promote your own choice to DECIDED.
3. Put numbers in balance data and repeat them in one table in the design
   section. Say which are initial calibration and what evidence would move them.
4. Write the change as REPLACEMENT. Delete the old formulation and add a CLOSED
   marker naming the superseded model and why. Two ruled models in one section
   is the failure R2/W-026 exists to prevent.
5. Propagate in this order: design section -> binding section -> build spec ->
   schema/keys -> balance -> decisions -> open questions -> index. Each layer
   uses the previous one's vocabulary.
6. Grep the whole `docs/` tree for the old words and the old numbers, not just
   the section you edited: the old constant can survive in `decisions.md`, a
   preplan table, or a second design file. Fix every hit or state why it stands.
7. Resolve constraint conflicts in place. If the change contradicts a standing
   constraint ("no laboratory or building layer"), amend that constraint with a
   named exception and the reason. Do not leave two rules in force and do not
   silently override the old one.
8. Check documentation, then commit. `tools/check_indexing.py` is a Clippy scan
   and requires `--base`; it is not a docs check. `python3 -B tools/check_agents.py`
   validates the agent guides. A docs-only commit passes the pre-commit hook
   without Rust gates.
9. Commit as `docs(design): ...` or `docs(plan): ...` with section references.
   Run `git pull --rebase --autostash origin main` then push. Stage only the
   paths you changed: another agent also pushes to `main`.
10. Report verdict-first: what changed, where it landed, what is DECIDED versus
    PROPOSED, and the one calibration or fork that needs the owner's judgment.

## Deferred design documents

When the owner parks a system ("we will work on this later"), do not half-design
it inside the owning section. Write a brief and register it:

- File `NNx-topic.md` (e.g. `07a-second-strike.md`), header
  `[PROPOSED - DEFERRED YYYY-MM-DD]`, line 2 `v0.1 draft - last updated ...`.
- Sections: why it exists; what is already decided and must not be relitigated;
  what it owns and does not own; the questions to answer when opened; a
  data-model sketch; dependencies; a start condition. Keep one explicit scope
  guard naming what the document must not become.
- Register it in `docs/design/index.md`, the document table in
  `docs/design-docs.md`, and a "DEFERRED DESIGN DOCUMENTS" block in
  `00-open-questions.md`.
- Give it NO W-items yet. The questions enter the register when work starts;
  parking is not an open item.
- Cross-link from the owning section with `[PROPOSED - DEFERRED] ... see NNx`, so
  a reader of the spine cannot miss the open edge.

## Pitfalls

- **Date from the clock.** Run `date -u` before writing any dated marker. The
  session date in context drifts; a ruling written after midnight UTC gets
  yesterday's date and must be corrected across every file.
- **Numbers travel farther than names.** A summary sentence in `decisions.md`
  can repeat a constant changed in the design. Grep the number itself.
- **"War score" is not a system here.** The war model has a decision point and
  peace terms; use those words. A borrowed term invents a mechanic.
- **Enforceability.** A war aim is fake unless the settlement is defined (who
  signs, what is destroyed, what is inspected, how long it binds) and the
  failure effect is defined (rally, acceleration, legitimacy cost).
- **No omniscience.** Detection is a per-observer belief with confidence and a
  last-evidence date. If a rival "knows", say which observer and from what.
- **Physical assets need an economic owner.** If a mechanic adds buildings or
  facilities, name the budget and queue they consume; do not create a second
  economy.
- **Hard-wrapped prose breaks `patch` matches.** Design docs wrap at ~78
  characters with two trailing spaces. Copy the exact wrapped lines, including
  the line break and the two trailing spaces, into `old_string`; a sentence
  retyped as one line will not match, and a fuzzy match that omits the trailing
  spaces silently removes the hard break, collapsing the paragraph. When a
  sentence spans a line, anchor on the fragments either side of the newline.
- **Insert between sentences, never inside one.** When adding a block to
  wrapped prose, anchor `old_string` on a complete sentence's final line and
  start the new text after its terminator. Anchoring mid-sentence splits the
  paragraph, and the next line dangles after the inserted block; read the
  joined paragraph back after the patch.
- **Propagate as one atomic batch, not a loop of writes.** When a ruling touches
  N documents, build every `(old, new)` pair first, assert each matches
  **exactly once** across the target files, and write only if the whole set
  passes. A script that writes per pair leaves the docs half-amended when pair 4
  matches nothing, and the retry then re-derives anchors from text that already
  moved. 2026-12-07: an 11-edit amend script wrote 6,400 chars into the pre-plan,
  then died on an undefined list name and two zero-match anchors; the following
  calls spent themselves rediscovering anchors against the mutated file. Print
  the hit table (file, pair, count) as the receipt before writing.
- **A rejected push is the normal race.** Another agent also pushes to `main`.
  If `git push` is rejected non-fast-forward, run `git pull --rebase --autostash
  origin main` and push again; never force. Check the exit status and the
  rejection line - piping to `tail -1` can show only the hint and hide the
  failure.
- **Refresh the document's own stamp.** Line 2 carries `vN draft - last updated
  YYYY-MM-DD`; update the date whenever you edit the file. Bump `vN` only when
  the set version is bumped, and then stamp every document.
- **One package, one commit series.** When the owner names several linked
  changes in one message, land them as one coherent model, not as isolated
  patches that contradict each other at the seams.
- **A covert shortcut still pays the downstream gates.** When a new covert route
  reaches an outcome the overt route also reaches (a treaty, a client, a policy),
  make it pass the same downstream gates - ratification, verification, the
  pawn's fidelity/autonomy, exposure and attribution. If it bypasses them, the
  cheap route dominates and the expensive one becomes dead content. Design the
  shortcut as a different PATH, not a different RULESET.
- **Reuse the existing subsystem before inventing one.** A feature that needs a
  decision procedure - who ratifies, who believes, who is blamed, who is
  influenced - should extend the system that already owns it (the bounded
  ratification docket, the belief store, the attribution model, 5.13's
  fidelity/autonomy), not add a bespoke parallel. A second procedure is a second
  source of truth.
- **Declared aims are not imposed settlements.** A maximal aim (regime change,
  annexation) should be declarable at the start because declaration prices
  legitimacy, mobilisation and enemy resolve; gate its IMPOSITION on the
  decision point. A menu-only option cannot be signalled, and an ungated one is
  free.
