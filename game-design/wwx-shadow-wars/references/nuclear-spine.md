# The nuclear spine (WWX)

Use before editing the nuclear threshold, the programme pipeline, prevention, arms
control, or the deferred 07a/07b/07c documents. The authoritative prose is in the
repo; this is the map and the invariants a change must not break.

## Where it lives

| Concern | File |
| --- | --- |
| Threshold, taboo, escalation, doctrine | `docs/design/07-military-deterrence.md` 7.1-7.3, 7.9 |
| Programme pipeline, discovery, prevention, war aim, treaty path | `07-military-deterrence.md` 7.4 |
| Second-strike threshold (build model deferred) | `07-military-deterrence.md` 7.5; `07a-second-strike.md` |
| Closing door / pacing | `07-military-deterrence.md` 7.6 |
| War aim, strategic strike, no tactical command | `docs/design/03-world-map.md` 3.6 |
| Programme gates, research tree, facilities exception | `docs/design/10-technology-proliferation.md` 10.4, 10.6 |
| Covert sabotage, election mandate | `docs/design/08-covert-action.md` op 20, political endgame |
| Verification, ratification docket, umbrella | `docs/design/09a-bloc-and-crisis.md`; W-205 |
| Balance levers | `docs/design/15-balance-tuning.md` NUCLEAR group |
| Build spec | `docs/milestone-8-military-preplan.md`, `docs/milestone-8-military-deterrence.md` |
| Deferred | `07a-second-strike.md`, `07b-latency-and-safeguards.md`, `07c-nuclear-aftermath.md` |

## Invariants

1. **A state is nuclear only at a deliverable warhead.** Nuclear status is an
   outcome of the pipeline, not a diplomatic flag.
2. **The programme is physical:** theory -> labs -> fissile (reactor +
   reprocessing, or enrichment) -> weapons works -> delivery. Facilities are
   named and attackable; theory and labs are watched and sanctioned, not bombed.
   The upper ladder opens at the first fissile facility or a test.
3. **Discovery is a per-observer belief:** stage estimate, confidence, last
   evidence, known facilities. At 0.60 the prevention window opens for that
   observer alone. A test sets confidence to 1; a defector shortcuts collection;
   a decoy can be bombed. There is no shared truth.
4. **The prevention window** opens at discovery and closes at second-strike
   credibility. Before a warhead, prevention can be ordinary war. After a
   warhead, any direct attack on the homeland is a threshold crisis, not a
   conventional war. After second strike, only deterrence, arms control and
   subversion remain.
5. **The prevention ladder** is demand, squeeze, covert, proxy, blockade, strike,
   war, occupation: cheapest first, one rung per failure. Every rung above covert
   is visible, so a prevention war is warned before it starts.
6. **Aims are declared, settlements are earned.** `DisarmProgramme` is the
   limited aim (facility provinces, disarmament treaty). Regime change (puppet or
   annexation) is the maximal aim: declarable at once, imposable only at the
   decision point. Annexation inherits the programme, the scientists and the
   survivors.
7. **Bombing destroys capacity, not knowledge.** Setback months are destroyed
   capacity divided by rebuild rate; strikes buy time, every strike raises the
   target's resolve, and the door still closes. Prevention is not a cure.
8. **Arms control is the off-ramp and the enforcement.** A freeze can be signed
   before a war; the disarmament treaty follows one. Treaty quality is freeze,
   standard or deep, capped by the signatory's mandate; exposure drops it a band
   and damages the instrument for every other treaty the sponsor signs.
9. **A covert-installed government is a path to a treaty, not a bypass.** It
   passes ratification, verification, the pawn's fidelity/autonomy and exposure
   like any other signatory. A client's treaty is a lease; a convert's is a
   settlement.
10. **No accidents.** Any player nuclear use ends the campaign; an attack on the
    player ends it; AI-AI nuclear war requires the player's hand (R4). The
    player's arsenal is inherently unusable; its value is immunity, not
    employment.
11. **Legibility.** Every nuclear outcome names its term: which observer
    discovered what, which facility was hit, which node failed, which treaty band
    was signed.

## Deferred gaps - do not fill them inside 7.4

- `07a` second strike: credibility is authored until the build model exists.
- `07b` latency and safeguards: the design is binary until the threshold state
  exists.
- `07c` nuclear aftermath: an AI-AI exchange is a flag with no consequence until
  it is built.

Open the deferred document and answer its questions; a paragraph added to 7.4 is
not a design.

## Pitfalls

- Do not add a prevention rung that bypasses the discovery belief or the
  threshold crisis.
- Do not give the player a nuclear-use button. AI-AI exchange is an emergent
  consequence of the player's operations, never a designed operation.
- Do not reduce prevention to a single "stop the programme" action; the ladder
  and the setback rule are the design.
- Do not add a second treaty or ratification system. Use 09a's bounded docket and
  the existing verification fog; the break-out bonus is the only new term.
- Do not let a new war aim annex by default. Limited disarmament is the default
  settlement; regime change is the escalation.
- Do not restate constants here. Numbers live in the design section and 15.2.
