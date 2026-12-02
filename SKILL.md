---
name: resource-digest
description: Turn video/podcast transcripts into verified resource digests.
version: 0.1.0
author: SAGA3K, Hermes Agent
license: MIT
compatibility: "Needs network (keyless public APIs), Python 3.9+, and ffmpeg/yt-dlp/whisper for transcript ingest; no API keys required."
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [video, podcast, youtube, bilibili, entity-extraction, entity-verification, digest, research]
    related_skills: [youtube-content, rss-feeds, fact-checking, content-verification]
---

# Resource Digest Skill

Turn a video's or a podcast episode's transcript into a digest of the resources mentioned in it — artists, works, venues, books, films, artworks — each checked to exist and resolved to the right thing, so the viewer keeps watching instead of pausing to take notes. Transcription is the easy part; this skill spends its effort on entity verification and disambiguation. It does not summarize the video's argument.

## When to Use

- "Make me a list / digest of what's mentioned in this video" — documentaries, interview clips, book-tube reading lists, film recs, gallery tours, on YouTube or Bilibili
- Immersive watching companion: user wants to explore references later without pausing mid-video
- Same flow across domains — books, music, film, art, venues/events; pick the resolver per `references/resolvers.md`
- **Multi-video monolith:** merge items across videos by canonical name after ASR normalization; each entry carries one timestamp pill per video (first mention), a cross-video count (appears in N of M docs = higher priority), and one shared Verification Memo for the whole set.
- **Podcast episodes** → the same digest; one group per episode or one monolith per show. `rss-feeds` discovers the feed; the show's transcript page or the feed's `<podcast:transcript>` tag provides the text; an episode's YouTube re-upload takes the YouTube path when it exists.

Don't use for:

- Summarizing what a video argues → load `youtube-content` (Hermes) — any summarizer does this
- Verifying a written report's claims end-to-end → load `fact-checking` (Hermes)
- Link-liveness checks on a finished document → load `content-verification` (Hermes)

## Prerequisites

- **Paths & tools are portable.** Every path here (`scripts/…`, `templates/…`, `references/…`) is relative to the folder holding this `SKILL.md` — resolve it against that folder (Hermes substitutes `{baseDir}`; Claude Code substitutes `${CLAUDE_SKILL_DIR}`). Tool names in backticks are Hermes's (`web_search`, `web_extract`, `terminal`); in any other agent substitute the equivalent (web search, page fetch, shell).
- **Companion skills are conveniences, not requirements.** `youtube-content`, `rss-feeds`, `fact-checking`, `content-verification`, `interactive-data-review`, `bilibili-download`, `media-download` are Hermes skills. Every stage below also names the underlying command, so the flow runs unchanged in Claude Code, Codex, or any agent with shell + web access.
- **Transcript** — timestamps when the source has them. YouTube → load `youtube-content` (Hermes), else yt-dlp auto-subs: `yt-dlp --write-auto-subs --skip-download --sub-langs "en.*" <url>` (VTT keeps timestamps). Podcast → `rss-feeds` (Hermes) or fetch the show's RSS URL directly, then the show's transcript page or the feed's `<podcast:transcript>` VTT/SRT; audio-only → extract audio (ffmpeg (Hermes: `media-download`)) and transcribe with `whisper` (warn the user first). Timestamped source: every extracted item must carry a timestamp. Timecode-less podcast transcript: items carry **no** timestamp pill and cite the episode — a timestampless item cannot be re-checked later, so never invent one.
- **Bilibili** — no credentials required: the default is public audio + local `whisper`, so the skill never handles a cookie. Direct connection only (through a proxy it returns 403) and `Referer: https://www.bilibili.com/` on every request (else 412), both already baked into the commands in Stage 1. An optional faster route using a cookie the user volunteers is documented there with its risk rules — never part of the default flow.
- **Network.** All default resolver endpoints are keyless. Several are blocked without a proxy: export `https_proxy`/`http_proxy` before running `scripts/resolve.py` when Wikidata/OpenLibrary/Wikipedia time out. MusicBrainz and the Met respond direct.
- **Optional keys, not required:** `TMDB_API_KEY` (film posters/years), `DISCOGS_TOKEN` (discography depth).

## How to Run

```bash
python scripts/resolve.py "Goldie" --type artist
python scripts/resolve.py "The Great Gatsby" --type book --json
```

`--type` ∈ `auto|book|artist|film|art|venue`; `auto` = Wikidata only, the fast disambiguation pass. Exit code 2 = zero candidates found (treat as an existence-check failure, not an empty result).

## Procedure

### Stage 1 — Ingest

1. Get the transcript.
   - **YouTube** → timestamps intact: Hermes `youtube-content`, else `yt-dlp --write-auto-subs --skip-download --sub-langs "en.*" <url>` (auto-subs VTT carries timestamps). Resolve bare `youtu.be` links first.
   - **Podcast** → discover the feed from the show/episode URL: Hermes `rss-feeds`' `feed.py read <url>` (bounds with `--limit`/`--since`); any other agent — fetch the site's RSS link with curl and parse the XML. Then in preference order: (a) a `<podcast:transcript>` tag in the raw feed (VTT/SRT); (b) the show's published transcript page (e.g. `/transcript/<ep>`) fetched with **curl + content-div parse — `web_extract`'s readability layer often truncates transcript pages to a few KB**; (c) the episode's YouTube re-upload, which restores timestamps; (d) last resort: download the enclosure (ffmpeg (Hermes: `media-download`)) and ASR with `whisper` — tell the user it is minutes-to-hours of local compute.
   - **Local file** → extract audio (ffmpeg (Hermes: `media-download`)) and transcribe with `whisper`.
   - **Bilibili** → default path never asks for credentials (self-contained; the companion `bilibili-download` skill has the full cookbook if installed):
     - *Default (cookie-free)*: `yt-dlp --add-header "Referer: https://www.bilibili.com/" --add-header "Origin: https://www.bilibili.com" -x --audio-format mp3` — audio streams need no login — then whisper, the local-file rung above, whose segments give `[MM:SS]`. Costs a one-time model install plus minutes of local compute per video: warn the user before starting; Chinese ASR garbles feed the normal ASR-correction workflow.
     - *Optional speed-up — only if the user volunteers their own cookie, never requested by default:* official AI 字幕 carry real timestamps and no compute, but Bilibili returns them only to a logged-in session. Recipe: `cid` (plus duration, 分P count) from `https://api.bilibili.com/x/web-interface/view?bvid=…`, then `curl -b cookies.txt -H "Referer: https://www.bilibili.com/video/BV…/" "https://api.bilibili.com/x/player/v2?bvid=…&cid=…"` → `data.subtitle.subtitles[0].subtitle_url` (prepend `https:` when it starts with `//`) → JSON `body[]` with `from`/`to` in seconds. Logged out you get `subtitles: []` (often plus `need_login_subtitle: true`) — cookie missing, not "no subtitle". Export via a "Get cookies.txt" browser extension; `yt-dlp --cookies-from-browser` fails on Windows (DPAPI, yt-dlp#10927), don't retry it. Account-risk rules when using one: single thread, 8–10s spacing, read-only `player/v2` calls; on `-352/-412/-799` stop the whole task, those are risk-control signals and never retried.
     - 分P (anthology) videos: each part is its own group, like the multi-video monolith.
   **串轨 gate (cookie path only — run before extraction):** AI subtitles are often attached to the *wrong video*; a Top100 sample measured only 24 clean vs 47 contaminated (other UP主s' narration, `♪` noise, empty arrays). Three checks, all required: (1) last subtitle `from` ≤ the duration from `view`; (2) bidirectional word check — hits this video's topic words and contains no foreign markers; (3) read the first 5–8 entries by hand, because automated scoring fails in both directions. Failed gate → fall back to the default audio/whisper path, and archive the contaminated result: the mismatch rate is itself a finding.
   **Done when:** transcript is saved; `[MM:SS]` markers intact when the source has timecodes, and explicitly recorded as unavailable when it doesn't — never synthesize them.

### Stage 2 — Extract

2. Walk the transcript and pull every explorable mention as an item: `{raw span, timestamp, type, context clues}`, where type ∈ `book|artist|work|film|venue|event|figure|artwork`, and context clues = year, collaborator, co-mentioned entities, the speaker's exact wording.
   **Done when:** every item points at a timestamp when the source has timecodes (otherwise its source note says so), and duplicate mentions are merged (keep all timestamps on the merged item).

### Stage 3 — Resolve & Verify (the hard part)

3. Run `resolve.py` per item. Two checks, never merged:
   - **Existence** — does any source confirm this thing exists at all?
   - **Identity** — is it the one the speaker meant? Require ≥2 independent attributes to match (year + collaborator, type + country + period, etc.). Name matches but attributes don't = not this one; re-run the query with a context clue.
4. Assign exactly one state per item:
   - `verified` — existence + identity confirmed, ≥2 attributes matched, canonical URL recorded
   - `probable` — exists, identity likely, only 1 attribute matched
   - `ambiguous` — same-name candidates survive; DO NOT pick. Queue as a pick-list for the user (Hermes: the `interactive-data-review` UI; anywhere else: a markdown candidates list)
   - `rejected` — the mention doesn't resolve (misattribution, garbled name, non-existent work)
   Record what was NOT checked (e.g. "existence checked via Wikidata; discography not audited").
   **Done when:** every item has one state and one canonical URL or an explicit rejection reason, with zero items silently defaulted.

   **Resolution fallback ladder** (when `resolve.py` returns ERRx2/429, or only homonyms): (1) cooldown ~60s, re-pace at 2.5–3s per query; (2) `web_search` with **attribute-first queries** — search the *described thing* (people, places, labels named alongside it), never the corrupted transcription: Blue Note → `Hoxton Square Metalheadz Sunday Sessions`; IBA → `Noise Factory label`; Brocky → `Eastman Kool FM`; (3) `web_extract` the primary source you found; (4) Discogs keyless endpoints settle ASR spellings — `/artists/{id}` returns `realname` + `namevariations` (turned "Dillinger / from Carl" into Dillinja: Karl Francis, variation "Dilinger"), `/labels/{id}` + `/releases` checks genre for same-name distractors. **Persist every probe's result to disk immediately** — stdout-only probes lose their URLs and you will have to re-search.

   **State edge cases:** a same-name candidate that exists but is the wrong genre/era = `ambiguous` (it is a distractor for future readers, not a verification); identity matches but an archived date conflicts with the video → `verified` with the conflict kept unadjudicated (never silently pick a year); a spoken name that resolves to an entity already in the digest → merge into it, carrying every video's timestamps (cross-video count is a priority signal).

### Stage 4 — Deliver

5. Write the digest from `templates/digest.md`. Section order is fixed: concise title → **core list** (one flat timestamp-ordered list, domain shown per entry's type line — books/films/art/music, no domain sub-sections) → side notes → verification memo → Sources. Venues/cities are not a standalone digest category: they embed as narrative entries inside whichever digest narrates them (a club in a music doc, a cinema in a filmmaker profile), with a matching filter chip. Never put census, method, or task-memo material above the core list. Each entry: timestamp jump link when the source has timecodes (YouTube `&t=`, Bilibili `?p=1&t=` in seconds; podcast entries carry no pills and cite the episode instead), ≥2 matched attributes as identity evidence, canonical link as footnote, cover — and **no verification text of any kind in the core list**: no status badges, no correction/conflict notes. `verified` is silent (the memo's census carries the states); corrections, conflicts and homonym exclusions go in the Verification Memo. Only an `ambiguous` item may flag itself, rendered as a candidates list, because that one requires reader action. If it lands in an Obsidian vault, follow that convention — `[^N]` footnotes plus a `## Sources` section, never bare `[1]`; bilingual 中文 (English) headings.
   **Done when:** every footnote has a `## Sources` definition whose URL was fetched during this session, ambiguous items are visibly flagged, and the state census (below) sums to the extracted-item count.

## Quick Reference

| Task | Command / tool |
|---|---|
| Disambiguate a name, any type | `python scripts/resolve.py "NAME" --type auto` |
| Book: title, author, year, ISBN, cover | `... --type book` |
| Artist: alias, country, life span | `... --type artist` (Wikidata + MusicBrainz + Discogs) |
| Music track / release | `... --type track` (Wikidata + Discogs) |
| Film / venue / event / figure | `... --type film` / `... --type venue` |
| Artwork (Met collection) | `... --type art` |
| Transcript from YouTube | `youtube-content` (Hermes), else yt-dlp auto-subs |
| Podcast feed → episode text | `rss-feeds` (Hermes) or curl the feed; then transcript page / `<podcast:transcript>` tag |
| Transcript from local video | ffmpeg audio extraction + `whisper` |
| Bilibili video → transcript | yt-dlp audio → `whisper` (default, no login); AI 字幕 + cookie only as opt-in |
| Ambiguous-entity pick-list UI | `interactive-data-review` (Hermes), else a markdown candidate list |
| Link identity check | `content-verification` (Hermes), else re-fetch each URL |

## Pitfalls

- **Transcript ≠ fact.** Narrators and interviewees misattribute constantly. Stage 3 verifies the *entity*, not the video's claim about it; when a claim itself matters, hand it to `fact-checking` (Hermes).
- **Homonyms are the default outcome.** Wikidata returns "Time Bandits" as a band, a 1981 film, a TV series and a novel. Same-name candidates are a Stage-3 result to surface, never a coin flip.
- **Name variants.** 中文/English titles, DJ aliases, translated names: record the exact variant searched so the digest can say why something resolved. The script queries Wikidata in `zh` automatically for CJK names.
- **Bilibili ≠ YouTube.** Referer is mandatory (412 without it), the connection must be direct (proxy → 403). The default path never touches credentials; the optional AI-subtitle path needs a cookie the *user* must volunteer, arrives 串轨'd (wrong video) about half the time, and exposes that account to risk-control — gate it as in Stage 1 and never make it a requirement. 弹幕 (danmaku) is viewer chat, never a transcript: viewers repeat the narration and add their own reactions, which cannot be told apart.
- **Endpoint drift.** Met search is `v1.1` (v1 retired 2026-10-01). Google Books returns 429 from shared/datacenter IPs — OpenLibrary is the book source of record. MusicBrainz requires a real User-Agent and ≤1 req/s; the script sets both, don't parallelize it. Discogs is keyless but anonymous rate-limited (~15 req/min) with a real UA — pace it. Genius has no usable public API (direct fetch = Cloudflare 403) — verify music credits through `web_search site:genius.com {entity}` instead.
- **Phrasing convention (Chinese copy).** Keep the original term and put the Chinese translation next to it — `Drum & Bass (鼓打贝斯)` — whenever a translation is offered; add no gloss at all for names you don't intend to translate (artist stage names, labels, venues). Never render a term as a bare Chinese translation without the original.
- **Covers are CDN URLs.** `covers.openlibrary.org` 302-redirects to the image; a missing cover still returns HTTP 200 with a 1×1 gif — check byte size, not just the status code.
- **Session cache (Hermes).** A freshly created skill won't appear in `skills_list` until a new session.

## Verification

- Every digest entry has ≥1 canonical URL actually fetched during the session (not recalled from memory) plus a timestamp into the source when it has timecodes.
- State census printed at the end: `verified / probable / ambiguous / rejected` counts sum to the extracted-item count; `ambiguous > 0` means a pick-list was delivered rather than silently resolved.
- Spot-check that the disambiguation layer runs: `resolve.py` on three entities returns same-name candidates for at least one.
