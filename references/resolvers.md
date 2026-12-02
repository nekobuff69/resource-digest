# Resolvers — verified keyless endpoints

All endpoints below were tested live on 2026-11-05 (Discogs re-tested 2026-11-06: keyless, works direct). Status column says whether a proxy was needed (GFW). Re-verify before trusting after a long gap — APIs drift (the Met retired v1 on 2026-10-01).

## Layer 0 — Disambiguation (use for EVERY entity, all domains)

**Wikidata `wbsearchentities`** — returns same-name candidates with a one-line description. This description IS the disambiguator: "British DJ and producer" vs "family name" vs "Golden Retriever".

```
https://www.wikidata.org/w/api.php?action=wbsearchentities&search={name}&language=en&format=json&limit=N
```

- CJK input → set `language=zh` (the script does this automatically).
- Candidate URL: `https://www.wikidata.org/wiki/{id}`
- Proxy needed: **yes**

Homonym demo: `search=Time+Bandits` returns a new-wave band, the 1981 Terry Gilliam film, an American TV series and a novel. If the speaker said "Time Bandits" with no year, that item is `ambiguous` until a second attribute arrives.

## Layer 1 — Domain sources

| Domain | Endpoint | Returns | Gotchas | Proxy |
|---|---|---|---|---|
| Books | `https://openlibrary.org/search.json?q={q}&limit=N&fields=title,author_name,first_publish_year,isbn,cover_i,key` | title, authors, first publish year, ISBNs, cover id, work key | Book source of record. Google Books 429s readily from shared/datacenter IPs — do not use as primary | yes |
| Book cover | `https://covers.openlibrary.org/b/id/{cover_i}-M.jpg` (or `/b/isbn/{isbn}-M.jpg`) | image/jpeg | 302 → 200 after `-L`; missing cover = HTTP 200 with a 1×1 gif, so check `size_download` | yes |
| Music artists | `https://musicbrainz.org/ws/2/artist?query={q}&fmt=json&limit=N` | name, disambiguation note, type (Person/Group), country, life-span | Requires a real `User-Agent`; ≤1 req/s — never parallelize. Canonical: `https://musicbrainz.org/artist/{id}` | no |
| Music artists & releases (Discogs) | `https://api.discogs.com/database/search?q={q}&type=artist\|release\|label&per_page=N`; profiles: `/artists/{id}`, `/labels/{id}` + `/labels/{id}/releases` | artist id; release year/label/catno/country; **profile `realname`/`namevariations`**; label genre/profile | Keyless, real `User-Agent`, ~15 req/min anonymous — pace it. Profiles settle ASR spellings (*Silver Blade* = Dillinja/John B, 1996; "Karl/Dilinger" → Dillinja); label profiles expose same-name wrong-genre distractors. Canonical: `https://www.discogs.com{uri}` | no |
| Music credits cross-check (Genius) | no API — `web_search("site:genius.com {entity}")`, then `web_extract` the hit | song/album credits, lyric mentions | Direct fetch = Cloudflare 403; always go through the search backend | yes |
| Art / museum objects | search: `https://collectionapi.metmuseum.org/public/collection/v1.1/search?title=true&q={q}` → detail: `https://collectionapi.metmuseum.org/public/collection/v1/objects/{id}` | objectIDs, then title, artist, date, objectURL, image URL | **v1.1 only** — the v1 search route was retired 2026-10-01 | no |
| Film / venue / event / figure | `https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={q}&format=json&srlimit=N&srprop=snippet` | page title + HTML snippet (strip tags) | Snippets are search-engine context, not verified identity — pair with Layer 0 | yes |

## Optional, key-gated (document in Prerequisites, degrade gracefully)

| Domain | Endpoint | Key |
|---|---|---|
| Film posters, years, ratings | `https://api.themoviedb.org/3/search/movie?api_key={TMDB_API_KEY}&query={q}` | `TMDB_API_KEY` |
| Discographies, label/edition detail | `https://api.discogs.com/database/search?q={q}&token={DISCOGS_TOKEN}` | `DISCOGS_TOKEN` |

## Avoid

- **Google Books** `https://www.googleapis.com/books/v1/volumes` — 429 quota exceeded from shared/datacenter IPs (verified 2026-11-05).
- **IMDb** — no official API; scraping violates ToS.
- **Goodreads** — official API retired.

## Matching rule (the point of the whole layer)

Existence and identity are separate checks. A candidate appearing in Layer 0 or 1 proves existence only. Identity requires ≥2 independent attributes from the transcript's context clues to match the candidate's attributes (year, country, collaborator, type, period). One attribute = `probable`; zero surviving candidates after a context-clued re-query = `rejected`.
