# Paradox wiki and dev-diary extraction

## Wiki pages

- **The wall is total, and it answers 200.** Measured 2026-12-06: `stellaris.` and
  `vic3.paradoxwikis.com` return **HTTP 200 with exactly 3,038 bytes** for the article
  itself, for `api.php?action=parse&page=X&prop=wikitext&format=json`, and for
  `rest.php/v1/page/X`, with both curl and browser User-Agents. Body starts
  `<!DOCTYPE html><html lang="en"><head><meta http-equiv="Content-Security-Policy"`.
  So `http=200` is not success — check the byte count. There is no header or parameter that
  gets past it, so the curl hunt is pure waste; it was paid twice (vic3 11-29, five
  Stellaris pages 12-05).
- Official host only. Load it in a real browser and dump the text:
  `goto_url(url)` → `wait_for_load()` → `js("document.body.innerText")`, save one file
  per page in scratch.
- Read the page's own contents list first, then the sections it names. The intro
  paragraph omits the gates; the tables carry them.
- Version: each page's banner says "last verified for version X". That dates the page.
  The live patch is on the front page's latest-news block and in the dev-diary index's
  hotfix rows.

## Dev diary index

`https://<game>.paradoxwikis.com/Developer_diaries` lists No., Title, Description and Date,
grouped by expansion/patch. Pick four: the diary that introduced the system, the one for
its major rework, the newest patch-notes/changelog diary, and any AI/behaviour diary when
the system's weak point is AI. Index anchors point at `forum.paradoxplaza.com/threads/<id>`,
which is captcha-walled; use the Steam mirror below.

## Steam mirror

```
https://store.steampowered.com/news/posts/?appids=<appid>&enddate=<unix-ts>&feed=steam_community_announcements
```

Returns roughly a dozen posts ending at `enddate`; curl-friendly with a normal browser
User-Agent. Compute the timestamp for the diary date at 12:00 UTC:

```python
calendar.timegm(datetime.datetime.strptime("2026-08-20", "%Y-%m-%d")
                .replace(hour=12).timetuple())
```

Parse the blocks:

```python
for b in re.split(r'<div class="newsPostBlock', html_text)[1:]:
    m = re.search(r'class="posttitle"><a href="([^"]+)">(.*?)</a>', b, re.S)
    if not m:
        continue
    title = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
    body = b.split('<div class="body">', 1)[-1].split('<div style="clear:both">', 1)[0]
    body = re.sub(r"(?i)<br\s*/?>", "\n", body)
    body = html.unescape(re.sub(r"<[^>]+>", "", body))
```

The title anchor is an `steamstore-a.akamaihd.net/news/externalpost/...` redirect; it
resolves 200 and is citable. The forum thread is the canonical original when you want it.

App IDs used so far: Stellaris `281990`, Victoria 3 `529340`.

## Pitfalls

- A feed returns several diaries, not one. Match on the diary number or exact title;
  never take the first block.
- The same patch appears as both a preview changelog and a live patchnotes post. The
  patchnotes post is the shipped state; the preview is not.
- A search-engine description of the feed is not the body. Parse the block.
