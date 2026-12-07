# Late-game and endgame design (shipped games)

Read before any pacing, endgame, victory-condition or "the last era is empty"
discussion. This is the distilled mechanism audit; the full sourced report sits in
the Drive folder *Grand strategy competitor research*.

## The framing that decides what to borrow

- **Pure grand strategy mostly has no victory condition.** EU4, Victoria 3 and CK3
  end on a date and show a score or rank. Their late game is kept alive by systems
  unlocking and internal threats, not by a bar.
- **Explicit endgames are a 4X convention**, and that is where the anti-slog design
  work lives.
- **WWX is a hybrid**: pausable real-time century plus a 4X win threshold. It
  inherits the 4X ending problem, so it needs the 4X fixes; it cannot take the
  grand-strategy escape of having no finish line.

## Four levers that work

### 1. A new board, not bigger numbers
Late game needs a new object to compete over, not a larger version of the same one.

- **Victoria 3 power blocs**: led by a Great/Major Power, one bloc per country,
  principles, cohesion, Influence upkeep; vassalizing members hurts cohesion; blocs
  can be dismantled. Dozens of bilateral ties become a handful of competing objects.
- **Stellaris Galactic Community → Custodianship → Galactic Imperium**: resolutions,
  diplomatic weight, favours, a council with veto and emergency sessions; then the
  Community can be converted into an empire, federations disband, and a rebellion
  mechanic exists to tear it down. The political layer itself transforms.
- **EU4 ages**: era-scoped objectives, abilities and gated disasters, with rising
  ability costs so the set cannot be maxed early.

### 2. An endogenous crisis whose odds rise with time-to-victory
Stellaris DD #30 is the clearest statement: crises exist for the point where the
player "feel[s] that you've already won", and the chance increases the longer the
win takes. Some techs are risky — researching is safe, *using* is not. Crises can be
exploited as well as survived (unique tech, favourable map change). Humankind uses a
shared externality instead: pollution penalises the industrial leader locally, then
globally, and can end the run. TWWH3 lets the player set crisis timing at campaign
start and telegraphs what will come.

Pattern: **endogenous, telegraphed, exploitable**. A cutscene with a spawn timer
that ignores the board reads as punishment, not consequence.

### 3. A cost of size that cannot be bought away
Stellaris spent years on administrative capacity, admitted the design "never really
worked out", removed the cap, and made sprawl something the player "can never
mitigate anymore", softened only by a different resource (Unity). EU4: unrest is
made relevant again late, and Absolutism is a late power spike earned by actions
(harsh treatment, reducing autonomy), not a timer. The rule: **a cost you can fully
mitigate is a purchase, not a cost.** A money upkeep on a money snowball is a
rounding error with a progress bar.

### 4. A decisive-margin exit
Old World caps at 200 turns and triggers **double victory** when the player doubles
the nearest AI's score — explicitly to avoid "push End Turn fifty more times". Soren
Johnson's Designer Notes #11 is blunt: the ending is the hardest part of a 4X to
design, "no one has ever done this well", and "a surprise ending to a 20-hour 4X game
is not a good ending." If you have a threshold, the gap between "I have won" and
"the game says I have won" is the slog by construction.

## Three failure modes

1. **The chore bar.** A win condition expressed as a share of the map becomes
   enumeration. Stellaris launched with "own 40% of habitable worlds or conquer
   everyone"; the press called it "the long galactic clean-up", and a later patch
   replaced both with a score at the victory year.
2. **The payable cost.** See lever 3; the failure is the inverse.
3. **The illegitimate dogpile.** Hidden AI bonuses and automatic "everyone attacks
   the leader" switches are detected and resented. Soren Johnson notes that in
   multiplayer losers ganging up on the leader is normal, but in single-player
   "most people hate it when the AIs automatically declare war on the human as the
   player gets close to winning" — he shipped it only as an optional Ruthless mode.
   Civ VI emergencies are the legitimate shape: triggered when one civ gains a
   significant lead, put to a World Congress vote, only yes-voters join, shared
   vision and open borders, a 30-turn limit, a permanent reward on success and the
   target paid on failure. **Visible, opt-in, two-sided.**

## Secondary lessons

- **Scale is an interface problem.** Terra Invicta's late war is an 80-hour
  "cumbersome, repetitive slog" with dozens of points of interest; Distant Worlds 2's
  automation is only usable if it explains what it will do. Delegation without
  legibility feels like loss of control.
- **Early restraint beats late rubber bands.** EU4's internal design doc slows early
  expansion specifically so the game is not "decided by 1600". A game decided at the
  halfway point cannot be rescued by late content.
- **Rotating era objectives** (EU4 ages, Old World ambitions) give direction without
  predetermining a victory path. Soren Johnson rejects specialised victory
  conditions because they turn play into "an exercise in predetermination".
- **Settlement phases are a contested bid game** (HOI4 peace conferences: simultaneous
  blind turns, limited points, contestable demands). Sound intent, but any
  post-outcome minigame adds turns after the result is known — infer, do not assume.

## Designer-essay additions

Six rules from practitioner essays that the game-by-game audit does not spell out:

1. **Scale shift, not scale-up.** Expansion mechanics stop working past a certain size;
   the finale should happen at a higher level of abstraction, with the whole campaign as
   the build-up. The last act should be a different *mode*, not the same mode with more
   objects.
2. **Momentum, not a timer.** A game should always be heading toward its conclusion; a
   timer is the cheapest, worst way to get there. Build a one-way quantity you can steer
   but not stop (a gem pile, accumulating debt) whose filling ends the game.
3. **The optimal move must be the fun move.** Players should never have to choose
   between winning and having fun. If the rational endgame is to bank resources and
   wait, the design is broken; the scoring rule must reward conversion, not stockpiling.
4. **Strategy is decided before the player finds out.** By two-thirds of the way in the
   outcome is usually set; the rest is the wait. The engine should detect when further
   choices have a negligible effect, announce it, and offer to stop or simulate to a
   stable state. This is the dominance exit with its UX.
5. **Opposing strategies must be perceptible and plausible.** The player should be able
   to infer a rival's intent from the pattern of its actions. Test the belief AI on this:
   a rival's operations must read as a plan, not noise.
6. **History is a source of mechanics, not a script.** If a real event offers no player
   lever it is set dressing; pick the interpretation that produces a decision. Apply the
   test per anchor: what choice does this create?

Two warnings:

- **The roleplay cushion.** Players tolerate weak AI and loose balance when they are
  playing "what I want for my nation". A design that removes named characters and leader
  development loses that cushion and must make its systems and AI better than the genre
  norm — the answer is not to add characters late.
- **Midgame drag is structural when the subject demands the full timeline.** The first
  two Xs are over by halfway, and a century-long subject forbids ending early. WWX's
  structural advantage is that the fog never fully lifts: belief churn can be the
  late-game exploration layer — re-reading rivals, hidden programmes and shifting
  alignments, not new territory.

## WWX mapping — rules, not build plans

1. **Add a decisive-margin exit to the threshold.** When the composite is roughly
   double the next rival's for N consecutive months, offer the reckoning. A condition,
   not a new law; it fixes both "I know I've won" and the mop-up.
2. **Make the bloc the unit of coverage.** A consolidated sphere with cohesion and
   upkeep, where a client's own clients count toward the senior. Today coverage is a
   flat `held/states` count, the 2026-11-20 ruling is one senior per state, tier 1 is
   the only live rung and a coup the only live upward write — so the endgame mop-up is
   structural, not a tuning problem.
3. **Give the last era a new board, not better verbs at the same scale.** The
   2000–45 band is ~45% of the campaign's months and, by the closing door, subversion
   is the only path left.
4. **One endogenous crisis with time-scaled odds**, built from the player's own
   instruments (proliferation cascade, coercion blowback, permanent-emergency
   legitimacy). Not a scripted spawn; telegraphed and exploitable.
5. **Denominate the cost of size in legitimacy or attention**, not money, and do not
   let it be fully mitigated.
6. **Any coalition must be visible and choice-shaped.** This corrects the simpler
   "belief-driven balancing coalition" proposal: an AI that silently turns on the
   leader is the failure mode Soren Johnson documents. Surface it as a political act
   the player sees forming, can split or deter, with rewards on both sides.
7. **Give the last act a one-way pressure.** A global alarm/scrutiny pool fed by visible
   coercion, coups and exposure, which never fully decays; it raises counter-intelligence
   everywhere and makes containment likelier. It supplies the inertia the 1,200-month
   clock does not, and makes action the optimal late move.
8. **Use belief churn as the late-game exploration layer.** The map is known by 1975;
   the beliefs are not. Design the last era around re-reading rivals and hidden
   programmes, not around new geography or more of the same operations.

**Avoid:** multiple specialised victory conditions; surprise endings; a cleanup bar
as the final act; a settlement minigame that adds turns after the outcome is known;
hidden AI catch-up bonuses.

## Source anchors

Stellaris DD #30 (late crises), #153 and #215 (sprawl/admin cap), #159 (Galactic
Community), #199 and #201 (Become the Crisis, Galactic Imperium), #404 (crisis
paths); Vic3 DD #109 and #118 (power blocs); EU4 Age of Absolutism and Age of
Revolutions diaries plus the internal "Suggestions for EU4" ages document; Old World
Designer Notes #11 "The End"; Civ VI Emergency wiki (incl. the Anton Strenger quote);
TWWH3 Ultimate Crisis wiki; Humankind Feature Focus 12 (late game); PC Gamer Terra
Invicta review; RPS Distant Worlds 2 review; PC Gamer/RPS launch critiques of
Stellaris victory conditions.

The designer-essay rules come from Game Developer: Petrushenkov (scale shift),
Burgun (turtling/momentum; optimal versus fun), Stewart (strategy decided early; know
when the game is over; perceptible opposing strategies), Shafer (midgame drag), Murthy
(4X as RPG), King (history as mechanics), Bycer (large events and directors).
