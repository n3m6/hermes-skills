# Politics code map (design §5.9–5.13, milestone 7b)

Read this before answering any "how is politics implemented?", "what exists for
politics?" or "what is missing to build X in politics?" question. It is the
politics counterpart to `economy-code-map.md` and `population-code-map.md`.

**Status: 7b D1–D9 plus P0–P13 are implemented** (organisations, leaders, state
power, elections, repression, transfer, insurgency, deposition). **Updated
2026-12-02 at `7c705f6b`:** the six politics-model slices — clout, approval,
confidence, stances, statutes, movements, acceptance, franchise, agitators and
lobbies — are also implemented. The old "genuinely absent" table below is kept
as history and is superseded by the section that follows it. Much of the
*design* data model in §5.13 is still design-only — check the code, not the doc.

## Where it lives

| Concern | Path |
| --- | --- |
| Organisation types, state politics, elections records | `crates/core/src/truth/organization.rs` |
| Constituency / class kinds | `crates/core/src/truth/mod.rs` |
| Monthly drift of axis, legitimacy, support, cohesion | `crates/core/src/systems/regimes.rs` |
| Targets and formulas | `crates/core/src/politics/state.rs` |
| Organisation support/mobilisation reading | `crates/core/src/politics/support.rs`, `support/read.rs` |
| Elections, seats, government formation | `crates/core/src/politics/elections.rs` |
| Monthly organisation actions | `crates/core/src/politics/action.rs` |
| Covert/political contest, repression, deposition | `politics/{contest,repression,transfer,deposition,case}*` |
| Phase order | `content/balance/phases.json` |
| Balance keys | `crates/core/src/balance.rs` (`politics_*`) |
| Player surface | `crates/cli/src/play/screen/politics.rs`, projection view |

## What exists (verified in code)

### Population substrate
- Cells are ethnicity × religion × class. `ConstituencyKey` is interned under the
  **`group` namespace** — it is the 231 authored groups, not a new type.
  `ConstituencyKind` = Ethnicity | Religion | Class.
- `ClassKind` = Landlords | Middle | Peasants | Workers | Nomads, with an authored
  class→ideology lean table (`politics.class_lean_*`).

### Organisations (the political actors)
- `OrganizationKind` = Party | Union | ReligiousBody | Insurgent | TerrorNetwork |
  Media | Front | Institution | Criminal.
- `Organization` carries: stable string id, `kind`, `institution_subtype`,
  `criminal_kind`, `armed`, `ideology_tag`, `role` (Government | Opposition),
  `base: Vec<OrganizationBase>`, `catch_all`, `members`, `presence`, `international`,
  institution readings, `links` (patrons), `autonomy`, `funded`, `dormant_fidelity`,
  `defected`, `banned`, `origin`, `response_pressure`, `consolidation`, timers.
- `OrganizationBase { group: Id<ConstituencyKey>, weight_ppm }` — the membership base
  is **authored**, at most one category per kind, weights summing to 1e6. This is
  the biggest difference from Victoria 3: supporters do not move between
  organisations on their own.
- `InstitutionSubtype` = Legislature | Press | Judiciary | ElectoralBody |
  SecurityForce; institutions are organisations with influence / disposition /
  integrity / autonomy.
- Ideology is a single `IdeologyTag` (nine closed tags), not a per-policy stance
  vector.

### State politics (`StatePolitics`)
- `axis_ppm` (−1 authoritarian … +1 democratic), `legitimacy`, `support`,
  `cohesion`, `capacity {coercive, administrative, fiscal}`, `capacity_baseline`,
  `election_interval_months`, `house_size`, `caretaker`, `pending_choice`,
  `exclusion` (one authorised group per kind at most), `repression`.

### Formulas to read from the code, not guess
- `politics::state::legitimacy_target` = weighted **performance + procedure(axis) +
  inclusion (1 − excluded share)** plus a justification shift. It is **regime
  legitimacy**, not a coalition's command of the house.
- `politics::state::support_target` = performance + honeymoon + fair election +
  coalition compatibility.
- `politics::state::cohesion_target` = axis + inclusion + low repression + free
  election + uncontested-government terms; cohesion is a resistance multiplier only.
- `politics::support` derives organisation mobilisation from
  `Σ base weight × category condition`, rung from the worst category above a floor.
  `share_ppm` is the normaliser.

### Elections and government
- Interval, house size, turnout, votes = eligible support shares × turnout ×
  attributed manipulation; seats by largest remainders with stable-string ties;
  formation takes the largest party then compatible partners in a declared order;
  pending choice, caretaker and annulment paths exist. **No random draw** anywhere
  in the ballot.
- A lost ballot changes the coalition; annulment, coup, revolution and foreign
  installation move the regime and can end the campaign.

### Losing power
- Scrutiny → investigation → impeachment → deposition ladder; coup, revolution,
  colour revolution and pro-democracy outcomes fire in 7b; **civil war is re-deferred
  to step 8**; secession and collapse stay with W-014.

### Phase order (current)
`inputs → regimes → institutions → pops → economy → networks → attribution → lod →
 ai → output`

## What the six politics slices added (supersedes the old absent table)

| Thing | Evidence |
| --- | --- |
| **Clout** | `crates/core/src/politics/clout.rs` — `CloutReading`, `CloutBook`, `clout_readings`; zero-sum share with an organised pool |
| **Approval** | `Organization` approval field and bands; `politics/action.rs`, `support/read.rs` |
| **Confidence** | `StatePolitics` 0–100 coalition value, separate from regime legitimacy (`politics/state.rs`) |
| **Stances** | 5-point (`-2..+2`) matrix; `content/politics/politics.json` and the statute catalogue |
| **Statutes / law enactment** | `crates/core/src/politics/statutes.rs`; `Command::EnactStatute` / `RepealStatute` / `ReformElectoral` / `ReformSystem`; 11 domains, 37 statutes in `content/statutes/statutes.json` |
| **Movements** | `truth/movement.rs` (`Movement`, `MovementAgenda`, `MovementSet`) and `politics/movements.rs`; 5 authored kinds |
| **Agitators** | `politics/agitators.rs`; `Movement.agitator` |
| **Lobbies** | `truth/lobby.rs` and `politics/lobbies.rs`; 4 authored kinds |
| **Acceptance** | `politics/acceptance.rs`; graded per state × group, read by support and cleavages |
| **Franchise weighting** | `politics/franchise.rs`; four franchise levels in elections |

## What is still genuinely absent

| Thing | Evidence |
| --- | --- |
| **Civil war** | Re-deferred to step 8 (W-208); revolution/colour-revolution outcomes exist, but no separatist or civil-war war model |
| **Sovereign-persona assassination** | W-275/G13 remains OPEN by name |
| **International institutions** | No world assembly, security council or monetary body; design 9.7 is `[OPEN]` |
| **Per-pop interest-group allegiance** | Organisation bases are authored (`OrganizationBase`); clout is class/category weight × authored base, not individual pop choice. This is a deliberate structural difference from V3, not an unfinished slice |
| **Mass party membership/dues** | Parties are organisations with bases; no mass-membership model |

## Adoption note (the architectural fork)

Victoria 3's political subject is the interest group derived from pops. WWX's is the
authorised organisation with patrons and autonomy. **Do not add a second actor class.**
Add the **constituency** as the substrate: political strength per category, clout as
an organisation's share of it, approval as satisfaction of the base, and movements as
unclaimed constituencies with an agenda that an organisation can capture. That keeps
the pawn/patron model intact.

Also: WWX `legitimacy` is regime legitimacy. V3's is coalition legitimacy. Add a
separate `confidence` (or extend the terms explicitly) — never redefine `legitimacy`
silently.

## Verification commands

```bash
# What exists
grep -rn "pub struct StatePolitics" -A 40 crates/core/src/truth/organization.rs
grep -rn "fn legitimacy_target\|fn support_target\|fn cohesion_target" crates/core/src/politics/state.rs
cat content/balance/phases.json
# Politics-model slices (all built as of 2026-12-02)
ls crates/core/src/politics/{clout,statutes,movements,acceptance,franchise,lobbies,agitators}.rs
grep -rn "EnactStatute" crates/core/src/command.rs | head
python3 -c "import json;d=json.load(open('content/statutes/statutes.json'));print(len(d['domains']),len(d['statutes']))"
```

## Pitfalls

- **`support` is government support, not approval of an organisation by its base.**
  Treating it as approval double-counts the coalition term.
- **The §5.13 data model is not the schema.** It lists `Movement`, `Regime`,
  `Institution` and `NamedLeader` entities; only some exist in code. Grep the
  `truth` module before quoting an entity.
- **`ConstituencyKey` is the `group` namespace.** A new political identity type would
  need its own key; do not overload this one.
- **Compute politics from category aggregates (231), not cells (~160k).** A per-org
  scan over cells per month is the performance failure mode; `PoliticalRead` exists
  to memoise one immutable borrow.
- **New persisted fields bump `wwx-truth-vNN`** and move the stored campaign even at
  neutral values. Clout is derived; approval and activism have memory and must be
  hashed.
- **A new phase is a `phases.json` change with a contract.** Law effects that must
  reach pops the same month need the enactment phase before `pops`, not in `output`.
