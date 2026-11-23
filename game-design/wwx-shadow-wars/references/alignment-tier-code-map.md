# Alignment and tier code map (design §9, 7b/7c)

Read this before answering any "how does a state join a bloc / move a tier / become a
client?" question, or before proposing a non-coup alignment path. It is the counterpart to
`economy-code-map.md` and `population-code-map.md`; re-deriving it costs a dozen greps and
invites designing a verb that duplicates an existing path.

**Status: the ladder exists but is almost empty.** Tier is a real field (0–6), and a coup is
the only live upward write. Tiers 2–6 grant no right and unlock no capability. A funded party
can win an election and install a government without creating a client. State this plainly
before proposing alternatives.

**RULED 2026-11-20 — Option B, and the plan is designed, not built.** The owner chose the
`patron`/`senior` split, election access-then-pact (E2), tiers 1–3, and a consent-based
tier-3 concession distinct from W-128 extraction. The phased build plan is
`docs/alignment-ladder-build-plan-2026-11-20.md`; read it before proposing a variant. The
code still has no `senior` field, so the map below describes today's build and the plan
describes the target; do not describe the target as built.

## Where it lives

| Concern | Path |
| --- | --- |
| `Tier` (0–6, `at_least`, `is_subservient`, `level`, `name`) | `crates/core/src/truth/mod.rs:279` |
| `StateCore.tier` / `StateCore.patron` / `Relationship` | `crates/core/src/truth/mod.rs:432`, `:501` |
| Coup writes tier + patron | `crates/core/src/pawns/coup.rs:718` |
| Defection/loss clears both | `crates/core/src/pawns/month.rs:932`, `:985`, `:1517`; `systems/pops.rs:1536` |
| Hegemony sphere / coverage / depth | `crates/core/src/systems/output.rs:63` |
| `is_client_of` | `crates/core/src/truth/mod.rs:1809` |
| Client press (compliance, demands) | `crates/core/src/politics/client.rs` |
| Election → government installation | `crates/core/src/politics/elections.rs:122` |
| Dependence (trade + debt + hold) | `crates/core/src/systems/economy/abroad.rs:555` |
| Loan pledges / collateral | `crates/core/src/finance/mod.rs:378` (`PledgeKind`) |
| Aid commands | `crates/core/src/command.rs:660` (`GiveAid`), `:673` (`GiveFoodAid`) |
| `Alignment` (scenario role, not ideology) | `crates/core/src/truth/mod.rs:228` |
| Player-facing tier line / map | `crates/cli/src/play/screen/boards.rs`, `crates/projection/src/map.rs:774` |

## Shape

- `Tier(u8)` is the design's seven-rung ladder: 0 independent … 6 puppet. `FRIENDSHIP = 1`
is the only rung the game ever reaches: `is_subservient()` is true for it (the predicate is
`tier >= 1`), the hegemony index counts it, and `is_client_of` requires it. No live path sets
tiers 2–6.
- `Tier::PUPPET` exists but is **never read**. `level()` is used only for the index's depth
term. No code grants a right at tier 2–5; no code makes a tier cost the junior anything.
- `StateCore.patron` currently means two things at once: **the power that installed this
government** and **the power whose sphere the state is in**. The hegemony sphere is
`patron == actor && tier.is_subservient()` (`systems/output.rs:63`). Extraction, aid
eligibility, sanctions exemptions and covert legitimacy all read the same field.
- A won coup sets `tier = tier.at_least(FRIENDSHIP)` and `patron = actor` (`pawns/coup.rs:718`).
It never lowers, so a second coup by another state replaces the patron rather than raising the
number.
- `Relationship { alignment, dependence, resentment }` is the client's loyalty. `alignment`
falls below `relationship.defection_threshold_ppm` to defect; `dependence` is the patron's
real lever; `resentment` is the accumulated cost. A fresh client opens at alignment 1,
dependence 0, resentment 0.
- `dependence` is live and reads three terms (`abroad.rs:555`): trade share with the patron ×
`dependence_trade_weight_ppm`, the patron-bank share of the host's loan book against 12×GDP ×
`dependence_debt_weight_ppm`, and the patron's governing-support `hold` ×
`dependence_hold_weight_ppm`. The debt and trade substrate exists; do not describe dependence
as "hold only".
- `press_client` is a **client-only** demand (`is_client` = `is_client_of` OR the ruling
organisation carries the patron's link). It charges political capital, then computes
`dependence·w_d + alignment·w_a − resentment·w_r` against
`politics_press_client_threshold_ppm`. Its demand vocabulary is closed:
`SetRepression`, `HoldElection`, `BanOrganization`. **There is no tier demand.**
- `install_government` (`elections.rs:122`) sets the new government's `patron` from the ruling
organisation's external link and re-derives alignment from `compat(...)`, with an
externally-installed government opening at alignment 1. It **does not write `core.tier` or
`core.patron`**. A funded party can win, govern, and leave the state at tier 0: no coverage,
no extraction, no climb. The press reader can still reach it through the ruling organisation's
patron, but the press cannot move a tier either.
- The `Alignment` enum (`Player`/`Rival`/`Neutral`/`Minor`) is a scenario role, not an
ideological bloc. §9.5's affinity/disposition model is **unbuilt**; the usable substitutes are
the ruling coalition's `ideology_tag`, its `International`, 7b's `compat()` reader, and the
historical `Alignment` role.

## Substrate that already exists for non-coup paths

- **Treaties/consent:** nothing built. No pact record, no offer command, no acceptance model.
- **Election:** full ballot/installation path, party funding (`verb:fund-opposition-party`),
and `verb:election-interference` exist. The tier link is the missing line.
- **Debt:** sovereign loans, `PledgeKind::{ResourceTitle, RevenueShare}` collateral, debt
service, default, and dependence all exist. The missing piece is the *ask* (a demand that
trades relief for alignment).
- **Coercion:** sanctions (partial/comprehensive), freezes, seizures, currency attacks and
their grievance channel exist. No alignment demand.
- **Elite capture:** figures, role seats, offices (`seat:office:<state>:<office>`), careers,
succession, private material and figure-targeted programmes exist (7b.1 P5/P11). A
figure-cultivation path and a disposition→tier link do not.
- **Separatists:** `verb:arm-separatists` exists in content with `mechanic: null`; 5.6 has
secession outcomes; 9.9 designs decolonisation. No mechanic.
- **Institutional capture:** media ownership and election interference exist as modifiers,
not as a tier path. Keep them as price/affinity modifiers rather than a seventh door.
- **Opening clients:** the scenario's four authored clients (Mongolia, Poland, Bulgaria,
Romania) carry `patron` and `tier` in `content/scenario/scenario.json`; a new `senior` field
can be derived from them at load, so the split has a clean opening state and the index must
not move.

## What a fix must decide (RULED 2026-11-20 — do not re-litigate)

1. **`patron` vs `senior`: SPLIT.** `patron` stays the installer (W-128 extraction, aid
eligibility, covert legitimacy). `senior` is the aligned power (coverage, press, defection).
A treaty sets `senior` and `tier`, never `patron`.
2. **One bloc or overlapping pacts: ONE senior per state.** A `Pact` record (Option C) is
only worth its refactor if overlapping pacts become a goal.
3. **What each rung gives: T1 presence reading + trade preference; T2 basing (confidence,
lower exposure, staging); T3 negotiated concession + GDP share.** Each has a reader; a rung
with no reader is cut.
4. **The extraction gate: a tier-3 concession is consent-based and separate from W-128.**
W-128 extraction stays installation-only; the concession has its own record, bound and
ledger fact.
5. **The acceptance formula: one consent reading over affinity, dependence, offer,
sovereignty and resentment.** A refusal names the binding term; the paths differ in which
input they move, not in the arithmetic.

## Planned shape (A0–B2; designed, not built)

The chosen fix is Option B, recorded in `docs/alignment-ladder-build-plan-2026-11-20.md`:
- `StateCore.senior: Option<Id<StateKey>>` — the aligned power; `patron` stays the installer.
- `StateCore.pact: Option<PactTerms>` — `{ concession, since, last_paid, share_ppm }`.
- `Concession::{TradePreference, Basing, ResourceShare}`; `OfferPact`, `RevokePact`,
  `ClientDemand::AcceptTier`.
- One consent formula: affinity + dependence + offer − sovereignty − resentment; a refusal
  names the binding term; zero-first (`uncalibrated`) until a matched control activates it.
- T1 presence reading (`Provenance::Reported`, written in `attribution`) + trade preference;
  T2 basing; T3 negotiated concession.
- Version shape: truth v138, save 88, law `pact/N`; view/map/protocol move when the projection
  changes, not when the phase starts.

Until A1 lands, grep `core.tier =` and `core.patron =` before assuming the split; the plan's
§1 invariants are the contract, not the current code.

## Pitfalls

- **Do not assume an election moves the tier.** It installs a government; the tier and
`core.patron` are still coup-only. Grep `core.tier =` and `core.patron =` before claiming a
path scores.
- **Do not treat `Tier::PUPPET` or `level() > 1` as a built right.** The only live reads are
`is_subservient()`, `is_client_of()` and the index's depth term.
- **Do not propose a treaty that sets `patron` without checking extraction.** `patron` is
read by extraction, aid eligibility, sanctions exemptions and covert legitimacy; a consent
pact is not an installation.
- **Do not design tiers 2–6 as score-only.** If a rung grants nothing, players stop at tier 1
and the ladder is a binary with decoration.
- **Do not confuse `Relationship.alignment` (the client's loyalty) with the `Alignment` enum
(the scenario's Player/Rival/Neutral/Minor role).** They share a name and nothing else.
- **The plan is ahead of the code.** Until A1 lands, `senior`/`pact` do not exist; the plan's
§1 invariants are the contract, not the current state.
- **A treaty must never write `patron`.** `patron` is the installer and unlocks W-128
extraction; a treaty sets `senior` and `tier`. A test must assert `patron` is untouched.
