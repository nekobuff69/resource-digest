---
tags: [resource-digest, <topic>, <creator>]
link: <source URL>
created: <YYYY-MM-DD>
---

# <Concise title — the resource, not the video title>｜<short qualifier>

<1 sentence: what the source is and what it yields.>

## 核心清单 Core List（按出现顺序 / timestamp-ordered）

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
<!-- rendered as a 候选 Candidates list instead of picking. All verification -->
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

## 侧记 Side Notes

- **<passing mention>** [MM:SS](<url>) — <context; note link-not-verified if applicable>
- **来自源简介 / From the description**（无时间戳、非转写内容）：<items + verification status>

## 核验备忘 Verification Memo

- **Census:** verified <n> · probable <n> · ambiguous <n> · rejected <n> —— <N> links fetched this session, all HTTP 200
- **名称更正 / ASR corrections:** 「<as spoken>」→ <correct>（依据：<primary source>）
- **未决冲突 / Unresolved conflicts:** <item> — <source A value> vs <source B value>, both kept, neither adopted
- **同名排除 / Homonyms excluded:** <entity>（<distractor1> / <distractor2>）
- **Not checked:** <what was deliberately left out — versions/prices, rights claims, subjective opinions, description-only claims>

## Sources

[^1] <canonical URL> — fetched <YYYY-MM-DD>, identity confirmed on <attribute 1> + <attribute 2>
[^N] ...

<!-- Vault convention: [^N] + ## Sources definitions, never bare [1]. -->
<!-- Bilingual 中文 (English) headings when saved into the Obsidian vault. -->
<!-- Ordering rule: core list first, then side notes, then memos, then sources — -->
<!-- never put census/method/task-memo material above the core list.               -->
<!-- Podcast source: no timecodes → leave the timestamp field empty (no pills),     -->
<!-- cite the episode page; never synthesize timestamps.                           -->
<!-- Content-only rule (md and HTML alike): the deliverable never describes its    -->
<!-- own design direction, template features, or sample-ness — no badges, no       -->
<!-- direction blurbs, no meta/footer notes about the layout. Slots carry content; -->
<!-- the design works silently.                                                    -->
<!-- Phrasing: Chinese copy keeps the original term + Chinese in parens —          -->
<!-- Drum & Bass (鼓打贝斯) — and adds no gloss for names not meant to be           -->
<!-- translated (artist stage names, labels, venues). Never a bare translation.    -->
