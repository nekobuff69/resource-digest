#!/usr/bin/env python3
"""resource-digest candidate finder.

Resolves an entity name against keyless public APIs and prints candidates with
distinguishing attributes, so the caller can run separate existence and identity
checks. Stdlib only; honors http_proxy / https_proxy env vars.

usage:
  python resolve.py NAME [--type auto|book|artist|film|art|venue] [--limit N] [--json]

exit codes: 0 = candidates found, 2 = zero candidates (existence-check failure),
            1 = bad usage.
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request

UA = "resource-digest/0.1 (Hermes agent skill; stdlib urllib)"
TIMEOUT = 15
CJK = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]")


def fetch(url, direct=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    if direct:
        # MusicBrainz 503s from proxy exit nodes; the Met answers direct. Try
        # with no proxy first, then fall back to the env-configured one.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=TIMEOUT) as resp:
            return json.load(resp)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.load(resp)


def fetch_direct_first(url):
    try:
        return fetch(url, direct=True)
    except Exception:
        return fetch(url)


def clean(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html or "")).strip()


def discogs(name, limit, rtype="artist"):
    """Discogs database search — keyless, requires UA, ~15 req/min anonymous."""
    url = "https://api.discogs.com/database/search?" + urllib.parse.urlencode(
        dict(q=name, type=rtype, per_page=limit))
    out = []
    for r in fetch_direct_first(url).get("results", []):
        bits = []
        for k in ("year", "country", "catno"):
            if r.get(k):
                bits.append(str(r[k]))
        labels = r.get("label")
        if isinstance(labels, list):
            bits.extend(labels[:2])
        out.append(dict(
            source="discogs",
            label=r.get("title", ""),
            detail="; ".join(bits) or r.get("type", ""),
            url="https://www.discogs.com" + (r.get("uri") or ""),
        ))
    return out


def discogs_release(name, limit):
    return discogs(name, limit, rtype="release")


def wikidata(name, limit):
    lang = "zh" if CJK.search(name) else "en"
    url = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
        dict(action="wbsearchentities", search=name, language=lang, format="json", limit=limit)
    )
    out = []
    for r in fetch(url).get("search", []):
        qid = r.get("id", "")
        out.append(dict(
            source="wikidata",
            label=r.get("label", ""),
            detail=r.get("description") or "(no description — namesake risk)",
            url="https://www.wikidata.org/wiki/" + qid,
        ))
    return out


def openlibrary(name, limit):
    url = "https://openlibrary.org/search.json?" + urllib.parse.urlencode(
        dict(q=name, limit=limit, fields="title,author_name,first_publish_year,isbn,cover_i,key")
    )
    out = []
    for d in fetch(url).get("docs", []):
        authors = ", ".join(d.get("author_name", [])[:2]) or "(author unknown)"
        year = d.get("first_publish_year") or "?"
        isbns = ", ".join(d.get("isbn", [])[:2]) or "n/a"
        out.append(dict(
            source="openlibrary",
            label="%s — %s" % (d.get("title", "?"), authors),
            detail="first published %s; isbn %s" % (year, isbns),
            url="https://openlibrary.org" + d.get("key", ""),
            cover=("https://covers.openlibrary.org/b/id/%s-M.jpg" % d["cover_i"]
                   if d.get("cover_i") else None),
        ))
    return out


def musicbrainz(name, limit):
    url = "https://musicbrainz.org/ws/2/artist?" + urllib.parse.urlencode(
        dict(query=name, fmt="json", limit=limit)
    )
    out = []
    for a in fetch_direct_first(url).get("artists", []):
        span = a.get("life-span", {}) or {}
        when = " – ".join(x for x in (span.get("begin"), span.get("end")) if x) or "dates unknown"
        bits = [x for x in (a.get("type"), a.get("country"), when, a.get("disambiguation")) if x]
        out.append(dict(
            source="musicbrainz",
            label=a.get("name", ""),
            detail="; ".join(bits),
            url="https://musicbrainz.org/artist/" + a.get("id", ""),
        ))
    return out


def met(name, limit):
    url = "https://collectionapi.metmuseum.org/public/collection/v1.1/search?" + urllib.parse.urlencode(
        dict(title="true", q=name)
    )
    ids = (fetch_direct_first(url).get("objectIDs") or [])[:limit]
    out = []
    for oid in ids:
        o = fetch_direct_first("https://collectionapi.metmuseum.org/public/collection/v1/objects/%s" % oid)
        out.append(dict(
            source="met",
            label="%s — %s" % (o.get("title", "?"), o.get("artistDisplayName") or "artist unknown"),
            detail=o.get("objectDate") or "date unknown",
            url=o.get("objectURL"),
            image=o.get("primaryImageSmall") or None,
        ))
    return out


def wikipedia(name, limit):
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        dict(action="query", list="search", srsearch=name, format="json",
             srlimit=limit, srprop="snippet")
    )
    out = []
    for r in fetch(url).get("query", {}).get("search", []):
        title = r.get("title", "")
        out.append(dict(
            source="wikipedia",
            label=title,
            detail=clean(r.get("snippet"))[:160],
            url="https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
        ))
    return out


SOURCES = {
    "auto":   ["wikidata"],
    "book":   ["wikidata", "openlibrary"],
    "artist": ["wikidata", "musicbrainz", "discogs_artist"],
    "track":  ["wikidata", "discogs_release"],
    "film":   ["wikidata", "wikipedia"],
    "venue":  ["wikidata", "wikipedia"],
    "art":    ["wikidata", "met"],
}
FETCHERS = {
    "wikidata": wikidata,
    "openlibrary": openlibrary,
    "musicbrainz": musicbrainz,
    "discogs_artist": lambda n, l: discogs(n, l, "artist"),
    "discogs_release": lambda n, l: discogs(n, l, "release"),
    "met": met,
    "wikipedia": wikipedia,
}


def main():
    ap = argparse.ArgumentParser(description="Find candidate matches for an entity name.")
    ap.add_argument("name", help="entity name as spoken in the video")
    ap.add_argument("--type", default="auto", choices=sorted(SOURCES),
                    help="domain resolver set (default: auto = Wikidata only)")
    ap.add_argument("--limit", type=int, default=5, help="candidates per source (default 5)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    candidates, errors = [], []
    for src in SOURCES[args.type]:
        try:
            candidates.extend(FETCHERS[src](args.name, args.limit))
        except Exception as exc:  # network/quota failures must not sink the run
            errors.append("%s: %s" % (src, exc))

    if args.json:
        print(json.dumps(dict(query=args.name, type=args.type,
                              candidates=candidates, errors=errors),
                         ensure_ascii=False, indent=2))
    else:
        for c in candidates:
            print("[%s] %s" % (c["source"], c["label"]))
            print("    %s" % c["detail"])
            print("    %s" % c["url"])
        for e in errors:
            print("warn: %s" % e, file=sys.stderr)
        if not candidates and not errors:
            print("no candidates — treat as existence-check failure", file=sys.stderr)

    sys.exit(0 if candidates else 2)


if __name__ == "__main__":
    main()
