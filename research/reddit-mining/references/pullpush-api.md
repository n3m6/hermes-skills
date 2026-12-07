# Pullpush API

Base: `https://api.pullpush.io`. No auth. Pushshift-shaped responses: `{"data": [...]}`.
Use it when Arctic Shift's full-text index times out, when a `link_id` comment call 422s,
or when you need score/comment-count ordering that Arctic Shift does not offer.

## Submission search

```
GET https://api.pullpush.io/reddit/search/submission/
  ?subreddit=Stellaris
  &q=diplomacy
  &size=100
  &sort=desc
  &sort_type=num_comments
  &after=1672531200&before=1704067200
```

- `q` — full-text. Relevance-loose: it returns patch notes and memes too, so filter
  titles locally with a topic regex before treating the result as a corpus.
- `size` — 100 per request is verified working; assume that is the cap.
- `sort_type` — `score`, `num_comments`, or `created_utc`.
- `after` / `before` — unix epoch (date strings also worked in practice).

Useful fields: `id, subreddit, title, selftext, score, num_comments, created_utc,
permalink, author, link_flair_text`.

## Comment search

```
GET https://api.pullpush.io/reddit/search/comment/
  ?link_id=<post-id>
  &size=100
  &sort=desc
  &sort_type=score
```

- `link_id` accepts the bare post id or `t3_<id>`.
- `sort_type=score` is the fastest way to get a thread's load-bearing comments; Arctic
  Shift has no score sort and would need a local sort after paging.
- Useful fields: `id, link_id, parent_id, score, body, author, depth, created_utc`.

## Pattern

1. Find thread ids with submission search sorted by `num_comments`.
2. Pull each thread's comments with comment search sorted by `score`.
3. Normalize both to the same field set the Arctic Shift code expects, so the rest of
   the pipeline does not care which mirror produced the record.
4. On `429`, back off exponentially and retry; on `422` from Arctic Shift for that id,
   keep Pullpush as the fallback rather than dropping the thread.
5. `502 Bad Gateway` from pullpush means the mirror is overloaded, not that the query is
   wrong — wait ~30 s and retry once, then stop sweeping and write up the records already
   cached (a 12-05 sweep burned four calls re-firing into 502s).
