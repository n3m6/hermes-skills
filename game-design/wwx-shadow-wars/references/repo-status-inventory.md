# WWX repo status and gap inventories

Use for "what needs human testing", "what is not implemented", "what is next" or "what remains open" questions about `~/repos/wwx`.

## Answer shape

Split findings into three buckets; never conflate them:

1. **Not built / deferred milestones.**
2. **Deliberate placeholders and named-unavailable paths inside built systems.**
3. **Implemented, but owner acceptance, qualification or calibration still open.**

Lead with the biggest unbuilt item (the general AI, step 8b) before the long tail, and name the source doc per bucket.

## Where the answers live (read in this order)

- `docs/status.md` — Informative state: `## Current build`, `## What is deliberately a placeholder`, `## What is next`. Its bullets are single very long lines; skim with `search_files` and `read_file` only the short sections. Do not dump the whole file — it truncates and buries the signal.
- Milestone "owner human walk" / "human walk" sections:
  - `docs/milestone-ai-general.md` §5.2
  - `docs/milestone-diplomacy-1-blocs.md` §5.3 (short runs as `--state state:YUG`, `USA`, `SUN`)
  - `docs/milestone-8-conventional-war.md` §10.2
  - `docs/milestone-8-nuclear-spine.md` §10.2
- Human test runs: `docs/playtest-design-handoff-2026-12-13.md` §5 (six replayable runs), `docs/playtest-design-verification-2026-12-14.md` (unresolved-checks table), `docs/milestone-8-war-ui.md` (10-phase graphical acceptance plus the war/diplomacy overhaul baseline).
- Client workflows: `.agents/skills/wwx-first-slice-repl/SKILL.md` (Dark Room, MCP/agent, scripts, continuation); `.agents/skills/verify-wwx-ui/features/README.md` (feature groups and what each covers).
- Build order and remaining steps: `docs/design/16-production-scope-risks.md` §16.3 (8b, 9, 10), `docs/design-docs.md` (marks 07a/07b/07c deferred), and each milestone's `Explicitly deferred` / `Clean seams reserved for deferred milestones` sections.
- Open register: `python3 tools/evidence.py questions` returns JSON with `pending_count` and `pending` (iterate `.pending`, not `.questions`).

## Cross-check before asserting a gap

- `docs/status.md` is **Informative**, not authoritative, and its placeholder bullets can lag content/code. Check covert verbs in `content/verbs/verbs.json` (each verb's `mechanic`; missing/None means no mechanic), `crates/session/src/verb_roles.rs` and `content/programmes/programmes.json`. Status once said "fourteen unbuilt verbs" while content mapped mechanics for 19 of 21.
- For "does X exist", search the owning crate or content JSON with `search_files` and quote the file rather than status.
- Doc links can be dead: status/index point at `docs/milestone-8a-technology.md` and `docs/milestone-8a-technology-preplan.md`, which were absent from the checkout. Check `ls docs` or `git ls-files docs` before citing; report a missing doc separately from a missing feature.
- `What is next` in status can lag the build as easily as the placeholder list; verify dated claims.

## Last-audited shape (re-verify — the repo moves fast)

- **Not started:** Milestone 8b general AI (blocked on W-291/W-292; unscripted states only react); step 9 anchors/fallbacks/figure bank; step 10 briefing/2045 Reckoning/long-tail content.
- **Deferred:** 07a second strike, 07b latency & safeguards, 07c nuclear aftermath; Diplomacy II B5 weekly crisis bargaining and T4+ guarantees; §9 tail (T5/T6 rights, decolonisation, W-036 institutions, W-035 covert diplomatic covers, W-249 International leadership, W-250 client leverage); civil-war fronts/W-014; weekly clock shell; full world/belief snapshot codec; Tauri release packaging; free-form charter composer UI; map layering W-006 and the reserved binary geometry frame.
- **Placeholders:** only `arm-separatists` and `deniable-incidents` have no verb mechanic; programme `when` gates and `known_to_target: true` refused at load; sovereign-persona targeting W-275/G13 open; legal-referral/internal-discipline responses and 3 of 4 personal-material producers named unavailable; disruption `change-leadership`/`break-coalition` have no direct order; eight economic-health readings have no mechanic reader; held economy content (threshold escalation, tech export controls, market reserve release, infrastructure-purpose loans, resource-title pledges, client-driven capital flight, separate-seller initiation, resource-deposit titles).
- **Open acceptance (not missing code):** owner human walks (research, diplomacy, conventional war, nuclear); org/leadership P1–P13 review; accountability Cases experience; covert logistics/procurement five unresolved checks; public-sector/7c qualification including W-215 completed-month admission; politics D9; alignment; foreign population; propaganda long run; 700 s century check.
