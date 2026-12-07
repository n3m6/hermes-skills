# Technical Claim Triage

For posts that assert a scientific or engineering result: a new algorithm, a
proof, a benchmark record, a cryptographic break, a capability claim from a
lab. The work is deciding how much of it is load-bearing before writing a
single sentence about consequences.

## 1. The provenance ladder

Place the claim on exactly one rung and say so explicitly. Every rung below the
last is a claim about the authors, not about the world.

| Rung | What it is | What you may conclude |
|---|---|---|
| Vendor / lab announcement | A blog post, launch page, or press release | That the organization asserts it. Nothing about truth. |
| Preprint | ePrint, arXiv, GitHub paper, no refereeing | That a document exists with the stated claims. |
| Peer-reviewed | Accepted at a venue | That reviewers found no fatal error, at the time. |
| Independently replicated | A second group reran it | That the artifact behaves as described. |
| Challenge-proven | A public leaderboard, first-blood submission, or recovered key from a public instance | That the result is real, at that instance's parameters. |

Two corollaries that carry most of the weight:

- **A vendor's own disclaimer is the strongest sentence in the release.**
  "Does not affect deployed standards", "no immediate threat", "research
  setting only" — quote it before any performance number. If the authors scope
  the result down, a post that scopes it up is producing inference, not
  reporting.
- **No replication yet is not disproof, but it is the correct headline.**
  "Nobody outside the lab has reproduced this" is a complete finding and
  belongs in the first paragraph, not the last.

## 2. Proof chains and conditional theorems

Machine-checked mathematics has become common in these claims, and it creates a
specific false confidence: **verification checks the derivation, not the
axioms.**

Procedure:

1. Find the theorem's hypotheses. A result stated as "assuming construction C"
   is a theorem about C, not about the problem.
2. Check whether C is refereed, replicated, or itself produced by the same
   group. If C is an unreviewed preprint from two weeks earlier, the entire
   chain is one unverified assumption deep.
3. Look for the weaker-bound caveat. It is common for the formal proof to cover
   a looser statement than the informal paper claims; the sharper claim is then
   argued in prose only.
4. Check whether the verification is of the *main theorem* or of split lemmas on
   a third-party formalization site. "All lemmas verified" can coexist with the
   headline result being unformalized.

Write it as: "conditional on X, which is unreviewed" — and then state what
happens to the conclusion if X falls. Usually: nothing at all.

## 3. Asymptotics versus deployed parameters

Any claim phrased with O(·), o(1), "subexponential", "quasi-polynomial", or
"breaks the square-root barrier" is a statement about a limit. Before it can
mean anything, convert it:

1. **Evaluate at the deployed size.** Substitute the real parameter (key bits,
   block count, model size) into the paper's own exponent and compare against
   the best existing method at the same size. A bound that is asymptotically
   superior is frequently numerically worse at the sizes in use.
2. **Find the crossover.** Many papers state the threshold in a footnote; if
   not, solve for where the new cost overtakes the old. Report the crossover in
   the same units the reader thinks in (key bits, decimal digits, years).
3. **Treat constants as the whole argument.** An algorithm that is "2^{o(n)}"
   only because it degenerates to exhaustive search below an astronomical n is
   a galactic algorithm: true, publishable, and inert. Say which one you are
   looking at.
4. **Check the footnote corrections.** Expert commentary often finds an
   algebra slip that moves the crossover by exponentials. When a specialist in
   the field has posted a correction, that correction is the current best
   estimate.

Worked shape: an exponent of the form `b / sqrt(log log b)` looks dramatic, but
at b = 256 it evaluates to roughly 2^148 — worse than the 2^128 that generic
square-root attacks already cost. The claim only becomes an improvement at key
lengths no deployed system approaches. Do the arithmetic in code, not in prose.

## 4. Sorting a cryptanalysis or capability claim

Most "AI broke X" posts collapse the following five categories into one. They
are not interchangeable, and naming the category is the deliverable.

| Category | What it means | Is it a security event? |
|---|---|---|
| Implementation bug | Wrong operator, buffer error, skipped round in reference code | No — a bug in one implementation, however embarrassing |
| Reduced-round attack | Attack on r of R rounds | No — the deployed cipher uses all R |
| Benchmark / challenge instance | Deliberately weakened or shortened public parameters | No — but the most objectively checkable claim in the batch |
| Retired or never-deployed scheme | Lost a competition, withdrawn, academic only | No — optimizing the kill is not breaking a live system |
| Full-parameter break of a deployed scheme | The actual thing | Yes |

Related rules:

- **"No known attacks" is a statement about attacker throughput, not about
  hardness.** When automated search makes cryptanalysis cheap, the absence of
  published attacks stops being evidence. Discount the security of any young
  design accordingly.
- **A security proof is evidence about a model, not about the construction.**
  Proof-backed, years-reviewed schemes are exactly the ones automated search
  finds gaps in, because the gap sits between the proof's model and the code.
- **Build-from-a-dead-scheme is a genre.** Results that improve on an attack
  which already caused a withdrawal are capability demonstrations; report them
  as such rather than as fresh breaks.
- **An inaccessible model makes the claim a claim about the lab.** If the model
  has no card, no API, and access by email, the result cannot be a tool for the
  reader. Say that once, plainly.

## 5. Freshness and the summarizer trap

For artifacts younger than a week:

- Go to the object, not the summary. Repos, preprints and commit logs are
  authoritative; search indexes lag by days and will return a confident
  negative that reads exactly like a debunk.
- Date the artifact from its commit or submission timestamp, not from the post
  that surfaced it. Posters round, misremember, and say "published hours ago"
  about things published weeks ago.
- When a post is correcting a summarizer's denial, the useful move is the
  primary link plus the date. The correction itself is a small lesson about
  summarizers, not the substance of the story.

## 6. Implications-brief skeleton

When the ask is "what are the implications" rather than "is it true", this
shape front-loads the answer and survives skimming:

1. **Verdict, two or three sentences.** What the thing is, and the one number or
   fact that decides how much it matters.
2. **What it actually is.** Decode the post: who published, what the artifact
   is, what triggered it. Correct the framing if the post's framing is off.
3. **The parts the post underplays.** The omitted caveat, the unverified
   premise, the constants, the dead target. This block is the value-add; a
   post that is accurate still usually omits the load-bearing caveat.
4. **Consequences, by category.** Separate policy/compliance, technical and
   market consequences — they have different clocks and different audiences.
   Attach the concrete deadline, standard, or dependency to each.
5. **Who gains, who loses.** Named winners, named absentees. Absences are
   informative: a coalition that omits the layer that must actually implement
   the change is saying something about scope.
6. **What would change the picture.** The specific replication, review verdict,
   parameter change, or filing that would move this from interesting to
   actionable.
7. **Bottom line.** What to do today, usually "nothing, but watch X" — stated
   without hedging to soften it.

Keep the numbers. A reader who remembers "2^148 versus 2^128" has the whole
argument; a reader who remembers "significant but not practical" has nothing.

## 7. Pitfalls

- **Repeating the release's framing as fact.** "Breaks encryption" in your
  first line, caveats in paragraph six, is the failure mode regardless of how
  many caveats follow.
- **Letting a Lean badge stand in for the premise.** Formal verification is
  orthogonal to whether the assumptions are true.
- **Comparing an asymptotic bound to a concrete attack without evaluating at
  the deployed size.** This produces confident nonsense in both directions.
- **Treating a challenge-instance result as a break of the underlying standard.**
  Challenge parameters exist to measure margins; solving them measures the
  solver.
- **Ignoring who is absent from a joint statement.** A coalition of AI labs and
  cloud providers that excludes the hardware vendors has not committed the
  hardware layer to anything.
- **Ending on vibes.** If the post is unfalsifiable ("we were briefed, we can't
  say more"), label it unfalsifiable and give the falsifier rather than
  adjudicating it.
