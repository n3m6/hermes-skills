# Integration when agents outrun the gate

For a gated workspace where more changes arrive per day than the machine can
verify. The symptom presented as "CI is bad" is usually one of three things:
the hosted lane cannot run the suite, per-commit verification is
arithmetically impossible, or the suite has grown past the contracts it
protects. Each has a different fix; measure before choosing one.

## 1. Measure before designing

Three numbers, all re-derivable, none from memory:

- **Demand** — `git log --since='7 days ago' --format='%ad' --date=short | sort | uniq -c`.
  Peak day matters more than the mean, because bursts are what wreck a queue.
- **Cost per check** — the job recorder (`.wwx-cache/timings/*/job.json` in the
  wwx shape) carries `kind`, `tier`, `exit`, `seconds`, `command`. Take the
  median of successful `lint` / `test` / `build` rows, and count `exit 124`
  (tier timeout) and `143` (killed) separately from `1` (check failed). Those
  are three different problems.
- **Frequency, not commits.** Multiply a per-job cost by the recorded number of
  jobs, never by the commit count: a hook fires only on the commits that touch
  its inputs, so `commits/day × hook duration` can overstate the real load by an
  order of magnitude. Count the rows.
- **Gate pass rate** — filter `kind == "gate"` and count by exit. Zero `exit 0`
  across the whole record is a finding worth leading with: the merge path has
  never been green, so "CI is flaky" is not the diagnosis.

Capacity = machine check-slots per day. If `commits/day × minutes per check`
exceeds the hours available, per-commit verification is impossible and no tool
change fixes it. Say that in the first paragraph rather than proposing a faster
runner.

Also confirm CI is running at all: `gh run list -L 20` for durations and
`gh run view <id>` for the annotation. A page of sub-ten-second failures is an
infrastructure fact, not a test fact.

## 2. Ask one question per stage

| Stage | Question it answers | What belongs there |
| --- | --- | --- |
| push to main | did this break the trunk immediately? | cheap guards: format, dependency budget, determinism, boundaries, content validation |
| land / PR | is this change safe to merge? | affected tests for changed packages, clippy on those packages, the changed-line checks |
| scheduled worker | is the whole thing still true at revision X? | full workspace tests, law/matrix suites, formal checks |
| release / owner grant | is this shippable? | long campaigns, replay, scale measurements, full-world |

Rules that keep the split honest:

- Moving a check to a later stage changes **when** its answer is needed; it must
  not make a required answer optional. Release gates stay attached to the
  revision being released.
- Every scheduled result is bound to a commit. An old green is not proof for a
  newer tree, and a summary line that does not name the revision is not a
  receipt.
- "Quick" is defined by what it excludes. Quote the exclusion, not the adjective.

### Platform budget

Read the account's plan and the runner's spec before writing triggers; both change
the design more than the YAML does.

- A private repo on a free organization has **no branch protection, no required
  checks and no rulesets**; merge queues on private repos are Enterprise Cloud
  only. An API 403 on `branches/<b>/protection` is the proof. Without a paid plan
  a red check is advisory, and the only zero-cost enforcement is the shared
  `pre-push` hook.
- The standard hosted runner for a private repo is **2 vCPU / 8 GB / 14 GB SSD**
  (public repos get 4/16). Size the lane against that, not against the dev box.
- Billing is **per job, rounded up to the whole minute**, and a cancelled job
  still bills what it used. A 30-second guard lane costs one minute per run.
  Compute the monthly minutes before choosing triggers: at ~100 pushes a day even
  a one-minute job is ~3,000 minutes a month, which exceeds a free tier on its own.
  `synchronize` versus `opened`/`ready_for_review` is the budget lever.
- The cache cap (10 GB on common plans) is smaller than a Rust `target/` (16 GB
  in the wwx shape). Cache the registry and toolchain, not the build: a cache
  that evicts itself leaves less disk than it took.
- A self-hosted runner consumes no hosted minutes and keeps a warm target, but it
  shares the dev machine's cores and its job lock. Both are "GitHub Actions";
  only `runs-on:` differs.

### A cron tick is the debounce

A push-triggered build cannot be batched with `cancel-in-progress`: when merges
arrive faster than the build takes, each run supersedes the last and none
finishes. Schedule the build lane (`schedule: */N * * * *`) so exactly one run per
window completes, and keep the push trigger for the cargo-free lane only.

## 3. Batch the land; do not verify the commit

- One worktree and one branch per agent. `main` is fast-forward-only and written
  by a single integrator, never by the agents themselves.
- The land path: rebase the queued branch onto `main`, run the affected lane plus
  lint on the changed packages, fast-forward, push once. On red, drop branches
  from the batch to find the culprit — do not re-run the whole batch to
  rediscover which one it was.
- Debounce. A burst of pushes should not start a run each; a short admission
  delay lets a superseding push cancel before a runner is allocated.
- Attestation beats assertion. A job recorder keyed by tree hash turns "I ran
  the gate" into an artifact the integrator can check against the tree it is
  about to land. Consume receipts, not promises.
- Put the compile witness at the land boundary, not on every push. With a warm
  target, `cargo check -p <changed> --all-targets` measured a median of ~8 s
  across a few hundred recorded runs. `-p` checks the named crate and its
  dependencies, **not its dependents**, so a leaf-crate change needs `--workspace`.
  One workspace check per land batch is affordable; one per push is not.

## 4. Worktrees buy isolation, not throughput

- A separate worktree isolates the working tree, index and branch. It does not
  add cores. If the job runner holds a machine-wide lock, N agents queue rather
  than run in parallel — plan the day around that, and do not promise an agent
  it will not wait.
- `target/` is per worktree and large (tens of GB). Budget disk or share a cache
  deliberately; accidental sharing under concurrency produces confusing
  wrong-artifact failures.
- Hooks live in the common git dir, so one `pre-push` refusal covers every
  linked worktree. `core.hooksPath` can still be set per worktree, so verify it
  is configured before claiming enforcement exists.

## 5. Cut the cost before adding capacity

- Workspace-wide clippy on every edit is usually the largest avoidable line.
  Route the edit path to changed packages; keep the workspace pass in the merge
  lane. Measure the delta from the recorder, not from intuition.
- Test code commonly becomes the majority of a codebase under agent pressure.
  Before tuning the factory, ask whether the suite is larger than the set of
  contracts it protects. Deleting or ratcheting tests is an owner ruling, never
  a cleanup commit — house rules on weakening checks apply.
- Cost and cycle time are different axes. A smaller runner can be cheaper and
  slower; an optimization that lowers spend while raising the wait is a
  trade-off to state, not a win to claim.

## 6. Reporting rules

- A quick lane is not a receipt, and a scheduled pass is not a merge approval.
- Do not compare two windows with different commit volume and attribute the
  delta to one change. Name the confound in the same sentence as the number.
- Report how much of the suite actually ran. "Green" without a scope is the
  claim this whole document exists to prevent.

## 7. The workflow files themselves

- **A CI workflow is usually pinned by a gate test.** Grep the test tree for the
  file path before deleting or repointing it; a test may assert its exact command
  and timeout. Keeping the file and changing only its trigger is the smaller
  change.
- Validate the YAML with a parser before pushing. PyYAML reads the top-level
  `on:` key as boolean `True` (YAML 1.1); that is expected, not a syntax error.
- Workflow files have their own push permission: an OAuth-app token needs the
  `workflow` scope, while a write-enabled SSH deploy key does not. See the
  `github-auth` skill when a push is refused only for `.github/workflows/`.
- On the first heavy run, print `df -h` and `du -sh target` before and after.
  That is what tells you whether the runner's scratch disk, not the timeout, is
  the binding constraint.
