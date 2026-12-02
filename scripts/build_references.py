#!/usr/bin/env python3
"""Build the Harvard (author-date) reference list from manuscript/references/verification.csv
and cross-check it against the in-text citations of manuscript/source/0[0-4]_*.md.

Writes manuscript/source/06_references.md. Exit 1 if an in-text citation has no verified entry
(uncited verified entries are listed as warnings and left out of the list)."""
import re, sys
from collections import defaultdict
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "manuscript" / "source"
TEXT_FILES = sorted(p for p in SRC.glob("0*.md") if p.name != "06_references.md")


def split_name(a):
    """'Benjamini Y' (Crossref style) or 'Ying Jin' / 'Emmanuel J. Candes' (arXiv style) -> (surname, initials)."""
    a = a.strip()
    if " " not in a:
        return a, ""
    head, last = a.rsplit(" ", 1)
    if last.replace(".", "").isupper() and len(last.replace(".", "")) <= 3:
        return head, last.replace(".", "")
    return last, "".join(w[0] for w in head.replace(".", " ").split())


def surname(a):
    return split_name(a)[0]


def label(authors):
    s = [surname(a) for a in authors]
    if len(s) == 1:
        return s[0]
    if len(s) == 2:
        return f"{s[0]} and {s[1]}"
    return f"{s[0]} et al."


def norm(x):
    import unicodedata
    x = unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", x.lower())


# Initials missing from the Crossref record, checked against the publisher page.
INITIALS_FIX = {"Candès E": "Candès EJ"}


def fmt_author(a):
    a = INITIALS_FIX.get(a.strip(), a.strip())
    sn, ini = split_name(a)
    return f"{sn}, {'. '.join(ini)}." if ini else sn


def cite_year(r):
    """Year used in text: the year in the citation key (publication year), else the resolved year."""
    m = re.search(r"(\d{4})", str(r.key))
    return int(m.group(1)) if m else int(r.resolved_year)


def entry(r):
    au = [a for a in str(r.authors).split(";") if a.strip()]
    names = ", ".join(fmt_author(a) for a in au[:10]) + (", et al." if len(au) > 10 else "")
    yr = cite_year(r)
    venue = str(r.venue) if pd.notna(r.venue) else ""
    vol = f" {int(r.volume)}" if pd.notna(r.volume) and str(r.volume).replace('.0', '').isdigit() else (f" {r.volume}" if pd.notna(r.volume) else "")
    pages = f", {r.pages}" if pd.notna(r.pages) else ""
    rid = str(r.id)
    if rid.startswith("10."):
        link = f"doi: {rid}" + (" [Preprint]" if re.search(r"rxiv", venue, re.I) else "")
    elif "arxiv" in venue.lower():
        link = f"arXiv:{rid.replace('arXiv:', '')} [Preprint]"
    else:   # peer-reviewed version without DOI (JMLR, NeurIPS, PMLR); arXiv id kept for access
        link = f"arXiv:{rid.replace('arXiv:', '')}"
    title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(r.resolved_title))).replace(" -values", "-values").strip().rstrip(".")
    title = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", title))
    title = re.sub(r"\b([A-Z][a-z]+ [a-z]+)\s*L\.", r"\1 L.", title)          # 'Pinus taedaL.' -> 'Pinus taeda L.'
    venue = VENUE.get(venue, venue)
    return f"{names} ({yr}). {title}. *{venue}*{vol}{pages}. {link}"


def citations(text):
    """Yield (surname-label, year) for every author-date citation in parentheses or narrative form."""
    out = []
    # parenthetical groups
    for grp in re.findall(r"\(([^()]*\d{4}[a-z]?[^()]*)\)", text):
        for part in grp.split(";"):
            m = re.match(r"\s*(?:e\.g\.,?\s*|see\s+|reviewed by\s+)?([A-Z][^,;]*?(?: et al\.| and [A-Z][\w'-]+)?),\s*((?:\d{4}[a-z]?(?:,\s*)?)+)", part.strip())
            if m:
                for y in re.findall(r"\d{4}[a-z]?", m.group(2)):
                    out.append((m.group(1).strip(), y))
    # narrative: Name et al. (2023)
    for m in re.finditer(r"([A-Z][\w'-]+(?:-[A-Z][\w'-]+)?(?: et al\.| and [A-Z][\w'-]+)?) \((\d{4}[a-z]?)(?:,\s*(\d{4}[a-z]?))*\)", text):
        out.append((m.group(1), m.group(2)))
        if m.group(3):
            out.append((m.group(1), m.group(3)))
    return out


VENUE = {"G3 Genes|Genomes|Genetics": "G3: Genes, Genomes, Genetics", "G3: Genes|Genomes|Genetics": "G3: Genes, Genomes, Genetics",
         "G3: Genes Genomes Genetics": "G3: Genes, Genomes, Genetics"}

# In-text label + year that match several verified entries: which entry the text means.
DISAMBIG = {("baietal", "2025"): "Bai2025b", ("montesinoslopezetal", "2025"): "Montesinos-López2025"}


def main():
    v = pd.read_csv(ROOT / "manuscript" / "references" / "verification.csv")
    v = v[v.verified.astype(str) == "True"].copy()
    index = defaultdict(list)
    for i, r in v.iterrows():
        au = [a for a in str(r.authors).split(";") if a.strip()]
        for y in {cite_year(r), int(r.resolved_year)}:
            index[(norm(label(au)), str(y))].append(i)
            index[(norm(surname(au[0])), str(y))].append(i)
    cited, missing = set(), []
    text = "\n".join(p.read_text() for p in TEXT_FILES)
    for lab, y in citations(text):
        key = (norm(lab), y[:4])
        if key in DISAMBIG:
            cited.update(v.index[v.key == DISAMBIG[key]]); continue
        hits = index.get(key) or index.get((norm(lab.split(" et al.")[0].split(" and ")[0]), y[:4]))
        if hits:
            cited.update(hits)
        else:
            missing.append(f"{lab}, {y}")
    uncited = [v.loc[i, "key"] for i in v.index if i not in cited]
    seen = defaultdict(list)
    for i in cited:
        au = [a for a in str(v.loc[i, "authors"]).split(";") if a.strip()]
        seen[(norm(label(au)), cite_year(v.loc[i]))].append(v.loc[i, "key"])
    clash = {k: x for k, x in seen.items() if len(x) > 1}
    for k, x in clash.items():
        print("  AMBIGUOUS author-year (needs a/b suffixes):", k, x)
    refs = sorted((entry(v.loc[i]) for i in cited), key=lambda s: norm(s[:60]))
    (SRC / "06_references.md").write_text("# References\n\n" + "\n\n".join(refs) + "\n")
    print(f"{len(refs)} references written; {len(set(missing))} unmatched in-text citations; {len(uncited)} verified entries never cited")
    for m in sorted(set(missing)):
        print("  UNMATCHED:", m)
    for u in uncited:
        print("  UNCITED:", u)
    return 1 if (missing or clash) else 0


if __name__ == "__main__":
    sys.exit(main())
