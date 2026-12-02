# resource-digest

[![license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![python](https://img.shields.io/badge/python-stdlib%20only-3776AB?logo=python&logoColor=white)](scripts/resolve.py)
[![agents](https://img.shields.io/badge/works%20in-Hermes%20%C2%B7%20Claude%20Code%20%C2%B7%20Codex-111111)](#compatibility)

> Turn YouTube videos, Bilibili videos and podcast episodes into digests of the resources they mention: books, films, music, art, people.

Give it a link and keep watching. It comes back with a clickable list of everything the video mentioned, each entry linking to a canonical source and each timestamp jumping back to the second where it came up.

Anyone can pull text out of a video these days. The hard part is knowing whether the names in that text are real, and whether they point at the thing the speaker meant. That is what this skill does.

![A rendered resource digest: timestamp pills, covers, and a verification census](assets/digest-hero.png)

## What you get

The page runs in a fixed order: core list first (flat, timestamp-ordered, status badges kept out of it), then side notes, then the Verification Memo, then Sources:

- Timestamp pills that jump back to the exact second in the source video
- Covers and canonical links per entry, from Open Library, Wikipedia, Discogs or the Met
- Ambiguous names shown as a candidate list for you to pick, instead of being guessed
- Homonyms disambiguated: *Time Bandits* appears as a band, a 1981 film, a TV series and a novel, and the digest says which one it meant
- A census you can audit: `verified · probable · ambiguous · rejected` sums to the extracted count

### Real runs

Open them. These are the actual outputs:

| Digest | Source | Result |
|---|---|---|
| [Dua Lipa — Literary i-Cons](https://nekobuff69.github.io/resource-digest/demos/dualipa-literary-icons.html) | YouTube (7:52) | 14 items, all verified; 30 links live-checked |
| [DnB Monolith](https://nekobuff69.github.io/resource-digest/demos/dnb-monolith-digest.html) | 3 documentaries | 63 extracted → 59 kept: 58 verified · 1 flagged for your pick · 4 rejected |
| [Darknet Diaries EP 182](https://nekobuff69.github.io/resource-digest/demos/blackshades-digest.html) | Podcast RSS | 39 entities, all verified |

### The correction that proves the point

> **Said in the video:** *Dillinger … I learned a lot from Carl*
> **Catalogs say:** **Dillinja**, real name Karl Francis, name variation *"Dilinger"*. "Carl" matches Karl.

A name match alone would have shipped the wrong link. Two independent attributes settled it. The podcast run caught six collisions like this, including a hacker who shares a name with a Canadian actor.

## Quick start (30 seconds)

1. Install (pick your agent):

| Agent | How |
|---|---|
| **Hermes Agent** | copy this folder to `<your-profile>/skills/research/resource-digest/` |
| **Claude Code** | `npx skills add nekobuff69/resource-digest`, or clone into `~/.claude/skills/resource-digest/` |
| **Codex** | clone into `~/.agents/skills/resource-digest/`, invoke with `$resource-digest` |
| **Any other agent** | `npx skills@latest add nekobuff69/resource-digest -a <agent>` |

Or paste this to an agent with shell access; it installs itself:

```
Install the resource-digest skill from https://github.com/nekobuff69/resource-digest.
Clone it into your skills directory as resource-digest/, then verify that SKILL.md,
scripts/, references/, templates/ and agents/ are all present, and confirm you will
trigger on "digest this video: <url>".
```

2. Talk to it:

```
digest this video: https://youtu.be/…
```

```
digest this Bilibili video: https://www.bilibili.com/video/BV…
```

```
make a resource digest of this podcast episode: https://…
```

```
merge these three videos into one monolith digest: …
```

Or drive the resolver yourself: plain Python stdlib, no API keys.

```bash
python scripts/resolve.py "Goldie" --type artist        # Wikidata + MusicBrainz + Discogs
python scripts/resolve.py "The Great Gatsby" --type book --json
python scripts/resolve.py "Time Bandits" --type auto    # fast disambiguation pass
```

`--type` ∈ `auto|book|artist|track|film|art|venue`. Exit code 2 = zero candidates (an existence-check failure, not an empty result).

## How it works

```
Ingest ──────► Extract ──► Resolve & Verify ──► Deliver
YouTube        entities    resolve.py:          content-only
Bilibili 音频   + context   existence            HTML digest
podcast RSS      clues     identity (≥2 attrs)  + memo
yt-dlp→whisper   (delegate) states: verified/probable/ambiguous/rejected
```

Verification rules:

- `verified` requires at least two independent attributes that match, not a name hit alone
- a same-name candidate from the wrong genre or era counts as `ambiguous`, because it would mislead the next reader, so the digest does not pick for you
- a spoken name that resolves to an entity already in the digest gets merged, carrying every timestamp
- when the archive disagrees with the video on a date, the entry stays `verified` and the conflict stays in the memo, unadjudicated
- what was not checked gets recorded next to what was

## Fits / doesn't fit

**Fits:** interviews, documentaries, book-tube lists, film recs, gallery tours. Any source that names its references, on YouTube, Bilibili or in podcast RSS.

**Doesn't fit:** hot-take rants with no entities, live streams without transcripts, or auditing whether the narrator's *claims* are true. The skill verifies that entities exist, not that the story about them does.

## What it is *not*

- It is not a summarizer. It never distills the video's argument; for that, use a summarizer (Hermes: `youtube-content`).
- It is not a claim-checker. It verifies that entities exist, not that the narrator's story about them is true (Hermes: `fact-checking`).
- It never invents timestamps. A podcast transcript without timecodes gets source links instead.

## Compatibility

| Environment | Status | Notes |
|---|---|---|
| Hermes Agent | ✅ full | companion skills (`youtube-content`, `rss-feeds`, …) auto-load; `{baseDir}` substituted |
| Claude Code | ✅ | standard `SKILL.md`; all paths portable; install under `~/.claude/skills/` |
| Codex | ✅ | `agents/openai.yaml` ships display metadata + invocation policy; `$resource-digest` |
| Standalone resolver | ✅ | `scripts/resolve.py` runs on Python 3.9+ by itself |
| Plain chatbot | ❌ | no shell or file access; the pipeline needs an agent that can run commands |

## Requirements

- Python 3.9+. The resolver is stdlib-only.
- Transcript ingest: `ffmpeg`, `yt-dlp`, `whisper` (local ASR; warn the user first, it's minutes of compute per video)
- Network: keyless endpoints throughout. Wikidata/OpenLibrary/Wikipedia may need `https_proxy`/`http_proxy` behind the GFW; Bilibili must be reached **direct**, because a proxy gets you a 403
- No account credentials, ever. Bilibili runs through public audio + local ASR, so the skill never sees a cookie. The faster official-subtitle route uses a cookie you would have to volunteer yourself; it is documented as an opt-in with its risk rules, never a dependency
- No API keys (`TMDB_API_KEY` / `DISCOGS_TOKEN` optional, for poster and discography depth)

## Skill contents

```
resource-digest/
├── SKILL.md                # 4-stage procedure + state rules + pitfalls
├── agents/openai.yaml      # Codex display metadata + invocation policy
├── scripts/resolve.py      # keyless resolver (Wikidata / OpenLibrary / Wikipedia /
│                           #  MusicBrainz / Discogs / Met), --json, exit-code contract
├── references/resolvers.md # endpoint table, rate limits, gotchas
├── templates/digest.md     # digest content template (+ HTML art directions)
├── demos/                  # three real digests, open in a browser
└── assets/                 # README screenshot
```

## Provenance

Distilled from the runs above: endpoint drift (Met v1 → v1.1, Google Books 429 → OpenLibrary as book source of record), rate limits (MusicBrainz ≤1 req/s, Discogs ~15/min anonymous), Bilibili's Referer rules, and the ASR-correction patterns. Every trap is written down in SKILL.md's Pitfalls instead of getting rediscovered.

## License

MIT. Issues and PRs welcome, especially new resolver adapters and template art directions.

---

Built for [Hermes Agent](https://hermes-agent.nousresearch.com/docs), packaged for Claude Code & Codex · related skills: `youtube-content`, `rss-feeds`, `fact-checking`, `content-verification`
