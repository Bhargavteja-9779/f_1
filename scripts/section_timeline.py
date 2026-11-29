#!/usr/bin/env python3
"""D.3 (section level): sample articles of one Frontiers journal, read specialty section and
Received/Accepted dates from each article's public page, summarise by section.
Usage: python scripts/section_timeline.py <journal_slug> <issn> <out_name> [max_articles]"""
import csv, json, random, re, sys, time, urllib.parse, urllib.request, datetime as dt
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
UA = {"User-Agent": "Mozilla/5.0 (academic timeline sampling)"}
MON = {m: i + 1 for i, m in enumerate(["January","February","March","April","May","June","July","August","September","October","November","December"])}

def get(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode("utf-8", "ignore")
        except Exception:
            time.sleep(3 * (i + 1))
    return ""

def pdate(s):
    d, m, y = s.split(); return dt.date(int(y), MON[m], int(d))

def article(slug, doi):
    raw = get(f"https://www.frontiersin.org/journals/{slug}/articles/{doi}/full")
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " <", raw))
    sec = re.search(r"Sec\. ([A-Z][A-Za-z ,&'-]+?)\s*<", t)
    rec = re.search(r"Received[\s<]*(\d{1,2} [A-Z][a-z]+ \d{4})", t)
    acc = re.search(r"Accepted[\s<]*(\d{1,2} [A-Z][a-z]+ \d{4})", t)
    typ = re.search(r"([A-Z][A-Z ]{3,40}[A-Z]) article", t)
    if not (sec and rec and acc):
        return None
    r, a = pdate(rec.group(1)), pdate(acc.group(1))
    return {"doi": doi, "section": sec.group(1).strip(), "article_type": typ.group(1).strip() if typ else "",
            "received": r.isoformat(), "accepted": a.isoformat(), "days_sub_to_acc": (a - r).days}

def main():
    slug, issn, name = sys.argv[1:4]; maxn = int(sys.argv[4]) if len(sys.argv) > 4 else 600
    q = f'ISSN:"{issn}" AND PUB_TYPE:"research-article" AND FIRST_PDATE:[2025-11-29 TO 2026-11-29]'
    arts, cur = [], "*"
    src = sys.argv[5] if len(sys.argv) > 5 else "epmc"
    if src == "crossref":
        cur = "*"
        while len(arts) < 3000:
            u = (f"https://api.crossref.org/journals/{issn}/works?" + urllib.parse.urlencode(
                {"filter": "from-pub-date:2025-11-29,until-pub-date:2026-11-29,type:journal-article", "rows": 1000, "cursor": cur, "select": "DOI"}))
            d = json.loads(get(u))["message"]; arts += [x["DOI"] for x in d["items"]]
            if not d["items"] or len(d["items"]) < 1000: break
            cur = d["next-cursor"]
    while src == "epmc":
        u = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode({"query": q, "format": "json", "pageSize": 1000, "cursorMark": cur, "resultType": "lite"})
        d = json.loads(get(u)); r = d["resultList"]["result"]; arts += [x["doi"] for x in r if x.get("doi", "").startswith("10.3389/")]
        n = d.get("nextCursorMark")
        if not r or not n or n == cur or len(r) < 1000: break
        cur = n
    random.Random(20261129).shuffle(arts); arts = arts[:maxn]
    with ThreadPoolExecutor(4) as ex:
        rows = [x for x in ex.map(lambda d: article(slug, d), arts) if x]
    if src == "crossref":
        rows = [r for r in rows if r["article_type"].upper() == "ORIGINAL RESEARCH"]
    out = ROOT / "journal_selection" / "timeline_samples" / f"{name}_by_section.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"pool={len(arts)} parsed={len(rows)} -> {out}")

if __name__ == "__main__":
    main()
