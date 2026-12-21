# Reading the WWX simulation code

Use when the question is how a mechanic actually works, or before changing behaviour.
`docs/design/` states intent; `crates/core/src/` and `content/` state what the world does.
Report both, and name any divergence plainly instead of smoothing it.

## Start here: the domain code maps

**Read the matching code map before grepping the repo.** Each is a verified path
table plus a what-exists / what-is-missing list, and re-deriving one costs ~100
tool calls: the 2026-12-19 politics read spent 136 calls (80 terminal, 31 read_file,
23 execute_code) re-tracing ground `politics-code-map.md` already covered.

- Politics: `references/politics-code-map.md` — dated 2026-12-02; the repo has moved
  hundreds of commits since, so re-verify any path or status you cite and re-date it.
- Economy: `references/economy-code-map.md`
- Population: `references/population-code-map.md`
- Alignment tiers: `references/alignment-tier-code-map.md`

The SKILL.md body is ~99 k chars and **its result is over the ~100 k inline read cap**:
`skill_view` returns only a ~1.5 k preview and a spillover file path. Both sessions
that loaded it on 12-15 and 12-19 read neither the spillover nor a reference. Work
from this reference and the code maps, not from the body.

## Order of work

1. Read the owning design section first, including its dated amendment blocks (they supersede earlier paragraphs). Politics is `docs/design/05-population-instability-regime.md` (5.9 regime, 5.10 institutions, 5.11 resource, 5.12 losing power, 5.13 autonomy + 7b).
2. Find the owner module under `crates/core/src/` and the phase that calls it. `systems/regimes.rs` is the monthly politics phase: organisation month, demand/publication/commitment/disruption/cultivation/succession, pawns, propaganda, preferences, elections, movements, lobbies, acceptance, then state drift. `systems/institutions.rs` owns capacity, political capital, scrutiny, investigation, deposition, and unrest routed into stability.
3. Read the truth record before the mutators: `truth/organization.rs` (`StatePolitics`, `Government`, `Organization`), `truth/figures.rs` (`RoleSeat`, `OfficeKind`, `RoleOwner`), `truth/mod.rs` (`State::stability`).
4. Pull live constants from `content/balance/balance.json` -> `values`, dotted keys (`politics.turnout_base_ppm`). `crates/session/src/balance.rs` maps those over the Rust `Balance::default()`; the two often differ (Rust defaults are frequently zero-first calibration placeholders). Never quote a Rust default as the live number.
5. Per-state authored data: `content/politics/politics.json` `states[]` (holder, transfer, justification, political_system, electoral_order, franchise, first_election_month, election_interval_months, house_size); `content/states/states.json` (`stability_ppm`); `content/figures/figures.json` (`figures`, `role_seats`, `office_seats`, `generation`).
6. Search the crates tree for the balance key name (e.g. `politics_legitimacy_drift_ppm`) with `search_files` to find every reader instead of guessing module names.

## Seams that repeatedly surprise

- **The ballot gate is `StatePolitics.form.transfer == PowerTransfer::Election`** plus `!abolished`, not the political system and not the de jure electoral order. A state can carry `electoral:restricted-council` or a `presidential-republic` system and still never hold a ballot because its transfer is appointment, heredity or revolutionary. Check transfer first.
- **Franchise is a stored field** (`StatePolitics.franchise`), seeded from the authored `franchise` or derived from holder/transfer; a statutory electoral-order change re-derives it. The de jure order alone does not decide who votes.
- **A government is an organisation plus coalition, not a person**: `Government { ruling_org, coalition, installed_at, installed_by, patron }`. The HeadOfGovernment state office is a separate `RoleSeat` with `RoleOwner::StateOffice`; it survives elections, coups and installations and is filled only by generation after a vacancy (vacancy and per-state cooldowns in `content/figures/figures.json` `generation`). Say this when explaining who "leads" a country.
- **`state.stability()` is not part of `StatePolitics`.** It is a separate 0-1 scalar on the State record, opened from `stability_ppm` or 0.5, drained by crises, unrest, failed coups and uprisings, and recovering +5000 ppm/month only below a 300_000 ppm ceiling with no active crisis and unrest <= 30_000 ppm. It does not feed legitimacy, support or cohesion. Its readers are coup and election-interference contest resistance (`legacy_resistance`) and the coercive-capacity target. Legitimacy lives on `StatePolitics` and drives turnout, the incumbent vote shift, a contest resistance term, the procedure term, political-capital income and the regime-outcome gates.
- **Organisation-leader succession** (`politics/succession.rs`) is generic to any organisation Leader seat: deputy continuity (deputy served the minimum months) -> institutional procedure (succession-procedure development and depth thresholds) -> one-month contest with nominations and backing -> conserved split when no viable successor exists and cohesion is below threshold. State offices never open succession.
- **Non-election states have no heir/appointer mechanic.** Their ruling organisation changes only through rung-5 outcomes (`politics/transfer.rs`: military coup, revolution, colour revolution, pro-democracy concession), foreign coup or proxy installation, or impeachment where the form allows it. The one-party `confidence < 20` palace deposition in `systems/institutions.rs` resets an NPC's confidence and logs an outcome without installing a successor; check that function before describing it as a removal.
- **Ballot mechanics:** contenders are legal unbanned Party organisations with positive support. Support shares come from the per-cell preference book (`politics/preference.rs`) times a mobilisation bonus, with the organisation-influence reader in `politics/support.rs` as fallback. Seats are Hamilton largest remainder over `house_size`; `form_government` takes the largest party then compatible partners (compatibility threshold) in seat order; no majority yields `Hung` and a caretaker. Turnout multiplies every contender equally, so it cancels in the seat allocation and is recorded-only. A changed result becomes a pending choice (accept, annul, or expiry-accept).

## Pitfalls

- Do not answer a code-behaviour question from the design doc alone; the doc's amendments can lag the implementation or disagree with it.
- Design docs carry dated amendment blocks; read the whole section and cite the latest governing amendment, not the top `[PROPOSED]` block.
- `read_file` prefixes line numbers (`N|`); never copy that prefix into patches or documents.
