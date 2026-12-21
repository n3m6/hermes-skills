# Steam launch mechanics and the fest calendar

Fetched from Valve's own pages and schedule round-ups. **Dates go stale - re-check
Steamworks' Upcoming Events page before quoting any date**; Valve publishes roughly
six months at a time.

## The funnel, in the order it fires

1. **Coming Soon page** - the wishlist collector. Free to publish, no release date
   needed. Valve requires it live **>= 2 weeks before release**; submit for review
   ~7 business days ahead. There is no upper limit, so the cost of an early page is
   the wasted announcement spike, not a rule violation.
   Assets needed before it is public: 4 store capsules, **>=5 screenshots (1920x1080
   min, 16:9, gameplay only)**, a gameplay-first trailer, all 20 tag slots, a short
   description naming the genre and the hook, community hub with discussions on.
2. **Wishlists** - the only pre-launch metric that matters. Wishlist owners get
   emailed at launch and on discount, which is why the base compounds.
3. **Demo** - can be public permanently, independent of Next Fest. For some genres
   the demo converts well enough to justify building it early.
4. **Next Fest** - the biggest free boost available on Steam.
5. **Launch week** - conversion of the accumulated base plus the algorithm's
   response to launch-day velocity.
6. **Themed fests and seasonal sales** - the long tail.

## Next Fest (read before ever recommending it)

- **One participation per game, ever.** Take the LAST edition before the planned
  launch: Next Fest multiplies an existing base, it does not create one.
- Eligibility: unreleased (no previously-launched or re-launched title), not
  participated before, a **published public Coming Soon page**, and a **publicly
  playable demo live before the fest starts**. Releasing during the fest removes you.
- Registration closes **6-8 weeks** before the event. Developer Preview ~5 weeks
  ahead; Press Preview ~11 days ahead (the demo must be live by then). Registration
  can be cancelled before Press Preview.
- Editions run three times a year (February, June, October), but Valve cancelled
  the February 2027 edition to rework review and onboarding and said the format
  needs changing - confirm an edition exists, and its rules, before planning on it.
- **Early Access disqualifies you permanently** - EA is a release.

## Wishlist-to-purchase conversion (launch week, P25-P75)

- Strategy / 4X / Tactics: **15-25%** (engaged niche, long evaluation cycle)
- Simulation / Management: 14-22%
- Roguelike / roguelite: 12-22%
- Visual novel / story: 10-18%
- Action / platformer: 8-15%
- Horror / survival: 10-20%

Lifetime 20-40% for an indie launch; the all-genre launch-week median sits near 13%.

What moves the rate:

- **Source beats every other factor.** Organic Steam-discovery wishlists convert
  2-4x better than paid-campaign ones, so an ad-heavy launch underperforms its own
  wishlist count.
- **Bigger bases convert a larger share in launch week**, not a smaller one.
- Price point shifts absolute conversion (under ~$10 the absolute rate is higher).

## Reading the numbers

The store and review endpoints, the `purchase_type` split, the 30-day-vs-all-time
disagreement and the sales-proxy caveat are measurement mechanics, not launch
mechanics: they live in the `product-teardown` skill's `game-market-metrics`
reference. Cite every number with its source and
date-of-pull; review counts are a proxy, never units.

## When the store is flooded (the AI-slop era)

Snapshot taken Dec 2026 - re-pull before quoting, and name the tracker: SteamDB
counts games only, store-listing trackers include Early Access and demos, so their
monthly totals differ.
- Monthly releases rose from ~1.6k (Jan 2026) to ~6.1k (Nov 2026) on a store-listing
  tracker; ~53% of new pages carried a generative-AI disclosure; ~71% of a month's
  releases still had fewer than 10 reviews at 30 days, and ~7% reached 50 reviews at
  80%+ positive. "AI-disclosure growth" and "total release growth" are different
  series - do not let one stand in for the other.
- Next Fest is saturated too (~7.3k entrants in the Oct 2026 edition by one press
  count) and the Feb 2027 edition was cancelled outright. Never build a launch
  date on a fest whose format is in flux.

What this changes in the plan:
- Discovery is a trust problem, not a reach problem. The scarce goods are a trusted
  recommendation and proof of substance. Prefer, in order: an owned email list; a
  free browser-playable slice that travels as a link without Steam; 15-25
  hand-picked long-form creators (`strategy-genre-reach.md`); the genre's product
  subreddits and alt-history mod communities; then Steam as the conversion
  endpoint. Paid acquisition is a tax here, not a channel.
- Audit the live funnel before recommending anything. Fetch the public site HTML and
  check the capture form has a real action/backend (an `onsubmit="return false"`
  form, or a form with no `action`, discards every email); check the press address
  is real (a placeholder is a trust tell) and a press kit exists.
- Clear the title before the store page. Search Steam's storesearch endpoint and
  the App Store (`itunes.apple.com/search?term=...`; `lookup?id=...` returns the
  release date) for the exact title. A same-name same-genre listing - even a small
  free mobile game - splits search and can sink the mark; run a trademark clearance
  before commissioning a capsule.
- Sell "auditable", not "human-made". An agent-assisted build cannot claim "no AI"
  and the audience will disprove it; receipts are the signal: replay hashes, dated
  dev diaries, sourced data, a design register. The capsule is the one asset to buy
  from a human artist - an AI-made capsule is the slop tell.
- Design the demo for the link economy: 20-30 minutes, one scenario around the one
  novel mechanic, no install or account, ending in a shareable record. It is the
  asset creators play and communities can link to.

## Fest-ish calendar (as announced, through June 2027)

- Next Fest: Oct 19-26 2026 (past) - **Feb 22 - Mar 1 2027: CANCELLED** (Valve,
  30 Nov 2026, no replacement; registered games auto-deregistered) - **Jun 14-21
  2027: targeted** (Valve to confirm in early 2027; the pre-cancellation register
  date was Apr 25) - October 2027 TBA. A game released before June is ineligible
  for June; Early Access counts as a release.
- Seasonal sales: Winter Dec 17 2026 - Jan 4 2027 - Spring Mar 18-25 2027 - Summer
  Jun 24 - Jul 8 2027.
- Strategy-adjacent themed fest on the announced 2027 calendar: **Real-Time Strategy
  Fest, May 10-17 2027**. Valve rotates the themes year to year - do not assume
  "Strategy Fest" still exists.
- Off-Steam and genre-relevant: **TactiCon** (July, ~5 days, Hooded Horse + Firesquid
  co-host a Steam-based convention). Entry is publisher-driven, so it is an argument
  for the publisher route rather than a self-serve channel.
