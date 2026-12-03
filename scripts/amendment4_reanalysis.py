"""Amendment 4, A4.3 (post hoc, review R01): re-analyses of existing release E1/E2 outputs; no new model fits.

Outputs results/release/amendment4_reanalysis.csv (pooled, with unit-bootstrap 95% CIs) and .json (descriptives).
Plant datasets only (pig and oyster are external checks), alpha = 0.2, q = 0.2.
"""
import glob, json
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "results" / "release"
PLANT = ["wheatG", "rice", "pine", "barley", "bean", "lentil", "soybean"]
RULES = ["truncation", "plugin", "RM-CS", "LGO-CS", "CS-shared", "bayesFDR"]
B = 2000


def load():
    fs = [f for e in ("E1", "E2") for f in glob.glob(str(ROOT / f"results/runs/{e}/*/release/*/*/metrics.csv.gz"))]
    d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
    d = d[d.dataset.isin(PLANT) & (d.alpha == 0.2) & (d.q == 0.2)].copy()
    d["design"] = np.where(d.exp == "E1", "random", "newgroup")
    d["unit"] = d.dataset + "|" + d.trait + "|" + d.grouping
    return d


def boot(u, rng):
    u = np.asarray(u, float); u = u[~np.isnan(u)]
    if len(u) == 0:
        return np.nan, np.nan, np.nan
    bs = rng.choice(u, (B, len(u))).mean(1)
    return u.mean(), np.quantile(bs, 0.025), np.quantile(bs, 0.975)


def main():
    d = load(); rng = np.random.default_rng(20261203); rows = []; desc = {}
    base = d[d.rule == "truncation"].drop_duplicates(["unit", "rep", "design"])
    for de, g in base.groupby("design"):
        desc[de] = dict(units=int(g.unit.nunique()), partitions=int(len(g)),
                        m_median=float(g.m.median()), m_q1=float(g.m.quantile(.25)), m_q3=float(g.m.quantile(.75)),
                        nsup_median=float(g.n_sup.median()), share_no_superior=float((g.n_sup == 0).mean()),
                        share_superior_mean=float((g.n_sup / g.m).mean()))
        # FDR of random selection = expected FDP of a random list = 1 - share of superior candidates
        u = (1 - g.n_sup / g.m).groupby(g.unit).mean()
        rows.append(dict(design=de, quantity="FDR of random selection", rule="random", est=boot(u, rng)))
    h2 = d.drop_duplicates(["dataset", "trait"]).groupby("dataset").h2.agg(["median", "min", "max"]) if "h2" in d else None
    if h2 is not None:
        desc["h2_by_dataset"] = {k: {c: round(float(v), 3) for c, v in r.items()} for k, r in h2.iterrows()}
    for (de, rule), g in d[d.rule.isin(RULES)].groupby(["design", "rule"]):
        ne = g.nsel > 0
        rows.append(dict(design=de, quantity="selection differential (non-empty lists, SD units)", rule=rule,
                         est=boot(g[ne].groupby("unit").seldiff.mean(), rng)))
        rows.append(dict(design=de, quantity="selection differential (empty lists = 0)", rule=rule,
                         est=boot(g.groupby("unit").seldiff.mean(), rng)))
        for lab, msk in (("P(list | some superior candidate)", g.n_sup > 0), ("P(list | no superior candidate)", g.n_sup == 0)):
            gg = g[msk]
            if len(gg):
                rows.append(dict(design=de, quantity=lab, rule=rule, est=boot((gg.nsel > 0).groupby(gg.unit).mean(), rng)))
        # truncation FDR by candidate-set size tercile (descriptive)
    tr = d[(d.rule == "truncation")].copy()
    for de, g in tr.groupby("design"):
        g = g.assign(size=pd.qcut(g.m, 3, labels=["small", "medium", "large"], duplicates="drop"))
        desc[f"{de}_truncation_fdr_by_size"] = {str(k): round(float(v), 3) for k, v in g.groupby("size", observed=True).fdp.mean().items()}
        desc[f"{de}_size_tercile_bounds"] = [float(x) for x in g.m.quantile([1 / 3, 2 / 3])]
    for r in ("RM-CS", "LGO-CS"):
        g = d[(d.rule == r) & (d.design == "newgroup")]
        g = g.assign(size=pd.qcut(g.m, 3, labels=["small", "medium", "large"], duplicates="drop"))
        desc[f"newgroup_{r}_p_list_by_size"] = {str(k): round(float(v), 3) for k, v in g.groupby("size", observed=True).nsel.apply(lambda s: (s > 0).mean()).items()}
    out = pd.DataFrame([dict(r, est=r["est"][0], lo=r["est"][1], hi=r["est"][2]) for r in rows])
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT / "amendment4_reanalysis.csv", index=False)
    (OUT / "amendment4_reanalysis.json").write_text(json.dumps(desc, indent=1))
    print(json.dumps(desc, indent=1)); print(out.round(3).to_string())


if __name__ == "__main__":
    main()
