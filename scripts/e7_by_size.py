"""R01-18 (post hoc, stored E7 outputs): error of truncation lists by their absolute size (number of lines), and the
returned lists of the alpha-controlled rules by size. Fractions of small candidate sets collapse to the same list,
so each partition contributes each distinct truncation list size once. Release, plant datasets, q = 0.2.
Output: results/release/e7_by_size.csv (design, kind, rule, k, partitions, fdr, lo, hi)."""
import glob
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PLANT = ["wheatG", "rice", "pine", "barley", "bean", "lentil", "soybean"]
rng = np.random.default_rng(20261206)
fs = glob.glob(str(ROOT / "results/runs/E7/*/release/*/*/metrics.csv.gz"))
d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
d = d[d.dataset.isin(PLANT) & (d.q == 0.2)].copy()
d["unit"] = d.dataset + "|" + d.trait + "|" + d.grouping.astype(str)
d["kbin"] = np.where(d.nsel >= 10, "10+", d.nsel.astype(int).astype(str))
t = d[d.rule.str.startswith("trunc")].drop_duplicates(["design", "unit", "rep", "nsel"])
r = d[d.rule.isin(["LGO-CS", "RM-CS", "CS-shared", "bayesFDR"]) & (d.alpha == 0.2) & (d.nsel > 0)]
rows = []
for kind, x in (("truncation", t.assign(rule="truncation")), ("rule", r)):
    for (de, ru, k), g in x.groupby(["design", "rule", "kbin"]):
        u = g.groupby("unit").fdp.mean().values
        bs = rng.choice(u, (1000, len(u))).mean(1) if len(u) > 1 else np.array([u.mean()])
        rows.append(dict(design=de, kind=kind, rule=ru, k=k, partitions=len(g), units=len(u), fdr=u.mean(),
                         lo=np.quantile(bs, .025), hi=np.quantile(bs, .975)))
out = pd.DataFrame(rows); out.to_csv(ROOT / "results/release/e7_by_size.csv", index=False)
print(out[out.kind == "truncation"].round(3).to_string())
