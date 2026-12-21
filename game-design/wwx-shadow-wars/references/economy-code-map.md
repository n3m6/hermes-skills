# Economy circuit: where the code is and how a month flows

Read this before answering "how is trade / money / FX implemented?" — it saves
the full re-derivation. **It is a map, not a measurement.** Names and files are
stable; coefficients move often. Read every number from
`content/balance/balance.json` (keys are listed below) and every schema id from
the code. When behaviour and this file disagree, the code wins.

## Where things live

- `crates/core/src/systems/economy.rs` — the month owner: `month()` /
  `month_observed()`. Expires `supply_cuts`, `currency_attacks`,
  `devaluation_until`, `default_until`, runs `abroad::lose_clients`, then
  `trade::routes` → `monthly::clear` → `crisis::advance`.
- `systems/economy/trade.rs` — the world goods snapshot (`GoodsRow`), opening
  `TradeLink` derivation, per-month `routes()`, `bloc()`, `embargoed()`,
  dependence helpers (`patron_share`, `largest_import_partner`,
  `essential_dependence`).
- `systems/economy/monthly.rs` — the big monthly owner: budgets, households,
  producer import cohort, taxes, `completed_trade` writing `Economy.imports /
  exports / trade_balance / import_tax / export_tax`.
- `systems/economy/circuit.rs` (~10k lines) — the prepared domestic monetary
  circuit and the sole `economy::month` cutover; the price law is here.
- `systems/economy/circuit/foreign.rs` — matched trade and foreign claims:
  `Link`, `route_weights`, `competitive`, `home_first_shares`, deliveries,
  ownership, `Rent`, `Loan`, `Transfer`, `FoodAid`.
- `systems/economy/circuit/external.rs` — stage 7 external settlement:
  facility service, pool payouts, redemption, recycling, write-off, M̄ trend.
- `systems/economy/circuit/fiscal.rs | investment.rs | payment.rs | planner.rs |
  assessment.rs` — the other stages.
- `crates/core/src/finance/funding.rs` — `Funding` cohorts (the cross-border
  funding order). `finance/external.rs` — F, pool, facility, `reserve_months`.
  `finance/mod.rs` — `FinanceBook`, postings, instruments.
- `crates/core/src/economy_balance.rs` — `EconomyBalance`, every `economy.*`
  key as a typed field with its `Default`.
- `content/balance/balance.json` — authored values; `crates/content/src/balance.rs`
  — the key enum with domain per key; `crates/session/src/balance.rs` — the
  content→core mapping.
- `crates/projection/src/view/dto.rs` — economy and external view blocks.
- `crates/econ-harness/` — scenarios, sweeps, invariants, traces, monetary
  explorer; the place to measure a balance claim.

Long-form design records: `docs/international-money-proposal.md`,
`docs/monetary-circuit-build-brief.md`, `docs/economy-evidence.md`,
`docs/economy-circulation-*`. Design law: `docs/design/06-economy-soft-power.md`
§6.2–§6.4 and `docs/design/00-open-questions.md` W-155…W-179.

## Trade (imports/exports) — built

- **One aggregate clearing price per state**, `truth.domestic.price(state)`; not
  per good and not per pair. It moves by `demand_price·excess +
  cost_price·growth`, clamped to ±`price_step` per month and bounded by the
  authored floor/ceiling (`circuit.rs`, the block computing `unit_cost` →
  `next = c.price * (1 + change)`). No relative prices between goods exist.
- **Links** (`trade.rs::initialise`): pairwise state links kept if the opening
  weight clears `trade_link_floor_ppm`. Weight = `trade_adjacency_weight_ppm`
  (if bordering) + `trade_sea_weight_ppm` (shared sea zone) +
  `trade_bloc_weight_ppm` (same patron, or same alignment when Player/Rival)
  + `trade_complement_weight_ppm · complementarity`, all minus
  `(tariff_a + tariff_b) · tariff_link_penalty_ppm`. Complementarity =
  `opposed()`, an integer cosine of each state's supply−demand vector.
- **Routing**: home-first (`home_first_shares`); the foreign shortfall is shared
  by `weight × seller's exportable surplus`; then `foreign::competitive`
  multiplies each foreign weight by
  `clamp(1 + competitiveness_gain·(P̄ − P̂_j)/P̄, min, max)`, where P̂_j is the
  **seller's own price index**. The docstring says "landed price" — the code
  does not add tariff or transport. Do not repeat the docstring.
- **Invoice**: `units × seller's domestic price`. Import levy =
  `buyer's tariff lever · import_tariff_max_ppm`, paid to the buyer's own
  treasury. Export levy = `seller's tariff lever · export_tariff_max_ppm`, taken
  from the selling sector's receipt. `trade_cost_ppm` destroys a share of the
  shipped units; the invoice still pays the supplier in full.
- **Tariffs do not reallocate trade.** The import rate is per buyer and equal
  across that buyer's routes, and neither levy enters a route weight. A tariff
  changes affordable volume and revenue, never which seller is chosen. Only
  `devaluation_export_bonus_ppm` shifts selection.
- **Funding order** (`finance/funding.rs::cohort_with_draws`, and `keep()` which
  unwinds in the same order): F (the payer bank's external reserves, pro rata
  within its cohort) → bilateral line (capacity = last month's export receipts
  to that partner, `set_line_limit`) → pool facility draw (borrower headroom ∧
  pool cash, shared across the cohort by remaining shortfall) → **refusal**: the
  order is cut, the buyer keeps its cash, no goods ship, and the cancelled
  invoice is added to `result.external_refused`. Authority advances and R_d are
  never sources for external payments.
- **Accounts**: `Economy.imports / exports / trade_balance / import_tax /
  export_tax`; per-delivery `TradeDelivery { seller, buyer, goods, units,
  arrived, paid, import_paid, export_paid, formal }`. Projection prints
  imports, exports, trade_balance per state.

## External money (the FX-shaped layer) — built

- At the opening F is split out of settlement assets: `R = R_d + F`,
  `F = min(R, opening_reserve_ppm · 12 · monthly nominal GDP)`. Only F funds
  cross-border payments; R_d keeps authority interest/advance service and
  Treasury advances.
- Limits refresh every month in `refresh_external` (`circuit.rs`), from M̄ (trend
  external payments) and trend GDP:
  `facility_limit = facility_months · max(M̄, facility_gdp_ppm · trend GDP)`;
  `floor = floor_months · M̄`;
  `ceiling = max(ceiling_months · M̄, ceiling_gdp_months · trend GDP)`.
  Keys: `external.*` in `balance.json`.
- `circuit/external.rs::external_settlement` runs facility interest then
  scheduled principal from F, passes pool receipts to claimants pro rata,
  redeems below the floor, recycles `recycling_ppm` of the excess above the
  ceiling into pool cash against a named claim, and writes off a facility after
  `default_months` with the haircut borne by claimants. The pool never mints.
- Reading: `ExternalReading::reserve_months` = F / M̄, `None` while M̄ = 0.
  Foreign reserves are fogged (believed/unknown); facility drawings are public
  fact. The view block carries reserves, reserve months, M̄, floor, ceiling,
  facility limit, pool claim, facility, arrears, draw/receipt/recycle/refusal.

## No exchange rates, no conversion

There is **no parity, currency or conversion field anywhere in `crates/`**.
One unit, one `FinanceBook`, all cross-border legs settle at 1:1. The design
adopted reserves + an adjustable peg (W-173) and the owner cut it back to
reserves only (W-176); the peg, the reserve-currency issuer, the post-1971
float and capital flows are deferred modules D1–D3, each needing its own
adoption. `docs/design/06-economy-soft-power.md` §6.4 carries the deferral.

- **`devalue` is not a parity change.** `BroadDecision::Devalue` gets duration 3
  from `broad_admission`, sets `devaluation_until`, and logs `Devalue {
  previous, current }`. It both scales the seller's route weight by
  `1 + devaluation_export_bonus_ppm` in `trade.rs::routes` and applies a one-shot
  price step (`devalued = previous * (1 + inputs.devalue)`) before the bounded
  monthly change; the peg/conversion model itself stays deferred. Confirm the
  construction of `inputs.devalue` before naming the balance key that feeds it.
- **Rivals devalue on any negative trade balance** (`ai/policy/economy.rs`),
  with no reserve condition — W-176 reverted that.

## Currency attack — both legs wired

`programme:currency-attack` on `verb:economic-warfare` (family E, two stages:
position capital, then attack). The era gate is a hard-coded `year < 1971`
refusal in `systems/inputs/programme.rs` (the verb's own `era_from` field is
authored and unread; `SupplyCut` and smuggling are the same pattern with 1960).

`EffectKind::CurrencyAttack` (`effect.rs`) scales by the **attacker's**
`financial_depth` and pushes `(until, inflation, flight)` onto the target for
`currency_attack_months`. Both legs are live since P2: the flight element feeds
`currency_attack_pressure` (crisis flight trigger) and the inflation element
enters the price block as `inputs.currency_attack_inflation`. Confirm the reader
at the `change` block before describing an attack's effect.

## Verifying that a balance key is actually live

The four-file chain (core field + `balance.json` + validator list + session
mapping) proves a key is *declared*, not *read*. To test a claim about
behaviour:

1. Grep the **field** name in `crates/core/src`, excluding
   `economy_balance.rs` (the declaration) — hits only in `session/`, `content/`
   or tests are not readers.
2. For a tuple/struct field, check **each component** has a consumer; a fold
   over one element of a 3-tuple leaves the other two dead.
3. Confirm the consumer is on the monthly path from `systems/economy.rs` (or a
   command in `systems/inputs/`), not only in a test fixture.

## Inflation

`Economy.inflation` is set once a month in `monthly.rs`: `previous_price` is read
before `domestic.finish`, `next_price` after it, and inflation is their ratio
change, Q32. **It is a monthly rate.** The field's doc comment says "Annual price
pressure" — stale; every threshold compared against it is monthly
(`crisis_inflation_trigger_ppm` ≈ 1.67%/month).

The only price equation is in `circuit.rs` (the `unit_cost` → `next = c.price *
(1 + change)` block):

- `excess = clamp((affordable_demand − supply) / supply, −1, +1)`; `supply == 0`
  with demand gives 1.0.
- A basic food/energy shortage withholds `supply.price_control_ppm` of *positive*
  excess — rationing absorbs the shortage instead of the price.
- `growth` = unit-cost change month over month, clamped ±100%.
- `change = demand_price·excess + cost_price·growth + monetary·overhang +
  currency_attack_inflation`, clamped ±`price_step`. The admitted devaluation
  multiplier applies once before the bounded change and inflation is measured
  against the pre-step price; the price is clamped to `[price_floor,
  price_ceiling]`.
- **Read the crisis trigger as a gap, not a rate.** At `demand_price_ppm` 0.10
  the 1.667%/month trigger is a 16.7% excess-demand gap (`trigger_ppm ÷
  demand_price_ppm`); a 1% monthly move is a 10% gap. When explaining an onset,
  quote the demand/supply ratio and name the funded buyer row that makes it.

**No expectations and no wage indexation**, but since P1/P2 the change block
reads two money channels besides goods-market demand: the monetary-overhang term
(`inputs.monetary * inputs.overhang`) and the currency-attack inflation leg
(`inputs.currency_attack_inflation`). Money also moves prices by being spent into
`affordable_demand`. Do not repeat the old claim that the price law has no money
term; read `inputs` at the `change` block in `circuit.rs` before describing it.

Readers: the crisis axis, the AI remedy/phase, the projection (`OwnEconomyView`),
the CLI screen and the hash. Inflation is **own-only** on the wire — a foreign
observer does not see another state's inflation or price index; only
`EconomyView.crises` is public. A covert attack on prices is therefore steered by
a believed reading or noticed only as a started inflation crisis.

The old note that these inflation keys were declared and unread is stale. After
P1/P2, `economy.monetary_inflation_ppm` (overhang gain),
`economy.inflation_sol_erosion_ppm` (erosion gained per unit of above-target
inflation) and `economy.inflation_decay_ppm` (monthly erosion decay) have live
readers in `circuit.rs`; check the `inputs.devalue` construction for the key
feeding the devaluation step before citing `economy.devalue_inflation_ppm`.

Counterfeit consequence: forged units must become spendable demand. Openness
leaks extra demand into imports (and later into `external_refused` refusals); at
`demand_price_ppm` 0.10 the full `price_step` move needs ~50% excess demand; the
price ceiling caps cumulative damage; and there is no cash/notes channel, so
"inject money" means crediting deposits and choosing who bears the unbacked
liability.

## Diagnosing an opening or crisis wave from an econ-harness trace

Trace schema `wwx-economy-trace-3` (e.g. `<run>/great-power.trace.json`):
`trace['months'][i]` is one completed month; the opening is `trace['opening']`.
- `months[i]['states']['state:XXX']['levels']['inflation']` — completed monthly
  inflation, Q32 raw (divide by 2^32). `['crises']['inflation']` is
  `[severity_raw, since_tick | null]`: active iff `since_tick` is non-null, and
  severity is a unit interval, not ppm.
- `months[i]['monetary']['circuits']['state:XXX']['circulation']['price_transmission']`
  — the decomposition: `terms_raw` = [demand term, cost term, monetary term,
  currency-attack term] in Q32, plus `change_raw` and `prices_raw`
  = [previous, next, bounded]. Read this before blaming anything: it attributes
  the month's inflation to each term directly.
- Aggregate across all states and months with Python (median, p10/p90); a wave
  is a distribution, not one state's reading. `state:USA` is a fine worked
  example but never the evidence.

Analytic rules:
- **A settlement-1 wave can be a one-off level correction or a steady-state
  gap. Test it on the demand/cost terms for months 2..N, not on the active-crisis
  count.** Severity hysteresis and the recovery rule keep a state `active` after
  pressure falls, and a state can clear then re-onset; count
  `levels.inflation > trigger` separately.
- **If the demand term stays near its opening size in later months, the excess
  is structural** — nominal spending re-forms each month. A one-settlement crisis
  grace then only moves the cliff to the next settlement; a threshold tweak or a
  raised trigger hides a persistent regime instead of removing it. The real fix
  is a monthly plan identity: record the funded order book every month, extend
  the W-161 opening balance with every funded buyer (household budget W-162,
  producer inputs, treasury budget + procurement W-163, investment W-164,
  black/covert goods), and bind the standing monthly envelopes to the plan's
  shares (W-301/W-302). Raising opening potential instead rewrites every authored
  GDP/share/SoL calibration W-161 passed.
- **W-161 only checks `OpeningBalance { potential, household, inputs, public,
  stock }` against planned use.** It cannot see private investment orders or a
  procurement/budget overshoot: those are funded orders the rules place at
  month 1, not plan rows. Check plan vs actual orders before calling an opening
  balance wrong.
- **Verbal crisis names differ from the severity band.** Severity accumulates
  `excess` per month above trigger and decays by `crisis_recovery_ppm` only when
  pressure is below `end`; the trigger/end comparisons are strict. Monthly cost
  = severity × `crisis_*_stability_ppm` and production drag = severity ×
  `crisis_*_drag_ppm`; at sub-1% severity both are negligible — the damage of a
  MILD onset is the AI policy wave and the blocked passive stability recovery
  (`stability_recovery` treats any active crisis as a blocker), not the direct
  cost. Say which one you mean.

Quirks that cost time:
- `content/balance/balance.json` line 3 is one enormous `$comment`; grepping the
  file floods the window. Read the key's numeric line by name, or read the
  typed `Default` in `crates/core/src/economy_balance.rs`.
- The harness can exit 1 on an invariant while still writing the report and
  trace. Read the report/trace and the named invariant in stderr (a stale
  formula in `crates/econ-harness/src/invariants.rs` is not the economic bug in
  the report) rather than treating exit 1 as "no data".

## Opening-demand reconciliation (W-301 → W-302): month 1, then the standing monthly plan

- New readings in `crates/core/src/systems/economy/circuit.rs`: `OpeningOrderBook`
  rows `household`, `inputs`, `public_budget`, `public_procurement`,
  `private_installation`, `programme`, `other`; `OpeningReconciliation`
  (`orders`, `orders_total`, `potential_total`, `ratio_ppm`,
  `within_five_percent`, `check()` — ±5% of opening potential).
  `CirculationReading` carries `opening_order_book` for the opening month;
  `truth.domestic.opening_reconciliation(state)` returns it (`None` from month
  2). Checkpoint layout 11, law pact/71, save 115.
- Month-0 caps (gated on `tick == 0` / `month == 0`): no private installation
  units (`investment.rs`); `opening_public_lines` in `monthly.rs` splits the
  W-163 opening treasury plan into defence/administration/investment lines so
  budget + procurement draw one plan; opening household shopping is targeted at
  the W-161 basket (C4 surplus/reserve suspended in month 1, tax cash-timing
  top-up); producer input/preparation reservations and imports are skipped at
  tick 0; opening household supply is home-only.
- Measured after W-301: settlement 1 has 0/69 inflation onsets in every seed and
  the passive run; month-1 inflation median 0.31%, max 1.18% (all below the
  1.667% trigger); the 16 curated W-161 checks pass; all 69 order books are
  within ±5% of potential. 25 states still exceed the 0.5% internal target
  because actual month-1 supply is 94.5% of opening potential, not because
  orders are too large.
- **Month 2 still re-fired after W-301: 51/69 above trigger, median 2.70%,
  max 5.0%** (month 3: 46 above, 2.10%). The demand term was again the cause
  (month-2 median term 2.9%). World order rows vs opening plans: public
  budget+procurement 1.69× (month 3 1.87×), household 1.04× with C4 resumed,
  private installation 5.4% of supplier orders, residual foreign/other 4.8%.
  Opening-only reconciliation does not remove the wave; the monthly rules
  regenerate the gap — the standing monthly plan (W-302 below) is the follow-up.
- **The 1.69× is an envelope-size mismatch, not a double-spend.** The ordinary
  monthly `budget_plan` reads `trend.revenue` (W-217), while the W-161 opening
  plan reads `opening.treasury_units`; defence/admin budget orders and
  procurement (the public investment priority line) are separate lines of that
  monthly plan. Month-2 world public orders 164,843 vs the 97,670 opening plan
  (median state 1.56×; SUN 3.45×, BGR 3.13×). A standing fix reconciles the
  monthly envelope; it does not dedupe two lanes.
- Harness: `crates/econ-harness/src/circulation.rs` exports the order book and
  reconciliation in the opening report; the behavioural tests live in
  `crates/session/tests/economy_opening.rs` because content admission
  (`fit.rs::w161_admitted`) is build-time and cannot see runtime orders.
- Harness invariant drift was fixed separately: the black-recycling check now
  matches core's quarterly trend step (`delta/4`, min one signum step), the
  establishment-commitment reserve basis, and the grey patronage fallback.
- Evidence layout: `.wwx-cache/verify/econ-harness/<tag>/report.txt` plus one
  directory per run.

### W-302 — standing monthly plan identity (from month 2)

- Every month records the same seven-row funded order book beside potential,
  reset each month while the opening plan and potential stay stored; the harness
  report prints per-month rows, orders/potential, demand-price term, inflation
  median/max, states above trigger, active, onsets and mean severity.
- The standing monthly public goods envelope (defence + administration +
  investment/procurement) is the opening plan's public share of potential per
  state, converted to money at the current price (`plan_public_lines` in
  `monthly.rs`), replacing the trend-revenue-sized monthly lines. Revenue above
  it is left unspent (or follows the existing surplus rule). C4 household
  spending and W-164 installation count in the plan from month 2; W-301's
  month-1 opening reconciliation stays for month 1 (C4/installation suppressed
  there) so settlement 1 stays at zero onsets.
- Pins: law `pact/72`, save `wwx.save/116`, checkpoint layout 12, truth domain
  still `wwx-truth-v176` (the derived order book is not hashed).
- Measured after W-302 (shipped-live seed 20260921, 3 months): m1 unchanged
  clean — median 0.31%, max 1.18%, 0/69 above trigger, 0 onsets, book 676,984 /
  680,046 = 0.995×, 0/69 outside ±5%. m2 median 1.71%, max 5.0%, 36/69 above
  trigger, 36 onsets (was 51), book 788,154 = 1.159× potential (+15.9%): rows
  household 637,640 (93.8%), inputs 14,713 (2.2%), public 26,012 + 55,646
  (12.0%), installation 54,023 (7.9%), programme/other ~0. m3 median 0.84%, max
  2.31%, 7 above trigger, 1 onset, book 694,772 = 1.022× — world inside ±5%,
  but 31/69 states outside ±5% from state dispersion (m2 CAN 2.61×, LUX 0.85×;
  m3 ISL 1.39×, LUX 0.86×).
- Reading: after W-302 the plan is not the defect; the month-2 wave is a
  transition bulge from deferred C4/installation after the suppressed month 1
  (household jumps to 93.8% of potential) plus state-level dispersion. Options
  reported, none applied: phase deferred spending over m2–m3 (preferred — the
  steady state is already ~1.02×); raise potential +15.9% (+10.4% to reach +5%)
  or cut 9.4% of funded orders; then rebalance states.
- **Keep a won invariant when a follow-up law changes the monthly rules.** The
  first W-302 pass let C4/installation and the standing envelope into month 1 as
  well: the book rose to 1.13× potential and 29–30 states re-entered crisis at
  settlement 1. The accepted arrangement keeps W-301's opening reconciliation
  for month 1 and starts the standing rules at month 2. A worker may replace the
  old zero-onset test with a residual-pinning test when its change regresses the
  invariant — check the test diff before accepting the commit and steer back to
  'keep the invariant test, pin the residual separately'.

## Household readings and economic indicators — what exists

Read this before answering "what indicators, statistics, inequality or PPP can
we add?". It is the household end of the same circuit, and the laws above (one
aggregate price, no parity, fog) bind every reader built on it.

- **Per-class paid flows: `ClassOutcome`** (`systems/economy/circuit.rs`). It
  carries `people`, `wages`, `works_wages`, `insurance_contributions`,
  `insurance_benefits`, `dividends`, `support`, `taxes`, `consumption` / `spent`
  / `needs` by category, `employment`, `wage_arrears`, `deposits`,
  `disposable_income`, `basic`, `real_income_raw`, `opening_sol`, `reference_sol`,
  `deprivation`, `dispossession`. That is the household side of the national
  accounts, already computed every month — do not rebuild it in a reader.
- **The existing purchasing-power measure** is
  `real_income_raw = (wages + dividends + support + insurance_benefits −
  insurance_contributions − taxes) / (people × price)`, exact Q32 in the monthly
  fold. `income_sol` then values that real income against the class's own basket
  interpolated between its SoL-0 and SoL-1 baskets at opening prices, so "income
  in basket units" is also already a reader. Two purchasing-power concepts exist;
  a third is almost certainly a duplicate.
- **Twelve completed months are retained** per state in `household_history`
  (`class`, `basic`, `deprivation`, `disposable_income`, `deposits`), bounded to
  12, excluded from the truth digest and projected as `household_history`.
  A longer series does **not** require a truth change: `Country` has no
  `Serialize`, the save bundle carries no world state, and a campaign is
  reconstructed by replaying its commands, so an unhashed ring rebuilt in the
  monthly recorder is deterministic and free of hash/save/law bumps. Keep the
  ring bounded (61 entries give a 13th-month y/y and a 61st-month five-year
  comparison); prove the change with an identical century hash, not with a
  truth version bump.
- **The only sub-stratum income distribution is province × class.** `income_of`
  (`truth/pop.rs`) scales a class's real income by
  `development·w_d + infrastructure·w_i`; `ProvinceIncome` (`truth/income.rs`)
  builds a province's class table through that same function. A Gini over the
  three strata carries no within-stratum information; a Gini over province ×
  class cells is a real distribution but a full-map pass — own state only, or
  LOD-gated, never monthly for every state on the century replay.
- **One aggregate price per state, opening at `Fixed::ONE`.** No per-good prices,
  no parity field, no conversion. Opening parities are 1 by construction (W-176
  keeps the peg deferred), so "PPP-adjusted income" reduces to the real income
  above. The only additional construct the engine supports is a relative price
  level `P_c / P_ref` for one reference basket, and that is a model assumption,
  not a measurement.
- **Fog, before the design (W-158, W-265).** Published for foreign states: formal
  real and nominal GDP, formal sector shares, the national budget (defence net of
  the intelligence transfer), trade partners / imports / exports / balance, debt
  owed to the observer, a started crisis's kind and severity, and
  unemployment / participation / attainment under the published-statistics rule.
  Private: class cash, consumption, private arrears, bank balance sheets,
  reserves, grey and black. Believed: crisis risk, true debt, black budget, grey
  sector, foreign class cash. Any inequality or purchasing-power reading is
  therefore own-only; a rival's value arrives as a believed scalar with
  confidence and as-of through a network, in the W-148 shape.
- **Where a new reading goes.** Compute it in the `output` phase and store it in
  the `Derived` store's `Output` (`stores.rs`) — not truth, so no hash bump, no
  save migration and no re-record. Project it as a DTO and bump `VIEW_SCHEMA`
  when the view's shape changes; `apps/ui/economy.ts` hard-codes the accepted
  schema string and rejects an unreviewed field by name, so the UI reader and
  its test move in the same commit. A reading that has to be persisted is a
  mechanic, not an indicator, and needs the full command → admission → truth →
  ledger → projection chain.
- **Read the canonical owner, never re-derive.** `Economy.gdp` is the published
  real GDP at opening prices; `trend_gdp` is an internal smoothing used by the
  external limits and is not output. The published deficit is
  `Economy.settlement.public_deficit()`, not a method on `Economy`.
  `DomesticBook::basic_basket_cost` is food + consumer at the current price for
  the whole class, not all seven categories and not per person.
  `essential_dependence` is the largest partner's share of essential use — a
  concentration measure, not "imports as a share of consumption".
- **The opening is not a measurement.** `ClassOutcome.real_income_raw` is zero
  at the opening and first measured after the first settlement, so an index
  labelled 1945 = 100 is really first-settled-month = 100. Say so in the
  printed line rather than implying the opening month was observed.

## The black budget: where the covert units come from and where they land

A covert "unit" is the same `Money` unit as prices, wages and GDP (content
authors GDP in monthly million 2011 int$). There is no second currency and no
separate pool: the black budget is an ordinary deposit account, `routes.black`
in the same `FinanceBook`, read through `Truth::black_cash(state)`. No routes
means no cash. It earns no interest (deposit interest is paid only to class
accounts) and has no overdraft: an unpaid link, programme or allocation suspends
(W-259) instead of accruing arrears, and an establishment that cannot pay
carries a shortfall into its headcount.

**In (monthly, in this order)**
- **Official transfer.** `fiscal::public_spending` runs
  `defence_split(envelope, intelligence_share)` BEFORE military procurement
  (W-253): the share is taken off the top of the defence envelope and crowds
  out military goods 1:1. `Lever::IntelligenceShare` is a phased unit-interval
  lever, opening per state and capped by `covert.intelligence_share_max_ppm`;
  the AI nudges it by `covert.intelligence_share_response_step_ppm` when
  underfunded or above `covert.intelligence_share_reserve_band_months`.
  `BudgetSettlement.defence` books `defence_paid + black_paid`, and
  `public_deficit()` then subtracts `black_inflow` — the published budget shows
  defence net of the transfer (W-265) although the Treasury really paid it.
  That subtraction is the fog, not a bug.
- **Grey proceeds.** `CommandPayment::GreySkim` moves the HOST state's
  grey-sector cash into the actor's black account: earned from the target's
  informal economy, not minted, and uncapped by the national budget (design
  8.8).
- **Named receipts.** `black_credit_other` (a funded money effect paid in).
- **Opening stock.** With an establishment, `establishment_reserve` =
  `covert.opening_reserve_months` × (payroll + facilities + inherited
  operations); otherwise the `budget.opening_units` diagnostic fallback. The
  slice's flat "8 units a month" and its 12-unit opening are historical —
  `budget.monthly_units` is retired and only the fallback survives.

**Out (every leg is a transfer to a named account)**
- Verb prices live in `content/verbs/verbs.json`: `cost.start_units` at
  admission, `per_month_units` while a staged programme runs, `upkeep_units`
  for a held task, and `recipient` naming the beneficiary. Most verbs pay
  `target-services`; the class-targeted ones are `fund-opposition-party` →
  `target-lower` and `cultivate-asset` → `target-middle`, and
  `counter-intelligence` pays `actor-services`. Network establishment,
  counter-intelligence and coup failure have their own roles in
  `content/economy/economy.json` `covert_costs` (network → `target-middle`, the
  other two → `actor-services`).
- Patron links (party, figure or government upkeep) debit the patron's black
  account and pay the organisation's recipient in the host state.
- Establishment: payroll → the state's classes (middle stratum first, then
  lower, then upper; adds `wages` and `employment`), facilities → administrative
  goods at the domestic price, training → the services sector. It targets a
  share of the black receipts trend
  (`covert.establishment_target_receipts_share_ppm`) at the state's own wage per
  head, so the same units buy fewer heads in a rich state.
- Service development (lever, W-254): black cash above the month's due task
  charges → own services sector, buying intelligence capital.
- Recycling (W-194): cash above `covert.black_reserve_months` of inflow buys
  consumer/luxury goods from the state's own grey sector — the terminal purchase
  that turns an idle hidden programme into visible demand and corruption.

**Where the recipient's economy takes it.** A class account books the receipt
as `support` in `command_income`, which enters disposable income and is consumed
and taxed. A sector account simply gets the cash, which then flows through the
ordinary monthly settlement. A cross-border payment is a transfer, never trade:
it does not enter `imports`/`exports`, so a foreign operation is a resource
transfer out of your economy into the target's services sector.

**The second constraint is people.** `staffing::monthly::Cohort::select` takes
capacity = establishment headcount, cash = black cash and due = the month's
charge, and picks which tasks are served (behind `balance.staffing_enabled`;
disabled falls back to the legacy aggregate quote). Money alone does not buy
parallel operations; hiring does.

**One charging function.** `programme::charge_a_month` is read by the world, the
projection's budget line and the AI, so the screen and the charge cannot drift.
`BlackBudgetMonth` (truth) is the closed decomposition: opening, official
transfer, grey, other named income, payroll, facilities, training, programmes,
allocations, links, capital development, recycling, closing.

## Coercion instruments: what exists and what gates it

- `Command::Sanction` / `LiftSanction` — `Economy.sanctions`; `trade::embargoed`
  zeroes the whole link in both directions, all goods, and a patron's sanctions
  bind its clients one level deep. `sanction_alignment_ppm` fires only when the
  target is your own client. No sender cost, no tiers, no third-country evasion,
  no rival rule; the projection carries the owner's own list, so the target does
  not see who sanctions it.
- `Command::CutSupply` — food or energy only, `leverage_months` duration,
  hard-gated 1960+, refused unless the actor supplies `leverage_threshold_ppm` of
  the target's imports of that category; resentment only if the target is your
  client.
- `Lever::Tariff` — one global phased lever; the import levy is capped by
  `import_tariff_max_ppm` and the export levy by `export_tariff_max_ppm`. No
  quota, no import ban, no per-partner rate, no retaliation rule.
- `Command::Invest`, `SetExtractionTerms`, `ForceLoan` — all `patron`-gated: the
  host must be a government you installed. Invest covers only
  extraction/industry/finance/services; `ForeignAsset` carries equipment titles,
  installed capacity and the last return. No purchase from a non-client, no
  concession market, no strategic-stockpile command, no exclusivity.
- `TakeForeignDebt` (own borrowing), `GiveAid` / `GiveFoodAid`,
  `RestructureExternal`, `BroadDecision::Default` — default writes off
  `default_haircut_ppm` against named creditors; **no collateral, no asset
  transfer, no debt-for-equity**. `abroad::loss` on losing a client removes the old
  patron's `ForeignAsset`s (`AssetLost`) and may repudiate client loans — a de
  facto expropriation on relationship loss, not an instrument.
- Currency attack: see the section above. `EffectKind` has no other economic
  coercion kind.

## Substrates that block new instruments

- **No foreign-claims register.** One `FinanceBook`; accounts belong to a state's
  sectors/classes/treasuries with no owner-state or residence tag, and `Creditor`
  is a bank handle. `ForeignAsset` is physical titles only. Freezes, seizures,
  capital flight as a flow, collateral and debt-for-equity all need this first.
- **No coercion cost / legality / status layer.** Sanctions and cuts are booleans;
  there is no war-or-crisis status machine, no legitimacy price, no
  counter-measures and no evasion.
- **No sea control.** Sea zones are geography (`truth/map.rs`); there is no navy,
  no blockade and no war phase — §07 step 8 is unstarted.
- **No cash, no money stock, no securities market, no bank run.** Money is
  deposits; there is no note issue, no M0/M1 reading, no equity market or secondary
  trading, and no depositor-run mechanic. "Crash their market" has nothing to
  crash; only the crisis flight axis exists.
- **No AI rules for any coercion instrument.** The rival's whole economic policy
  is: nationalise when hosting foreign assets in deficit, devalue on any deficit,
  take foreign debt when broke.
- Every new instrument still needs the command → inputs admission → truth (+hash
  bump) → ledger action/fact → projection + fog test → content effect (if covert)
  → four-file balance chain. A covert seizure cannot write beliefs from the economy
  phase; belief writes belong to `attribution`.
