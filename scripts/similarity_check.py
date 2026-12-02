#!/usr/bin/env python3
"""Text-originality check (MASTER_PROMPT I.2c). Compares every sentence of the rendered manuscript
(manuscript/build/Manuscript.md) with the abstracts of all cited works (DOIs in manuscript/references/verification.csv;
abstracts from OpenAlex, falling back to Crossref, cached in literature/abstracts_cache.json) by word n-gram overlap.
Flags any shared run of >= 8 consecutive words (after lower-casing and stripping punctuation) and reports, per sentence,
the longest shared run. Writes REVIEW/similarity_report.md. Exit code 1 if any sentence is flagged.
Limitation: full texts are not available for most cited works, so only abstracts (and titles) are compared."""
import csv, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "literature" / "abstracts_cache.json"
N = 8
UA = {"User-Agent": "gscs-similarity-check/1.0"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.loads(r.read())


def abstract(doi):
    try:
        w = get("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi) + "?select=title,abstract_inverted_index")
        inv = w.get("abstract_inverted_index") or {}
        if inv:
            pos = sorted((p, t) for t, ps in inv.items() for p in ps)
            return w.get("title") or "", " ".join(t for _, t in pos), "openalex"
        title = w.get("title") or ""
    except Exception:
        title = ""
    try:
        m = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))["message"]
        a = re.sub(r"<[^>]+>", " ", m.get("abstract", "") or "")
        return title or (m.get("title") or [""])[0], a, "crossref" if a else "title only"
    except Exception:
        return title, "", "title only" if title else "unavailable"


def words(t):
    return re.sub(r"[^a-z0-9 ]+", " ", t.lower()).split()


def longest_run(a, b_ngrams_by_len, bw):
    # longest common substring in words between sentence a and the source word list (via n-gram sets, grow from N)
    best = 0
    for n in range(N, len(a) + 1):
        grams = {tuple(a[i:i + n]) for i in range(len(a) - n + 1)}
        if any(g in b_ngrams_by_len.setdefault(n, {tuple(bw[i:i + n]) for i in range(len(bw) - n + 1)}) for g in grams):
            best = n
        else:
            break
    return best


def main():
    refs = list(csv.DictReader(open(ROOT / "manuscript" / "references" / "verification.csv")))
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    for r in refs:
        doi = r["id"].strip()
        if doi and doi not in cache:
            t, a, src = abstract(doi); cache[doi] = dict(key=r["key"], title=t, abstract=a, source=src); time.sleep(0.2)
    CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False))
    text = (ROOT / "manuscript" / "build" / "Manuscript.md").read_text()
    body = text.split("## References")[0] if "## References" in text else text
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", re.sub(r"^\|.*$|^#.*$", "", body, flags=re.M))) if len(s.split()) >= N]
    srcs = [(v["key"], words(v["title"] + " . " + v["abstract"])) for v in cache.values()]
    hits = []
    for s in sents:
        sw = words(s)
        for key, bw in srcs:
            if len(bw) < N:
                continue
            L = longest_run(sw, {}, bw)
            if L >= N:
                hits.append((L, key, s))
    cov = {k: sum(1 for v in cache.values() if v["source"] == k) for k in ("openalex", "crossref", "title only", "unavailable")}
    out = ["# Similarity report (scripts/similarity_check.py)", "",
           f"Generated {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}. Sentences checked: {len(sents)}; cited works: {len(cache)} "
           f"(abstract from OpenAlex {cov['openalex']}, Crossref {cov['crossref']}; title only {cov['title only']}; unavailable {cov['unavailable']}).",
           f"Criterion: a shared run of at least {N} consecutive words between a manuscript sentence and a cited work's title or abstract.", "",
           "Limitation: full texts were not compared, only titles and abstracts.", "",
           f"## Flagged sentences: {len(hits)}", ""]
    for L, key, s in sorted(hits, reverse=True):
        out += [f"- {L} words shared with {key}: \"{s[:300]}\""]
    if not hits:
        out += ["None."]
    (ROOT / "REVIEW" / "similarity_report.md").write_text("\n".join(out) + "\n")
    print(f"{len(sents)} sentences, {len(cache)} works, {len(hits)} flagged")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
