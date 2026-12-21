---
name: library-release-assessment
description: "Assess a library's new major or beta before adopting."
version: 1.0.0
author: Hermes Agent (curator)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [library, dependency, release, beta, adoption, evaluation, migration, bundle-size, prerelease]
    related_skills: [spike, product-teardown, systematic-debugging, plan]
---

# Library Release Assessment

Deciding whether to adopt a new major version or prerelease of a library/framework. The deliverable is a verdict backed by probes you actually ran, with **the vendor's claims and your measurements kept in separate columns**. An assessment that paraphrases the announcement is worthless — the announcement is the hypothesis, not the evidence.

## When to use

- "Assess <library> v6 beta", "should we upgrade to <major>", "is this release worth adopting"
- A release-announcement link dropped with little or no question attached — that is an assessment request
- "What does this do and what problem does it solve" about a library or major version

Not this skill: comparing competing products/companies (`product-teardown`), validating an implementation idea in our own repo (`spike`), or executing a migration once the decision is made (`plan`).

## Spine

claim list → registry facts → limitations docs → probes → verdict

### 1. Resolve the source, extract the claim list

Short links (t.co, bit.ly) resolve through `web_extract` to the canonical post. Pull the headline claims out as a checklist — every bullet under "what's new", every quantified statement (downloads, size, "zero dependencies", "no breaking changes"). **The claim list is the test plan.** Any claim you don't probe gets reported as *their* claim, never as fact.

### 2. Registry facts before prose

Establish what is actually released: which dist-tag is stable, which is prerelease, when the latest prerelease landed, how many prereleases there were, dependency count, license. Never call something "the release" when the `latest` tag still points at the previous major. JS/npm commands: `references/js-package-probes.md`.

### 3. Read the docs that admit limits

Order: announcement → migration guide → FAQ → the page about tooling/static analysis/serialization. The highest-signal sentences are the hedges — "proposed, not yet shipped", "still in progress", "does not cover", "best-effort". No announcement contains them, and they are usually the adoption risk.

Also read the migration guide's section on behavior changes that **do not** surface as type errors or thrown errors. Those are the ones that pass CI and bite in production.

### 4. Probe, don't trust

Install the prerelease into a scratch dir, never the user's repo, and run the announcement's own examples first. If the headline example doesn't run, stop and report that before anything else.

Then probe the boundaries rather than the happy path:

- Removed/renamed API should throw — check that the error names the replacement.
- Invalid options should throw, and the message should be actionable.
- Rejection paths should leave state untouched (e.g. a guard returning early).
- Companion subpath packages ("tiny" builds) must run standalone, without dragging the main runtime in.

Run the migration codemod on a representative sample, then **execute the output**. A codemod that reports "1 file would change" can still emit code with different behavior; transform names are not a diff.

### 5. Exercise the tooling on both authoring styles

Companion CLIs, graph builders, and validators usually accept a **data-only subset**. Test one definition written in the new idiomatic style and one fully declarative. The boundary where the tool refuses — and its error code — is a headline finding, because it tells you which style is actually analyzable.

- Don't credit a companion app or editor's capability (which may do source-level analysis) to the OSS package you'd depend on. Test the package path separately.
- When a CLI has no subcommand `--help`, feed it an empty or partial input and read the validation error; error messages enumerate the schema faster than guessing it.

### 6. Measure the numbers that carry the decision

- **Size**: bundle a minimal real usage for the old and new major and compare gzipped output. Recipe in `references/js-package-probes.md`.
- **Stability**: read the newest prerelease's changelog for fresh breaking changes; count experimental vs public exports if the package reports it; check whether framework bindings are on the same version cadence as the core.
- Open-issue counts are weak evidence (low can mean mature or unloved) — report them as context, never as a stability verdict.

### 7. Report

- **One line of verdict first**, then evidence. The user reads the verdict to decide whether to read the rest.
- Separate the two problems: the general problem the category solves, and the specific failures of the previous major that this release targets. The migration guide read backwards is the list — every removal is an admission.
- Verified changes, then **where the pitch is weaker than reality**. The second half is why the report exists.
- Every number carries its method ("measured with esbuild on a minimal actor + machine: 12.0 → 27.3 kB gzip") or is labelled as the vendor's.
- Close with adopt-now / pilot / wait, and name the pilot scope (greenfield vs migration, server vs browser) plus one next-step offer.
- Telegram: bullets, no tables; include a short before/after snippet only when the API shift is the crux.
- When the user numbers the ask ("1. research what it does…"), deliver that stage completely and offer the next stage — don't dump a five-phase plan.

## Pitfalls

- **`gzip` of a dist entry file is not package size.** Entry files are often re-export stubs — a 100-byte stub sitting next to the real 27 kB bundle. Only a bundler run on a real usage gives an apples-to-apples number.
- **"No breaking changes planned" covers `@public` APIs only.** The newest prerelease can still ship a "breaking beta change" for a subpath package. Read the latest changelog, not the announcement.
- **Announcement numbers are marketing.** Download counts, "zero dependencies", and "half a kilobyte" get re-measured before they are repeated.
- **Beta docs drift between pages.** FAQ and migration guide can disagree on the same question (e.g. side-by-side installs). Quote the stricter/shipped rule and flag the conflict; don't average them.
- **Verify "docs ship in the package" claims** with `ls node_modules/<pkg>/docs` — when true it is a strong, checkable signal for agent-friendliness.
- **A new idiom can break the tooling that motivated the library.** If transitions/handlers became plain functions, check whether the graph/verification tools still see their edges; usually they don't, and a completeness flag says so.

## Reference

- `references/js-package-probes.md` — copy-paste npm registry, download, dist-inspection, bundle-size, CLI and codemod probes.
