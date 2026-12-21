# Building in a gated Rust workspace

Depth for the umbrella's Mode D: what a Rust workspace adds to the gated-repo discipline. Don't
read this to learn the cross-cutting rules — those are in SKILL.md; this is the build mechanics.

**The governing idea: a rule that matters gets a lint, a type, a test or a shell guard — never a
comment.** "We'll be careful" does not survive a year of agent-written code.

## Order of work

1. **Skeleton first, deepest crate first.** Workspace `Cargo.toml` with `[workspace.dependencies]`,
   `rust-toolchain.toml` pinning the channel, then the leaf crate (`core`), then the mid crates, then
   the edge crates (cli, server). Build after each crate lands, not at the end.
2. **Prove the registry is reachable before planning around crates.io:**
   `cargo new --lib /tmp/nettest && cargo add serde_json --manifest-path /tmp/nettest/Cargo.toml && cargo build --manifest-path /tmp/nettest/Cargo.toml`.
   A 403 on `crates.io` with a 200 on the index is normal; the fetch is what matters.
3. **Write the guards before the code they protect.** A guard added afterwards has already been
   violated somewhere unlooked-at.
4. **Run the real thing, then document it.** `cargo build`, `cargo test`,
   `cargo clippy --workspace --all-targets -- -D warnings`, `cargo fmt --all`, and the binary itself.
   Docs are written from that output — never from intent. **Read a full run's output end to end**, not
   just the green test summary: a screen dated from a lagging source, an ending printed before the
   screen it summarises, a menu offering choices the world refuses, and an advance overshooting the
   end are all invisible to assertions and obvious to a reader. Every number a doc or commit message
   quotes is copied from that output or read back out of the artifact file.
   - **Answer "what happens when…" from a captured run plus the code, never from the design docs.**
     Dump the run's records to a file (the CLI's `--ledger` style flag) and the terminal output to
     another, grep them for the exact detail strings the mechanic would write, and count. That is how
     a described path that never fires is found instead of describing intent as behaviour.
   - **After a rule change, grep every doc that quotes a measured number** — fingerprints, hashes,
     percentages, test counts, line counts. One artifact moves for the change you made and another
     moves for a reason you were not looking at, and both are now wrong in three files.
5. **Gate script, then a CI lane you have proven can run it.** No second list of steps — but a
   hosted job that times out, or never starts, is a badge, not a gate. Prove the lane before trusting
   it: `gh run view <id>` prints the job annotation and `gh run list` the duration. A run that dies
   in seconds never started (billing, permissions, a missing secret); a run parked at the platform
   timeout is a scope mismatch, not a failing test. Split the stages by the question each answers —
   guards on a push to main, affected tests on the land path, the full suite on a schedule against a
   named revision, long suites only on a release trigger — and keep one gate script as the only
   definition of passing. Do the arithmetic before promising per-commit verification:
   commits/day × minutes/check against the machine's check-slots/day decides whether it is possible
   at all, and when it is not, batch. Full playbook, including the platform budget that decides the
   cadence before any YAML does: `references/integration-at-agent-volume.md`.
6. **Commit with a structured message; stop there unless asked to push.** Read the task's own wording
   first: when it says to leave the change in the working tree for review, that is *stricter* than the
   default and means no commit either. When the task approves a numbered plan of stages, that approval
   covers every stage to the end — gate, commit, and the push when one is asked for; stopping between
   stages is friction the plan already answered. Before reporting, run `git status` and reconcile it
   against what you believe you did — an edit under a path the task protects (a design doc, a vendored
   file) is reverted (`git checkout -- <path>` after saving the diff to the scratch dir) and reported
   with its content, never left in place.
   - **Know where the artifact is actually run.** The owner works on his *own* machine and cannot see
     the lab host, so an unpushed fix is an undelivered fix. When he is blocked on a bug in what you
     just shipped, fix it, push it, and tell him to pull — that is the same request, not a new one.
     Never rewrite a commit that has already been pushed; a fix on top is a new commit.

## The guards

| Rule to protect | Guard |
| --- | --- |
| The core stays dependency-free | `tools/check-deps.sh` greps its manifest; CI fails on any dependency |
| No floats, no hash-ordered maps, no clock, no IO in the sim | `tools/check-determinism.sh` greps the crate's sources, plus `clippy::float_arithmetic` denied |
| Layer boundaries | A test that **parses every `Cargo.toml`** against an explicit allowed-dependency table and names the offending crate |
| An ordered phase table cannot be reordered carelessly | A runtime contract guard: a phase sees only the stores it declares, and a store an earlier phase **read without writing** cannot be mutated later in the tick |
| The whole thing still works | `tools/gate.sh` — format check, clippy at `-D warnings`, the guards, tests, validation, one full end-to-end run |

Copyable implementations, `gate.sh` and the workflow YAML: `references/guards.md`. Two properties
worth copying: the gate script is the *only* definition of "passing" (`.github/workflows/ci.yml`
runs `bash tools/gate.sh` and nothing else), and the allowed-dependency table lives in the test —
docs summarise it, never duplicate it.

Traps that cost a build round-trip (borrow checker, `-D warnings`, `cargo fmt` moving patch anchors,
the write-time lint lie): `references/tooling-traps.md`. Behaviour traps rather than build traps
(stock thresholds, guard width, tick/phase and store contracts, fixture arithmetic, CLI buffering,
seed searching): `references/simulation-traps.md`. Stored golden fixtures and the gate step that
replays them: `references/stored-fixtures.md`. When a mechanic carries a recurring bill, the failure
path and the order the money is spent in: `references/paid-commitments.md`.

These hold everywhere:

- **Do not add a second validator, a second gate, or a second architecture check.** One implementation,
  run by CI, by a human and by an agent, or the definitions of "valid" and "passing" start to differ.
- **The allowed-dependency table is a budget, not an obstacle.** Adding a dependency to a crate the
  table does not list fails a test that names the crate and the dependency. Check the table before
  adding one; the intended fix is usually to build on what the crate may already name. Widening the
  table to fit code you just wrote is the wrong direction.
- **Label a screen from the authoritative clock, not from a derived projection.** A view that carries
  "values as of the last tick" lags the sim, so reading a date off it prints the wrong period.
- **A finished background run reports the tree as it was when it started.** A build/test notification
  can arrive after the error it names was already fixed; confirm against the current tree, or re-run,
  before telling the user something failed.
- **Read a CI run before diagnosing a CI failure.** The annotation answers the question the duration
  raises: seconds means the job never started (billing, a plan limit, a missing secret), the platform
  timeout means the lane's scope does not fit the runner. Check what the host can actually enforce —
  an API 403 on `branches/<b>/protection` for a private repo means the plan has no required checks, so
  put the refusal in the shared `.git/hooks/pre-push` (the common git dir's hooks apply to every linked
  worktree) instead of designing a policy the host will not honour.
- **A CI workflow is usually pinned by a gate test.** Grep the test tree for the file path before
  deleting or repointing it — a test may assert its exact command and timeout. Keep the file and
  change only its trigger when that preserves the pin.

## Scaffolding, mechanics and interface — depth files

- **Scaffolding a workspace:** generate files in batches from a Python script, then patch what it
  generated; every replacement verifies its match count and prints a failure rather than silently
  doing nothing. The script template, the match-count discipline and the nested-JSON anchoring trap:
  `references/scaffolding-workflow.md`.
- **Adding a mechanic through every layer:** a workspace of this shape is one straight line — content
  → session → core ← projection ← protocol → cli — and a mechanic travels it in one direction; work
  from the inside out and the tree compiles at every step. Types first, then the boundary (DTO and
  every version bump), then a negative-control test. Full sweep (the four-places problem for an
  authored value, the store checklist, the version-bump list): `references/adding-a-mechanic.md`.
- **Interface legibility is often the actual deliverable:** a renderer with a cap silently drops the
  rest; the interface must be able to answer "why"; it may read only what the observer is entitled to
  know. Cases, worked numbers and the catalogue/fog detail: `references/interface-legibility.md`.

## Documents the repo owes itself

- `AGENTS.md` at the root as a **router** (what to read for which task), plus one short `AGENTS.md`
  per crate: what it is, its rules, its commands, what is stubbed.
- `docs/status.md` carries the **measured** state (test count, hashes, gate output) and an explicit
  "what is a deliberate placeholder" list. Keep the counts there and nowhere else: duplicated numbers
  in an always-loaded skill go stale and then contradict the code.
- **The definition-of-done test file is also the build's remaining-work list.** Where the suite pins an
  absence, those tests name exactly what is left to build; grep for the `count == 0` assertions —
  they are a to-do list the project maintains for you. To locate where a sliced build stands, read
  four things before planning anything: `docs/status.md`, the build brief, the acceptance test file,
  and the design's deliverable-order section.
- A section for invented mechanisms: where the code needed a rule nobody decided, the doc names it as
  invented and asks for sign-off. **Never present an invented mechanism as designed.**
- The framing that makes the docs useful: the repo can be wrong about its domain and still be correct
  about itself.

## Acceptance you cannot meet yet

A definition of done written before the code exists will contain items the current build cannot
reach. Do not quietly narrow them, and do not skip them:

- **Assert the absence, and make the absence fail loudly.** Write the test so it asserts what *is*
  true plus the count that must be zero, with a comment naming what would have to exist for the real
  item to hold and saying the test must be replaced the day it lands. A `count == 0` assertion is a
  live tripwire; a skipped test is a hole that reads as coverage.
- **Assert the reachable half with a difference, not a shrug.** Where a criterion has a strict form and
  a weak form, assert the weak one *and* the distinguishing fact (losses of your own > 0, losses by an
  opponent == 0), so the gap between them is stated in the test.
- **Report the shortfall inside the deliverable's own numbering.** Say which numbered items hold and
  which do not — in the test, in `docs/status.md`, and in the final message. "All tests pass" while a
  numbered item is unreachable is the failure mode this rule prevents.
- **When the design pairs a machine half with a human half** (questions only the owner can answer, a
  verdict only a person can give), print them at the end of the run and hand the owner the exact
  command that plays it. The decisions *you* need while building go to him the same way — numbered,
  options lettered, recommended-first — so a terse reply (`1a 2b`, `ok`) works.
