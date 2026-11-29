#!/usr/bin/env python3
"""D.3: Measure submission->acceptance times for Frontiers journals from public metadata.

Source of article list + article type: Europe PMC REST (JATS article-type 'research-article').
Source of received/accepted dates: PubMed E-utilities efetch <History> (deposited by Frontiers).
Window: articles first published in the last WINDOW_DAYS days before the access date.
Sampling: all eligible research-articles in the window, then a seeded random sample of up to
MAX_N (seed fixed at 20261129 before any data were seen).
"""
import csv, json, random, sys, time, urllib.parse, urllib.request, datetime as dt
import xml.etree.ElementTree as ET
from pathlib import Path
import statistics as st

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "journal_selection" / "timeline_samples"
SEED, MAX_N, WINDOW_DAYS = 20261129, 150, 183
UA = {"User-Agent": "academic-research-script/1.0 (timeline sampling)"}

JOURNALS = json.loads((ROOT / "journal_selection" / "candidates.json").read_text())

def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            time.sleep(2 * (i + 1))
    raise RuntimeError(url)

def epmc_research_articles(issn, start, end):
    q = f'ISSN:"{issn}" AND PUB_TYPE:"research-article" AND FIRST_PDATE:[{start} TO {end}]'
    out, cursor = [], "*"
    while True:
        url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
            {"query": q, "format": "json", "pageSize": 1000, "cursorMark": cursor, "resultType": "lite"}))
        d = json.loads(get(url))
        res = d["resultList"]["result"]
        out += [r for r in res if r.get("pmid") and r.get("doi", "").startswith("10.3389/")]
        nxt = d.get("nextCursorMark")
        if not res or not nxt or nxt == cursor or len(res) < 1000:
            break
        cursor = nxt
    return out

def pubmed_history(pmids):
    rows = {}
    for i in range(0, len(pmids), 150):
        url = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id="
               + ",".join(pmids[i:i + 150]))
        root = ET.fromstring(get(url))
        for art in root.findall(".//PubmedArticle"):
            pmid = art.findtext(".//PMID")
            h = {}
            for d in art.findall(".//PubmedData/History/PubMedPubDate"):
                try:
                    h[d.get("PubStatus")] = dt.date(int(d.findtext("Year")), int(d.findtext("Month")), int(d.findtext("Day")))
                except Exception:
                    pass
            types = [t.text for t in art.findall(".//PublicationType")]
            rows[pmid] = (h, types)
        time.sleep(0.4)
    return rows

def pct(xs, q):
    xs = sorted(xs); k = (len(xs) - 1) * q; f = int(k); c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)

def main(only=None):
    access = dt.date(2026, 11, 29)
    start = (access - dt.timedelta(days=WINDOW_DAYS)).isoformat()
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    for name, issn in JOURNALS.items():
        if only and name not in only:
            continue
        arts = epmc_research_articles(issn, start, access.isoformat())
        rng = random.Random(SEED)
        rng.shuffle(arts)
        arts = arts[:MAX_N * 2]
        hist = pubmed_history([a["pmid"] for a in arts])
        rows = []
        for a in arts:
            h, types = hist.get(a["pmid"], ({}, []))
            if "received" not in h or "accepted" not in h:
                continue
            if any(t in ("Review", "Systematic Review", "Editorial", "Comment", "Published Erratum", "Meta-Analysis") for t in types):
                continue
            rows.append({"doi": a["doi"], "pmid": a["pmid"], "title": a.get("title", "")[:200],
                         "first_pub": a.get("firstPublicationDate", ""), "received": h["received"].isoformat(),
                         "accepted": h["accepted"].isoformat(), "revised": h.get("revised").isoformat() if h.get("revised") else "",
                         "days_sub_to_acc": (h["accepted"] - h["received"]).days})
            if len(rows) >= MAX_N:
                break
        fn = OUT / f"{name}.csv"
        with fn.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["doi"])
            w.writeheader(); w.writerows(rows)
        d = [r["days_sub_to_acc"] for r in rows]
        if d:
            summary[name] = {"issn": issn, "pool_drawn_capped_at_300": len(arts), "n": len(d), "median": st.median(d),
                             "q1": pct(d, .25), "q3": pct(d, .75), "p10": pct(d, .10), "p90": pct(d, .90),
                             "share_le_50": round(sum(x <= 50 for x in d) / len(d), 3),
                             "share_le_70": round(sum(x <= 70 for x in d) / len(d), 3)}
        else:
            summary[name] = {"issn": issn, "n": 0}
        print(name, summary[name], flush=True)
    sfn = OUT / "_summary.json"
    old = json.loads(sfn.read_text()) if sfn.exists() else {}
    old.update(summary)
    old["_meta"] = {"access_date": access.isoformat(), "window_start": start, "seed": SEED, "max_n": MAX_N,
                    "sources": ["Europe PMC REST search (article list, JATS type)", "PubMed efetch History (received/accepted)"]}
    sfn.write_text(json.dumps(old, indent=1, default=str))

if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
