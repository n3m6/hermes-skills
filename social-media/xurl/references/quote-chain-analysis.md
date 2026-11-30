# Reading and fact-checking a quote chain

## When to Use

Use when the user sends an x.com status link and asks what it means, what it quotes, or whether it is true. Also for "summarize this thread" when the thread is a quote chain rather than replies.

## 1. Walk the chain

- `GET https://api.fxtwitter.com/i/status/<ID>` returns public post JSON with no auth, no cookies, no app. The `/<handle>/status/<ID>` form works too.
- The `.tweet` object carries the author's own words (`text`), `created_at`, `author{name,screen_name,followers,description}`, `likes`/`views`/`quotes`, `media.all[].url`, and — the useful part — `quote{id,url,text,author,...}` with the quoted post embedded.
- Loop on `quote.id` until absent; dedupe IDs; cap at ~8 hops. A quote chain is not a reply thread: `replying_to` is a separate field and usually null here.
- `scripts/walk_quote_chain.py <url-or-id>` dumps every hop to JSON in one run. Append to a workspace file when the chain is long; do not hold it in your head.

## 2. Read the artifacts, not the paraphrase

- Media URLs: append `?name=orig` to `pbs.twimg.com` links for full resolution. In rumor threads the screenshot of a blog comment, abstract, or paper header IS the primary citation — download it and read it with vision.
- When a hop links a repo or paper, verify it before repeating "a proof was posted": `api.github.com/repos/<owner>/<repo>/contents/<path>`, the commit list for that path, and the raw README. Existence, commit date, and the author's own caveats are the evidence.
- Read the artifact's caveats into the answer ("no human has checked this", "does not settle X"). They usually contradict the chain's framing and are the most valuable line in the response.

## 3. Explain it newest → oldest

Per hop: who (followers, one-line credential), when, what they claim, rough engagement. Then:

- Lead with a one-paragraph verdict — this user wants the verdict first, then the chain that earns it.
- Name the terminal source and quote its hedges verbatim.
- Show where the hedge was dropped: "I've heard rumors, I don't know how much to credit this, details may be distorted" becoming "this would crack RSA" is the story, not a footnote.
- Separate what the artifact proves from what the chain says it proves. A real theorem about one problem does not establish the headline claim about another.
- Name and fix technical conflations explicitly: RSA is integer factorization; ECDSA is elliptic-curve discrete log; VP≠VNP is algebraic circuit complexity; "polynomial time" says nothing about constants at 2048 bits, so it is not "broken tomorrow". "Same math family" is a vibe, not a reduction.
- Close with a bottom line the user can act on, and offer the next artifact (paper abstract, repo, counterpart release).

## Pitfalls

- This path is read-only: no search, no posting, no engagement. For those, install `xurl` per SKILL.md and have the user complete OAuth outside the session.
- Metrics are fetch-time snapshots; report them as "as fetched", not as stable counts.
- `quote.text` is the quoted author's text; the quoting post's `text` does not include it. Print both rather than assuming nesting.
- A 4-hop chain often has 5+ posts because one hop quotes two things in sequence (an earlier post of the same author, then the original). Follow the `quote` field, not the visual indentation.