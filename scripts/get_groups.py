#!/usr/bin/env python3
"""Build group labels for leave-group-out (shift) scenarios from the original publications' public files.
- rice: subpopulation per accession (Zhao et al. 2011 Nat Commun, Supplementary Data 1; ricediversity.org 44K set),
        joined to EasyGeSe plate IDs via the PLINK .fam (FID=plate ID, IID=NSFTV ID).
- pine: full-sib family (maternal x paternal) from the pedigree, Resende et al. 2012 Genetics File S2
        (Europe PMC supplementary files of PMC3316659).
Outputs data/groups/rice_subpopulation.csv and data/groups/pine_family.csv; prints SHA-256 of inputs."""
import csv, hashlib, io, urllib.request, zipfile
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "data" / "groups"; RAW = ROOT / "data" / "raw"
def fetch(u):
    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script"}), timeout=120).read()
    print(hashlib.sha256(b).hexdigest(), u); return b
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    germ = fetch("http://www.ricediversity.org/data/sets/44kgwas/RiceDiversity.44K.germplasm.csv").decode("latin-1")
    rows = [r for r in csv.reader(io.StringIO(germ)) if len(r) >= 12 and r[0].isdigit()]
    sub = {r[2]: r[7] for r in rows}
    z = zipfile.ZipFile(io.BytesIO(fetch("http://www.ricediversity.org/data/sets/44kgwas/RiceDiversity.44K.MSU6.Genotypes_PLINK.zip")))
    fam = {l.decode().split()[0]: l.decode().split()[1] for l in z.open("RiceDiversity_44K_Genotypes_PLINK/sativas413.fam")}
    ids = pd.read_csv(RAW / "riceY.csv", index_col=0).index.astype(str)
    r = pd.DataFrame({"line": ids, "NSFTV": [fam.get(i) for i in ids]}); r["group"] = [sub.get(n) for n in r.NSFTV]
    r.to_csv(OUT / "rice_subpopulation.csv", index=False)
    z = zipfile.ZipFile(io.BytesIO(fetch("https://www.ebi.ac.uk/europepmc/webservices/rest/PMC3316659/supplementaryFiles")))
    p = pd.read_excel(io.BytesIO(z.read("supp_111.137026_FileS2.xlsx"))).dropna(subset=["Individual"])
    p["Individual"] = p["Individual"].astype(int).astype(str); p = p.set_index("Individual")
    ids = pd.read_csv(RAW / "pineY.csv", index_col=0).index.astype(str)
    f = p.loc[ids, ["Maternal", "Paternal"]].astype(int).astype(str); f["group"] = f.Maternal + "x" + f.Paternal
    f.index.name = "line"; f.reset_index().to_csv(OUT / "pine_family.csv", index=False)
    print("rice groups:", r.group.value_counts(dropna=False).to_dict()); print("pine families:", f.group.nunique())
if __name__ == "__main__":
    main()
