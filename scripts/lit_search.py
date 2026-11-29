#!/usr/bin/env python3
"""E.1 search logger. Queries Europe PMC (covers PubMed/PMC, bioRxiv/medRxiv/arXiv preprints via PPR),
Crossref or arXiv, prints hits, and appends query + date + top hits to literature/search_log.csv.
Usage: python scripts/lit_search.py [--src epmc|crossref|arxiv] [--n 10] "query" ["query" ...]"""
import argparse, csv, datetime as dt, html, json, re, urllib.parse, urllib.request
from pathlib import Path
LOG = Path(__file__).resolve().parents[1] / "literature" / "search_log.csv"
UA = {"User-Agent": "academic-literature-search/1.0"}

def clean(s): return html.unescape(re.sub("<[^>]+>", "", s or "")).strip()

def epmc(q, n):
    u = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
        {"query": q, "format": "json", "pageSize": n, "resultType": "lite"})
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90))
    return d["hitCount"], [(x.get("pubYear", ""), x.get("journalTitle", x.get("source", "")), x.get("doi", ""), clean(x.get("title")), x.get("citedByCount", 0)) for x in d["resultList"]["result"]]

def crossref(q, n):
    u = "https://api.crossref.org/works?" + urllib.parse.urlencode({"query": q, "rows": n})
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90))["message"]
    return d["total-results"], [(str((x.get("issued", {}).get("date-parts") or [[""]])[0][0]), (x.get("container-title") or [""])[0], x.get("DOI", ""), clean((x.get("title") or [""])[0]), x.get("is-referenced-by-count", 0)) for x in d["items"]]

def arxiv(q, n):
    u = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": q, "max_results": n})
    t = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read().decode()
    ents = re.findall(r"<entry>(.*?)</entry>", t, re.S)
    tot = re.search(r"<opensearch:totalResults[^>]*>(\d+)", t)
    out = []
    for e in ents:
        out.append((re.search(r"<published>(\d{4})", e).group(1), "arXiv", re.search(r"<id>(.*?)</id>", e).group(1),
                    clean(re.sub(r"\s+", " ", re.search(r"<title>(.*?)</title>", e, re.S).group(1))), ""))
    return int(tot.group(1)) if tot else len(out), out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--src", default="epmc"); ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--purpose", default=""); ap.add_argument("queries", nargs="+")
    a = ap.parse_args()
    LOG.parent.mkdir(parents=True, exist_ok=True)
    new = not LOG.exists()
    with LOG.open("a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(["date_utc", "source", "query", "purpose", "hit_count", "top_hits (year|venue|doi|title)"])
        for q in a.queries:
            tot, hits = {"epmc": epmc, "crossref": crossref, "arxiv": arxiv}[a.src](q, a.n)
            print(f"## [{a.src}] {q}  -> {tot} hits")
            for h in hits: print(f"   {h[0]} | {str(h[1])[:28]} | {h[2]} | {h[3][:110]} | cit={h[4]}")
            w.writerow([dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), a.src, q, a.purpose, tot,
                        " ;; ".join(f"{h[0]}|{h[1]}|{h[2]}|{h[3][:150]}" for h in hits)])

if __name__ == "__main__":
    main()
