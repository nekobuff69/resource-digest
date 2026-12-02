---
tags: [resource-digest, <topic>, <creator>]
link: <source URL>
created: <YYYY-MM-DD>
---

# <Concise title — the resource, not the video title> | <short qualifier>

<1 sentence: what the source is and what it yields.>

## Core List (timestamp-ordered)

<!-- One flat list, no domain sub-sections — domain lives on the entry's type line. -->
<!-- Entry shape (3 lines, straight to the point): -->

### 1. <Entity name>
**[MM:SS](<video URL&t=Ns>)** · <type book/film/art/music/venue/figure> · <≥2 matched attributes — the identity evidence> — <1-line hook: what the speaker said about it>
🔗 [canonical URL](<url>) [^N]
![<name>](<cover URL>)

<!-- CORE-LIST PURITY RULE: no status badges, no correction/conflict/method notes. -->
<!-- A verified entry is SILENT — the memo census already says verified. -->
<!-- Readers who only want the takeaway must never wade through process. -->
<!-- Only exception: ⏳ ambiguous — needs your pick (reader action required), -->
<!-- rendered as a candidates list instead of picking. All verification -->
<!-- detail — ASR corrections, source conflicts, homonym exclusions, what was -->
<!-- supplied vs stated — lives in the Verification Memo.                    -->

<!-- Domain cheat-sheet — attributes to match (≥2) and where covers come from. -->
<!-- Venue is NOT a standalone digest category: embed venue/city entries inside -->
<!-- film/music/book/art digests as narrative items (add a matching filter chip): -->
  book   | author · year · publisher/ISBN      | OpenLibrary covers / en-wiki Special:FilePath
  film   | director · year · cast              | Wikipedia / TMDB (if TMDB_API_KEY)
  art    | artist · date · collection          | Met v1.1 / museum APIs / Commons
  music  | artist · year · label               | MusicBrainz / Commons
  venue  | city · type · dates open            | Wikipedia
  figure | profession · place · life dates     | Wikidata / Commons portraits                    -->

---

## Side Notes

- **<passing mention>** [MM:SS](<url>) — <context; note link-not-verified if applicable>
- **From the description** (no timestamps, not in the transcript): <items + verification status>

## Verification Memo

- **Census:** verified <n> · probable <n> · ambiguous <n> · rejected <n> —— <N> links fetched this session, all HTTP 200
- **ASR corrections:** "<as spoken>" → <correct> (source: <primary source>)
- **Unresolved conflicts:** <item> — <source A value> vs <source B value>, both kept, neither adopted
- **Homonyms excluded:** <entity> (<distractor1> / <distractor2>)
- **Not checked:** <what was deliberately left out — versions/prices, rights claims, subjective opinions, description-only claims>

## Sources

[^1] <canonical URL> — fetched <YYYY-MM-DD>, identity confirmed on <attribute 1> + <attribute 2>
[^N] ...

<!-- Vault convention: [^N] + ## Sources definitions, never bare [1]. -->
<!-- Ordering rule: core list first, then side notes, then memos, then sources — -->
<!-- never put census/method/task-memo material above the core list.               -->
<!-- Podcast source: no timecodes → leave the timestamp field empty (no pills),     -->
<!-- cite the episode page; never synthesize timestamps.                           -->
<!-- Content-only rule (md and HTML alike): the deliverable never describes its    -->
<!-- own design direction, template features, or sample-ness — no badges, no       -->
<!-- direction blurbs, no meta/footer notes about the layout. Slots carry content; -->
<!-- the design works silently.                                                    -->

