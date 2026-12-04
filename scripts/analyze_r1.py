"""Analysis of the post hoc experiments for review R01 (Amendments 4 and 5), using the pre-registered unit summary and
pooling (scripts/analyze.py: unit bootstrap 2,000 resamples, same validity criterion).

E9 (desirable trait direction): pooled by design x rule x alpha x q, for all directed traits and for direction -1 only.
E10 (GBLUP vs GBLUP-PC): pooled by design x model x rule x alpha x q; predictive ability (Pearson, Spearman) per model;
  E2 partition-level Spearman correlation of FDP with the target group's relative phenotypic mean, by model and rule.
Plant datasets only for pooling. Usage: python scripts/analyze_r1.py [dev|release]
"""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "scripts"))
from analyze import unit_summary, pooled

scope = sys.argv[1] if len(sys.argv) > 1 else "dev"
OUT = ROOT / "results" / scope
PLANT = ["wheatG", "rice", "pine", "barley", "bean", "lentil", "soybean"]
MAIN = ["truncation", "plugin", "RM-CS", "LGO-CS", "CS-shared", "bayesFDR", "interval", "hCe", "hCe-U"]


def load(exp):
    fs = glob.glob(str(ROOT / f"results/runs/{exp}/*/{scope}/*/*/metrics.csv.gz"))
    if not fs:
        return pd.DataFrame()
    d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
    d = d[d.dataset.isin(PLANT) & d.rule.isin(MAIN)].copy()
    d["grouping"] = d.grouping.fillna("none").astype(str)
    return d


def e9():
    d = load("E9")
    if d.empty:
        return
    dirs = pd.read_csv(ROOT / "data/trait_direction.csv")[["dataset", "trait", "direction"]]
    d = d.merge(dirs, on=["dataset", "trait"])
    rng = np.random.default_rng(20261203)
    us = unit_summary(d, ["design", "dataset", "trait", "grouping", "direction", "rule", "alpha", "q"], rng)
    us.to_csv(OUT / "unit_summary_E9.csv", index=False)
    p_all = pooled(us, ["design", "rule", "alpha", "q"], rng).assign(traits="all directed")
    p_neg = pooled(us[us.direction == -1], ["design", "rule", "alpha", "q"], rng).assign(traits="direction -1")
    out = pd.concat([p_all, p_neg]); out.to_csv(OUT / "pooled_E9.csv", index=False)
    pa = d[d.rule == "truncation"].drop_duplicates(["design", "dataset", "trait", "grouping", "rep"])
    print("E9", scope, "units", us[["design", "dataset", "trait", "grouping"]].drop_duplicates().groupby("design").size().to_dict())
    print(out[(out.alpha == 0.2) & (out.q == 0.2)][["traits", "design", "rule", "units", "fdr", "fdr_hi", "power", "share_units_ci_above_alpha", "valid", "cfdr"]].round(3).to_string())
    return pa.pa.mean()


def e10():
    d = load("E10")
    if d.empty:
        return
    rng = np.random.default_rng(20261205)
    us = unit_summary(d, ["design", "dataset", "trait", "grouping", "model", "rule", "alpha", "q"], rng)
    us.to_csv(OUT / "unit_summary_E10.csv", index=False)
    p = pooled(us, ["design", "model", "rule", "alpha", "q"], rng); p.to_csv(OUT / "pooled_E10.csv", index=False)
    # predictive ability on candidates (one value per partition), unit means then pooled with unit bootstrap
    t = d[d.rule == "truncation"].drop_duplicates(["design", "model", "dataset", "trait", "grouping", "rep"])
    rows = []
    for (de, mo), g in t.groupby(["design", "model"]):
        u = g.groupby(["dataset", "trait", "grouping"])[["pa", "pa_s"]].mean()
        for c in ("pa", "pa_s"):
            v = u[c].dropna().values; bs = rng.choice(v, (2000, len(v))).mean(1)
            rows.append(dict(design=de, model=mo, measure="pearson" if c == "pa" else "spearman", units=len(v),
                             mean=v.mean(), lo=np.quantile(bs, .025), hi=np.quantile(bs, .975)))
    for (de, mo, ds), g in t.groupby(["design", "model", "dataset"]):
        rows.append(dict(design=de, model=mo, measure=f"pearson {ds}", units=g.groupby(["trait", "grouping"]).ngroups,
                         mean=g.groupby(["trait", "grouping"]).pa.mean().mean(), lo=np.nan, hi=np.nan))
    pd.DataFrame(rows).to_csv(OUT / "e10_predictive_ability.csv", index=False)
    # dependence of FDP on the target group's relative mean (E2 partitions, alpha = q = 0.2)
    s = d[(d.design == "newgroup") & (d.alpha == 0.2) & (d.q == 0.2) & d["shift"].notna()]
    rows = []
    for (mo, ru), g0 in s.groupby(["model", "rule"]):
        g = g0[g0.nsel > 0]
        rho = spearmanr(g["shift"], g.fdp).statistic if len(g) > 10 else np.nan
        rho_all = spearmanr(g0["shift"], g0.fdp).statistic   # empty lists count as FDP 0, as in the FDR
        rows.append(dict(model=mo, rule=ru, partitions=len(g0), partitions_with_list=len(g), spearman_fdp_shift_all=rho_all,
                         spearman_fdp_shift_returned=rho,
                         fdr_upper_third_shift=float((s[(s.model == mo) & (s.rule == ru) & (s["shift"] >= s["shift"].quantile(2 / 3))].fdp).mean())))
    pd.DataFrame(rows).to_csv(OUT / "e10_shift_dependence.csv", index=False)
    print("E10", scope)
    print(p[(p.alpha == 0.2) & (p.q == 0.2)][["design", "model", "rule", "units", "fdr", "fdr_hi", "power", "share_units_ci_above_alpha", "valid", "cfdr"]].round(3).to_string())
    print(pd.read_csv(OUT / "e10_predictive_ability.csv").round(3).to_string())
    print(pd.read_csv(OUT / "e10_shift_dependence.csv").round(3).to_string())


def e11():
    """Amendment 6 (dev only): fixed 20% candidate cohort vs a cohort re-drawn in every partition."""
    if scope != "dev":
        return
    d = load("E11")
    if d.empty:
        return
    rng = np.random.default_rng(20261207)
    us = unit_summary(d, ["design", "dataset", "trait", "grouping", "rule", "alpha", "q"], rng)
    us.to_csv(OUT / "unit_summary_E11.csv", index=False)
    p = pooled(us, ["design", "rule", "alpha", "q"], rng); p.to_csv(OUT / "pooled_E11.csv", index=False)
    print("E11", scope, "units", us[["design", "dataset", "trait"]].drop_duplicates().groupby("design").size().to_dict())
    print(p[(p.alpha == 0.2) & (p.q == 0.2)][["design", "rule", "units", "fdr", "fdr_hi", "share_units_ci_above_alpha", "valid", "cfdr"]].round(3).to_string())


def e12():
    """Amendment 7: hCe / hCe-U (Lee & Ren 2025) and the simultaneous FDP bound (delta = 0.1)."""
    d = load("E12")
    if d.empty:
        return
    rng = np.random.default_rng(20261208)
    us = unit_summary(d, ["design", "dataset", "trait", "grouping", "rule", "alpha", "q"], rng)
    us.to_csv(OUT / "unit_summary_E12.csv", index=False)
    p = pooled(us, ["design", "rule", "alpha", "q"], rng); p.to_csv(OUT / "pooled_E12.csv", index=False)
    r = d[d.nsel > 0].copy(); r["covered"] = r.fdp <= r.fdp_bound + 1e-12
    rows = []
    for (de, ru, a, q), g in r.groupby(["design", "rule", "alpha", "q"]):
        u = g.groupby(["dataset", "trait", "grouping"]).covered.mean().values
        bs = rng.choice(u, (2000, len(u))).mean(1)
        rows.append(dict(design=de, rule=ru, alpha=a, q=q, lists=len(g), units=len(u), coverage=float(u.mean()),
                         coverage_lo=np.quantile(bs, .025), coverage_hi=np.quantile(bs, .975),
                         coverage_lists=float(g.covered.mean()), median_bound=float(g.fdp_bound.median()),
                         median_fdp=float(g.fdp.median())))
    pd.DataFrame(rows).to_csv(OUT / "e12_fdp_bound.csv", index=False)
    print("E12", scope)
    print(p[(p.alpha == 0.2) & (p.q == 0.2)][["design", "rule", "units", "fdr", "fdr_hi", "power", "share_units_ci_above_alpha", "valid", "cfdr", "prop_empty"]].round(3).to_string())
    x = pd.DataFrame(rows); print(x[(x.alpha == 0.2) & (x.q == 0.2)].round(3).to_string())


if __name__ == "__main__":
    for f in sys.argv[2:] or ["e9", "e10", "e11", "e12"]:
        globals()[f]()
