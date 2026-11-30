#!/usr/bin/env python3
"""B.8: verify every reference against Crossref (DOI) or the arXiv API (arXiv id).
Input: manuscript/references/references.csv (key, doi_or_arxiv, expected_title, expected_year).
Output: manuscript/references/verification.csv with resolved title/year/venue/authors and a match flag."""
import csv, difflib, json, re, time, urllib.parse, urllib.request, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "manuscript" / "references"
UA = {"User-Agent": "academic-citation-check/1.0"}

def get(u):
    for i in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e:
            time.sleep(3 * (i + 1)); err = e
    raise err

def norm(s): return re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", s or "").lower())

def main():
    rows = list(csv.DictReader(open(R / "references.csv")))
    out = []
    for r in rows:
        ident = r["doi_or_arxiv"].strip(); rec = {}
        try:
            if ident.lower().startswith("arxiv:"):
                t = get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": ident[6:]})).decode()
                e = re.search(r"<entry>(.*?)</entry>", t, re.S).group(1)
                rec = dict(title=re.sub(r"\s+", " ", re.search(r"<title>(.*?)</title>", e, re.S).group(1)).strip(),
                           year=re.search(r"<published>(\d{4})", e).group(1), venue="arXiv",
                           authors="; ".join(re.findall(r"<name>(.*?)</name>", e)[:6]), source="arXiv API")
            else:
                m = json.loads(get("https://api.crossref.org/works/" + urllib.parse.quote(ident)))["message"]
                yr = (m.get("published-print") or m.get("published-online") or m.get("issued"))["date-parts"][0][0]
                rec = dict(title=(m.get("title") or [""])[0], year=str(yr), venue=(m.get("container-title") or [m.get("publisher", "")])[0],
                           authors="; ".join(f"{a.get('family','')} {a.get('given','')[:1]}" for a in m.get("author", [])[:6]),
                           volume=m.get("volume", ""), pages=m.get("page", m.get("article-number", "")), source="Crossref")
            a_, b_ = norm(rec["title"]), norm(r["expected_title"])
            sim = 1.0 if (len(a_) > 25 and (a_.startswith(b_) or b_.startswith(a_))) else difflib.SequenceMatcher(None, a_, b_).ratio()
            ok = sim >= 0.85 and (not r.get("expected_year") or abs(int(rec["year"]) - int(r["expected_year"])) <= 1)
            out.append(dict(key=r["key"], id=ident, resolved_title=rec["title"], resolved_year=rec["year"], venue=rec["venue"],
                            authors=rec["authors"], volume=rec.get("volume", ""), pages=rec.get("pages", ""), title_similarity=round(sim, 3),
                            verified=ok, source=rec["source"], checked_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")))
        except Exception as e:
            out.append(dict(key=r["key"], id=ident, verified=False, source=f"ERROR {e}"))
        time.sleep(1.0)
    keys = sorted({k for o in out for k in o})
    with open(R / "verification.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(out)
    bad = [o["key"] for o in out if not o.get("verified")]
    print(f"{len(out)} references, {len(out) - len(bad)} verified; not verified: {bad}")

if __name__ == "__main__":
    main()
