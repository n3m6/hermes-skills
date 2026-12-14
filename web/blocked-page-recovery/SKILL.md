---
name: blocked-page-recovery
description: "Use when a fetch fails: 403/429, paywall, WAF, bot wall."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Archives, Wayback, Paywall, WAF, Fallback]
    related_skills: [grounded-citations]
---

# Blocked-Page Recovery

When a page won't fetch — 403/429, Cloudflare "Just a moment...", a paywall,
or a bot-detection interstitial — don't give up and don't loop on the same
URL. Third-party services often hold a **copy** of the page. Work down this
ladder, cheapest first.

## The ladder

```
1. Wayback Machine  — archive.org "available" API  (snapshot + timestamp)
2. archive.today    — domain rotation: archive.ph → .md → .li → .is
3. Jina Reader      — only if JINA_API_KEY is set  (live server-side render)
4. API-first pivot  — look for /api/, /graphql, .json, or RSS on the same host
5. Real browser     — browser tool as the last, most expensive resort
```

Run it in one shot with the bundled script:

```bash
python3 scripts/recover_page.py "https://example.com/blocked-article" --json
```

The script tries each route in order, validates every body (see "Fake
successes" below), and prints the first genuine hit with its provenance.

## Provenance discipline (non-negotiable)

Every recovered copy carries a provenance you MUST preserve when citing:

| Route | Provenance | How to cite |
|-------|-----------|-------------|
| Wayback / archive.today | `snapshot` | Cite WITH the snapshot date: "as archived 2026-08-06". Never present a snapshot as the live page — it may be stale. |
| Jina Reader | `live` | Server-side re-render of the live page; cite normally. |
| Live fetch / browser | `live` | Cite normally. |

If the user needs *current* data (prices, availability, breaking news), a
snapshot is context, not an answer — say so explicitly and note its age.

## Manual routes

### 1. Wayback Machine (best provenance, try first)

```bash
# Discovery: returns closest snapshot URL + timestamp as JSON
curl -sL "https://archive.org/wayback/available?url={URL}"
# Then fetch archived_snapshots.closest.url
```

For enumerating many snapshots (or recovering deleted pages), the CDX index:

```bash
curl -sL "https://web.archive.org/cdx/search/cdx?url={URL}&output=json&limit=10"
```

CDX intermittently returns 503 under load — if it does, fall back to the
`available` API; don't retry-hammer it.

Works for: any publicly crawled URL. Fails for: robots-blocked sites,
never-crawled URLs, JS-only SPAs (snapshots don't render).

### 2. archive.today (paywalls, deleted content)

User-submitted archives — often has paywalled news articles Wayback lacks.
Rate-limits aggressively (429) and rotates domains, so iterate:

```bash
for d in archive.ph archive.md archive.li archive.is; do
  curl -sL --max-time 20 "https://$d/newest/{URL}" -o ~/.hermes/cache/scratch/page.html \
    -w "%{http_code}" && break
done
```

**Validate the body, not the status code** — a 429 still ships several KB of
rate-limit HTML that looks like a success to a size check alone.

### 3. Jina Reader (requires JINA_API_KEY)

`r.jina.ai` re-renders the live page in a real browser server-side and
returns markdown. Anonymous access is dead (401 → Turnstile); a key is
required:

```bash
curl -s -H "Authorization: Bearer $JINA_API_KEY" "https://r.jina.ai/{URL}"
```

Handles JS SPAs that archives can't. Skip this route entirely when the env
var is unset.

### 4. API-first pivot

WAFs protect the HTML surface far more aggressively than the data endpoints
behind it. After 2-3 blocked attempts on a site, stop fighting the HTML and
look for:

- `/api/...`, `/graphql`, or `.json` variants of the page URL
- An RSS/Atom feed (`/feed`, `/rss`, `<link rel="alternate">` in any copy
  you did recover)
- A sitemap (`/sitemap.xml`) revealing canonical URLs that may not be gated
- **A community mirror API** when a site blocks both curl and the browser by IP.
  Reddit is the common case: `arctic-shift.photon-reddit.com/api` (Pushshift-style
  open JSON; `api.pullpush.io` is the rate-limited second try). Third-party
  read-only frontends (redlib/teddit) are usually bot-gated or dead. The full
  mining recipe — resumable sweep scripts plus the endpoint reference — is the
  `reddit-mining` skill.
  A single thread takes two calls, and neither touches the HTML page:

  ```
  GET /api/posts/ids?ids=<post-id>            # full selftext, score, created_utc
  GET /api/comments/tree?link_id=<post-id>&limit=100
  ```

  Take the id from the permalink (`/comments/<id>/<slug>/`). Reddit gates by IP, so
  a browser on the same host can land on the same "blocked by network security"
  page — try the mirror before paying the browser cost, and if the browser is also
  refused, do not ladder further; the mirror is the working route.

### 5. Browser-solved challenge → cookie handoff (bulk fetch)

Some bot walls (friendly-captcha/Anubis `_fs_ch_*`, Cloudflare JS challenges) cannot
be beaten by headers, but *do* pass in a real browser. Pay the browser cost once,
then move the whole corpus fetch back to the terminal:

1. Open one page on the host in the browser and confirm the real content renders.
2. Export the session cookies: `cdp('Network.getAllCookies')['cookies']`, keep the
   host's entries, join them as `name=value; ...`.
3. Reuse that Cookie header from curl/urllib against the site's API
   (`/api.php?action=parse&prop=wikitext`, `/api/...`) and batch all pages locally.

Notes:

- Challenge cookies are short-lived and bound to the browser's UA/IP — do the batch
  immediately after the handoff, not an hour later.
- MediaWiki `list=allpages` returns at most 500 titles per call. Use `apcontinue` or
  targeted `list=search`; the first response is not the whole wiki.
- Validate the body, not the status: a challenge page is HTTP 200. Grep for the
  expected content before trusting a batch.

## Vendor hosts that block curl

Known-first-attempt routes, so no call is spent rediscovering them:

- **arXiv** — native HTML exists only for papers posted **Dec 2023 or later**
  (`arxiv.org/abs/<id>` renders the abstract, `arxiv.org/html/<id>` the body). Older
  papers render PDF only: use `https://ar5iv.labs.arxiv.org/html/<id>` instead.
  Metadata (title, authors, date, abstract, version) is at
  `export.arxiv.org/api/query?id_list=<id>` — use it to verify an id before fetching
  the page.
- **Paradox wikis** (`stellaris.paradoxwikis.com`, `vic3.paradoxwikis.com`,
  `hoi4.paradoxwikis.com`, ...) — a JS challenge (`_fs_ch_*`, page title
  `Client Challenge`, ~3 KB body) answers curl with HTTP 200 + an interstitial, and the
  `api.php` is behind the same wall. For a handful of pages (a system teardown needs five
  to ten), just `browser_exec` each URL and dump `document.body.innerText` to a file —
  one call per page, no cookie plumbing. Use the cookie handoff above only when the batch
  is large enough that per-page browser navigation is the bottleneck.
- **Paradox forum** (`forum.paradoxplaza.com`) — same challenge family, but the
  interstitial is an **image CAPTCHA**, so the browser does not clear it unattended and
  the cookie handoff cannot be obtained. Do not ladder. Every dev diary is mirrored to
  Steam News, and that mirror carries the full body and a citable URL:

  ```bash
  # one page, newest first — the API returns at most 300 items per call
  curl -s "https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=529340&count=300&maxlength=0&format=json"
  # next page: enddate = oldest item's date - 1; dedupe pages by gid
  curl -s "...&count=300&enddate=<unix-ts>"
  # or one post by date
  curl -s "https://store.steampowered.com/news/posts/?appids=529340&enddate=<unix-ts>&feed=steam_community_announcements"
  ```

  `count=500` does not widen the page — it still returns 300; loop `enddate` to reach launch.
  The feed also carries third-party press under the same titles, so filter official posts by
  author and body length. Threads older than the feed window exist only on the forum: one Wayback `available`
  lookup, then fetch the `id_` raw snapshot. Provenance is `snapshot` — name the date.
  Corpus-building details: the `product-teardown` skill's
  `shipped-game-system-research` reference.
- **openai.com** — 403s curl outright, including the docs pages. A browser route is
  the only one; don't spend attempts on curl variants.
- **Google Docs / Drive** — not a wall but the same trap: the `/edit` HTML is a JS
  shell. Export instead (`export?format=txt`, or the `google_api.py` drive download
  path) and never try to scrape the rendered page.
- **LinkedIn** — `/in/<slug>` guest URLs redirect to `/authwall`; curl gets 999 and
  anonymous reader proxies 403. Make one Wayback attempt and then stop laddering:
  what survives is the **search-index card** (headline/location/connection count via
  the search backend) plus public post URLs, whose activity IDs decode to post dates.
  Full recipe, and what to ask a logged-in user to screenshot instead, is in the
  `account-legitimacy-vetting` skill.

## Fake successes — routes that LIE

These return HTTP 200 with a plausible body that is NOT the page. The script
rejects them automatically; reject them manually too:

- **Google Cache is dead** (since mid-2024). `webcache.googleusercontent.com`
  returns 200 + tens of KB, but it's a Google Search interstitial with a JS
  redirect, not a cache. Never use it.
- **AMP caches** (`*.cdn.ampproject.org`) mostly return a ~300-byte
  `<title>Redirecting</title>` meta-refresh stub pointing back at the
  original (blocked) URL. Treating that as success creates a fetch loop.
- **Rate-limit bodies**: archive.today 429 pages are multi-KB HTML. Check for
  the target's actual content (title words, expected strings), not just size.
- **Client-rendered article shells**: HTTP 200, hundreds of KB, browser UA accepted —
  but the body is injected by JS, so stripping tags yields nav, related links and
  footer only. Tell-tale: JSON-LD carries headline/author/date but no `articleBody`,
  and no expected phrase from the article appears anywhere in the HTML. This is a
  render wall, not a block: one `browser_exec` navigation plus
  `document.querySelector('article,main').innerText` returns the full text. Do not
  spend more curl attempts on it.

Detection heuristics the script applies: body under a per-route byte floor;
meta-refresh/JS-redirect stubs whose target is the original host; interstitial
titles ("Just a moment", "Redirecting", "Google Search", "Attention Required").

## Proxy relays: don't

Generic "web proxy" relays are man-in-the-middle by construction. Never send
cookies or Authorization headers through one, and don't use them for anything
the user will rely on — provenance is unverifiable. Prefer archives, which at
least timestamp their copies.
