# herdr (`hc`): drive a live coding-agent terminal

`~/.local/bin/herdr-core` is the binary; `~/.local/bin/hc` is the alias. If `hc` is not on PATH,
prepend `$HOME/.local/bin`.

## Command surface

| Purpose | Command |
| --- | --- |
| List terminals | `hc ls --all --table` (AGENT / WHERE / STATUS) |
| One terminal as JSON | `hc get <t>` — `status.app.state` (`working`/`idle`), `turn`, `cwd`, `title`, `foreground.argv`, `status_ms`, `labels.where` |
| Screen + history | `hc read <t>` (terminal render; do not parse) |
| Send a prompt | `hc send <t> "one line"` — paste then Enter; `--json`, `--if idle` |
| Wait for idle | `hc wait <t> --timeout 390 --json` — returns on idle, exit or timeout |
| Keys / stop | `hc keys <t> esc|enter|up|ctrl+c`, `hc interrupt <t>`, `hc kill <t>` |
| Send a file beside it | `hc put <t> <file>` |
| Attach (human only) | `hc attach <t>` — do not use from an agent loop |

Terminals are addressed as `t<N>` (see `hc ls`); they persist across calls, so reuse the name.

## Hand a long task over

1. Write the brief as markdown inside a git-ignored dir of the repo (e.g. `.wwx-cache/briefs/<task>.md`)
   so it is not committed but the agent can `cat` it. Check it is ignored: `git check-ignore -v <path>`.
2. Send ONE line pointing to it:

   ```bash
   hc send t3 "Read /abs/path/brief.md and implement it in full. Work autonomously; when done reply
   with the report requested in the brief."
   ```

3. Brief skeleton (fill every header; the agent cannot ask you questions):

   ```markdown
   # <Task> — implementation brief (owner instruction, <date>)
   ## The defect (measured)
   - <numbers, evidence paths, exact components>
   ## Owner ruling and scope / non-goals
   ## Required outcome (acceptance, measured)
   - <measurable target per item; what to do if a target is missed>
   ## Must not regress (hard invariants)
   - <prior invariant whose test must stay green, e.g. zero settlement-1 onsets>
   ## What to implement
   ### A. <measurement/reading>  ### B. <changes>  ### C. <separate housekeeping>
   ## Process and repo rules
   - AGENTS.md, house-rules, docs/W-item recording, tests, determinism
   ## Evidence
   - rerun commands, output dir, report.txt contents
   ## Git
   - logical commits, explicit `git add` paths only, `git fetch origin`, `git pull --rebase
     --autostash origin main`, `git push origin main` (no force), report SHAs + push result
   ```

   Add an explicit stop rule to the acceptance section: if a target is missed, report the
   measured cause and do not widen the scope. Workers otherwise keep redesigning around a
   missed number instead of surfacing it; a clear stop rule is what makes them hand back
   "settlement 1 clean, month 2 re-fires" with the numbers. Name hard invariants separately
   from the new target: when the two conflict a worker will trade the invariant for the new
   target unless told not to. The safe arrangement is usually to keep the old rule where it
   already works (e.g. month 1) and apply the new rule elsewhere, with both tests kept.
   - Before accepting the final commit, read `git diff -- <test files>` and the evidence
   report. A worker may replace an old invariant test with one that pins a regression; steer
   back before the commit lands (the arrangement to ask for: old invariant test stays, new
   residual pinned in a separate test).

## Monitor loop

- Wait in tool-sized slices; `hc wait <t> --timeout 390 --json` fits inside a 420 s tool timeout.
  A timeout is normal — check `hc get <t>` and the repo instead of re-waiting blindly.
- **A task expected to run past ~30 min: do not wake once per slice.** One 11 h opencode turn
  (2026-12-15) took **95 `hc wait` calls** — 95 model wakes for zero information. Instead run
  `scripts/hc_wait_idle.sh <t> <max_minutes>` as a **background** terminal call with
  `notify=true`: it loops `hc wait --timeout 390` internally and exits once the terminal stops
  working (status idle, or `ended:true` for a dead/non-agent terminal), printing
  `hc_wait_idle: terminal t3 -> status=idle reason=idle ended=false after Ns` plus the raw
  JSON. One wake-up, and the wait survives the 420 s tool cap. It exits 2 at the cap and
  loops (never falsely "idle") on unreadable output. While it runs, do the independent work
  that needs no waiting — read the diff so far, re-measure evidence — instead of polling.
- Progress signal = `turn` climbing, files modified (`git status --short`), commits appearing
  (`git log --oneline -N`), evidence dir filling. The screen's compaction summary can lag.
- Workers can spend a long time reading before the first edit. A queued `hc send` mid-run is delivered;
  use it to say "enough investigation — start editing now, keep it minimal", not to repeat the task.
- Slow-but-fine: strict pre-commit hooks (workspace clippy) and single-job CI builds can take
  tens of minutes; staged-but-uncommitted is normal. Only `hc get` idle + incremented turn means
  finished.
- When idle: read the last screen (`hc read <t>`), then verify independently:

  ```bash
  cd <repo> && git fetch origin -q && git rev-parse HEAD origin/main && git status --porcelain | wc -l
  ```

  `HEAD == origin/main` and a clean tree are the proof; a claimed push is not.
