"""Post hoc re-analyses of stored release E1/E2 outputs for review R01 (no new model fits, no new data access).

R01-02: candidate-set sizes (m), calibration/training sizes, superior counts per dataset x design; FDR, share of
        partitions returning a list and FDR of returned lists stratified by m and by the number of superior candidates.
R01-09: dataset-weighted pooled estimates (each plant dataset weight 1, units equally weighted within dataset) and the
        unit-level criterion (share of units with CI above alpha) per dataset.
R01-10: number of calibration groups used by RM-CS per grouping (deterministic from the split code) and RM-CS FDR by it.
R01-12: GBLUP h2 estimates (median over partitions) per dataset and trait.
Plant datasets only, alpha = 0.2, q = 0.2. Outputs in results/release/r01_*.csv.
"""
import glob
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "results" / "release"
PLANT = ["wheatG", "rice", "pine", "barley", "bean", "lentil", "soybean"]
RULES = ["truncation", "plugin", "RM-CS", "LGO-CS", "CS-shared", "bayesFDR", "interval"]
B = 2000
rng = np.random.default_rng(20261203)


def load():
    fs = [f for e in ("E1", "E2") for f in glob.glob(str(ROOT / f"results/runs/{e}/*/release/*/*/metrics.csv.gz"))]
    d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
    d = d[d.dataset.isin(PLANT)].copy()
    d["design"] = np.where(d.exp == "E1", "random", "newgroup")
    d["unit"] = d.dataset + "|" + d.trait + "|" + d.grouping.astype(str)
    return d


def boot(u):
    u = np.asarray(u, float); u = u[~np.isnan(u)]
    if len(u) == 0:
        return np.nan, np.nan, np.nan
    bs = rng.choice(u, (B, len(u))).mean(1)
    return u.mean(), np.quantile(bs, .025), np.quantile(bs, .975)


def n_cal_groups(grouping, n_groups):
    """Calibration groups of RM-CS, as in experiments.e2_split: targets removed, round(0.7*rest) to training."""
    rest = n_groups - (4 if grouping == "family" else 1)
    return rest - int(round(0.7 * rest))


def main():
    d = load(); a = d[(d.alpha == 0.2) & (d.q == 0.2)]
    part = a[a.rule == "truncation"].drop_duplicates(["design", "unit", "rep"])
    # R01-02 sizes
    rows = []
    for (de, ds), g in list(part.groupby(["design", "dataset"])) + [((de, "all"), g) for de, g in part.groupby("design")]:
        r = dict(design=de, dataset=ds, units=g.unit.nunique(), partitions=len(g))
        for c in ("m", "n_cal", "n_tr", "n_sup"):
            q = g[c].quantile([.1, .5, .9]); r.update({f"{c}_p10": q.iloc[0], f"{c}_median": q.iloc[1], f"{c}_p90": q.iloc[2]})
        r["share_no_superior"] = (g.n_sup == 0).mean()
        rows.append(r)
    pd.DataFrame(rows).to_csv(OUT / "r01_sizes.csv", index=False)
    # R01-02 strata
    a = a.assign(m_bin=pd.cut(a.m, [0, 10, 20, 50, 10 ** 6], labels=["m<=10", "10<m<=20", "20<m<=50", "m>50"]),
                 sup_bin=pd.cut(a.n_sup, [-1, 0, 2, 5, 10 ** 6], labels=["0", "1-2", "3-5", ">5"]))
    rows = []
    for strat in ("m_bin", "sup_bin"):
        for (de, rule, s), g in a[a.rule.isin(RULES)].groupby(["design", "rule", strat], observed=True):
            ne = g[g.nsel > 0]
            rows.append(dict(design=de, rule=rule, stratum=strat, level=str(s), partitions=len(g), units=g.unit.nunique(),
                             fdr=g.fdp.mean(), p_list=(g.nsel > 0).mean(), cfdr=ne.fdp.mean() if len(ne) else np.nan,
                             power=g.power.mean()))
    pd.DataFrame(rows).to_csv(OUT / "r01_strata.csv", index=False)
    # R01-09 dataset weighting
    u = a[a.rule.isin(RULES)].groupby(["design", "rule", "dataset", "unit"]).agg(fdr=("fdp", "mean"), power=("power", "mean")).reset_index()
    us = pd.read_csv(OUT / "unit_summary_E1E2.csv"); us = us[us.dataset.isin(PLANT) & (us.alpha == 0.2) & (us.q == 0.2)]
    us["design"] = np.where(us.exp == "E1", "random", "newgroup"); us["above"] = us.fdr_lo > 0.2
    rows = []
    for (de, rule), g in u.groupby(["design", "rule"]):
        dsm = g.groupby("dataset")[["fdr", "power"]].mean(); dss = dsm.index.values
        bs = []
        for _ in range(B):
            pick = rng.choice(dss, len(dss)); bs.append(dsm.loc[pick].mean().values)
        bs = np.array(bs)
        r = dict(design=de, rule=rule, n_datasets=len(dss), fdr_unit_weighted=g.fdr.mean(), fdr_dataset_weighted=dsm.fdr.mean(),
                 fdr_dw_lo=np.quantile(bs[:, 0], .025), fdr_dw_hi=np.quantile(bs[:, 0], .975),
                 power_unit_weighted=g.power.mean(), power_dataset_weighted=dsm.power.mean())
        uu = us[(us.design == de) & (us.rule == rule)]
        for ds, gg in uu.groupby("dataset"):
            r[f"above_{ds}"] = f"{int(gg.above.sum())}/{len(gg)}"
        rows.append(r)
    pd.DataFrame(rows).to_csv(OUT / "r01_dataset_weighted.csv", index=False)
    # R01-10 calibration groups
    ng = {("rice", "subpop"): 6, ("pine", "family"): 71}
    rows = []
    for (ds, gp), g in a[(a.design == "newgroup") & (a.rule == "RM-CS")].groupby(["dataset", "grouping"]):
        k = ng.get((ds, gp), int(str(gp).replace("km", "")) if str(gp).startswith("km") else np.nan)
        e = boot(g.groupby("unit").fdp.mean())
        rows.append(dict(dataset=ds, grouping=gp, n_groups=k, n_cal_groups=n_cal_groups(gp, k), units=g.unit.nunique(),
                         rmcs_fdr=e[0], lo=e[1], hi=e[2], median_n_cal=g.n_cal.median()))
    pd.DataFrame(rows).to_csv(OUT / "r01_calibration_groups.csv", index=False)
    # R01-12 heritability
    h = a[a.rule == "truncation"].groupby(["design", "dataset", "trait"]).h2.median().reset_index()
    h.to_csv(OUT / "r01_h2_by_trait.csv", index=False)
    hs = h[h.design == "random"].groupby("dataset").h2.agg(["median", "min", "max", "count"]).reset_index()
    hs.to_csv(OUT / "r01_h2_by_dataset.csv", index=False)
    for f in ("r01_sizes", "r01_calibration_groups", "r01_h2_by_dataset", "r01_dataset_weighted"):
        print(f); print(pd.read_csv(OUT / f"{f}.csv").round(3).to_string())


if __name__ == "__main__":
    main()
