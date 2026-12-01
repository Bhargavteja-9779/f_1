#!/usr/bin/env python3
"""Amendment 3, A3.2 (post hoc re-analysis requested by editorial review R00). Release scope, no new runs.

Outputs (results/release/):
  strata_E1E2.csv        primary endpoints by stratum: all, plant-only, development-dataset lines, independent locked datasets
                         (unit bootstrap and two-stage dataset->unit bootstrap; marginal FDR, conditional FDR, P(non-empty), power)
  paired_E2_twostage.csv paired power differences with unit- and dataset-level resampling + Hodges-Lehmann estimate
  e3_groups.csv          E3 at the level of distinct target groups (traits averaged within group); matched local vs LGO
  unit_count_stability.csv  number of units whose unit CI lies above alpha, across 20 bootstrap seeds
"""
import itertools, json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gscs import data  # noqa: E402

R = ROOT / "results" / "release"
B = 2000
RULES = ["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "interval", "plugin", "truncation"]
PLANTS_DEV = list(data.DEV)
PLANTS_IND = [d for d in data.LOCKED if d != "maize"]
ANIMALS = list(data.EXTERNAL)
STRATA = {"all": PLANTS_DEV + PLANTS_IND + ANIMALS, "plant": PLANTS_DEV + PLANTS_IND,
          "devlines": PLANTS_DEV, "independent": PLANTS_IND}


def boot(x, rng, b=B):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) == 0:
        return np.nan, np.nan, np.nan
    bs = rng.choice(x, (b, len(x))).mean(1)
    return float(x.mean()), float(np.quantile(bs, .025)), float(np.quantile(bs, .975))


def boot2(df, col, rng, b=B):
    """Two-stage bootstrap: resample datasets, then units within each drawn dataset; mean over units."""
    g = {k: v[col].dropna().to_numpy() for k, v in df.groupby("dataset")}
    g = {k: v for k, v in g.items() if len(v)}
    keys = list(g)
    if len(keys) < 2:
        return np.nan, np.nan
    out = np.empty(b)
    for i in range(b):
        ks = rng.choice(keys, len(keys))
        vals = np.concatenate([rng.choice(g[k], len(g[k])) for k in ks])
        out[i] = vals.mean()
    return float(np.quantile(out, .025)), float(np.quantile(out, .975))


def strata(u, rng):
    rows = []
    u = u[(u.q == 0.2) & u.alpha.isin([0.1, 0.2]) & u.rule.isin(RULES)]
    for (exp, rule, a), g0 in u.groupby(["exp", "rule", "alpha"]):
        for s, dsets in STRATA.items():
            g = g0[g0.dataset.isin(dsets)]
            if g.empty:
                continue
            f = boot(g.fdr, rng); p = boot(g.power, rng); cf = boot(g.cfdp, rng)
            f2 = boot2(g, "fdr", rng); cf2 = boot2(g, "cfdp", rng); p2 = boot2(g, "power", rng)
            rows.append(dict(exp=exp, rule=rule, alpha=a, stratum=s, units=len(g), datasets=g.dataset.nunique(),
                             fdr=f[0], fdr_lo=f[1], fdr_hi=f[2], fdr_lo2=f2[0], fdr_hi2=f2[1],
                             share_units_ci_above_alpha=float((g.fdr_lo > a).mean()),
                             p_nonempty=float(1 - g.prop_empty.mean()), cfdr=cf[0], cfdr_lo=cf[1], cfdr_hi=cf[2],
                             cfdr_lo2=cf2[0], cfdr_hi2=cf2[1], units_nonempty=int(g.cfdp.notna().sum()),
                             power=p[0], power_lo=p[1], power_hi=p[2], power_lo2=p2[0], power_hi2=p2[1]))
    return pd.DataFrame(rows)


def hodges_lehmann(x):
    x = np.asarray(x, float); i, j = np.triu_indices(len(x))
    return float(np.median((x[i] + x[j]) / 2))


def paired(raw, rng):
    d = raw[(raw.exp == "E2") & (raw.q == 0.2) & raw.dataset.isin(STRATA["plant"])]   # Deviation 8: plant pool
    keys = ["dataset", "trait", "grouping", "rep"]
    out = []
    for a, (r1, r2) in itertools.product([0.1, 0.2], [("LGO-CS", "bayesFDR"), ("LGO-CS", "RM-CS"), ("LGO-CS", "CS-shared")]):
        x = d[(d.alpha == a) & (d.rule == r1)].set_index(keys).power
        y = d[(d.alpha == a) & (d.rule == r2)].set_index(keys).power
        j = pd.concat([x.rename("a"), y.rename("b")], axis=1).dropna()
        u = (j.a - j.b).groupby(level=[0, 1, 2]).mean().rename("diff").reset_index()
        hl = hodges_lehmann(u["diff"])
        bs = [hodges_lehmann(rng.choice(u["diff"].values, len(u))) for _ in range(500)]
        m, lo, hi = boot(u["diff"], rng); lo2, hi2 = boot2(u, "diff", rng)
        out.append(dict(alpha=a, comparison=f"{r1} - {r2}", units=len(u), datasets=u.dataset.nunique(), hl=hl,
                        hl_lo=float(np.quantile(bs, .025)), hl_hi=float(np.quantile(bs, .975)), mean=m, mean_lo=lo, mean_hi=hi,
                        mean_lo2=lo2, mean_hi2=hi2))
    return pd.DataFrame(out)


def e3_groups():
    u = pd.read_csv(R / "unit_summary_E3.csv", low_memory=False)
    u = u[(u.q == 0.2) & u.alpha.isin([0.1, 0.2]) & u.dataset.isin(STRATA["plant"])]   # Deviation 8: plant pool
    rows = []
    for (design, rule, a), g in u.groupby(["design", "rule", "alpha"]):
        gg = g.groupby(["dataset", "grouping", "target"]).agg(fdr=("fdr", "mean"), power=("power", "mean"),
                                                             p_nonempty=("prop_empty", lambda s: 1 - s.mean()))
        ever = g[g.prop_empty < 1]
        rows.append(dict(design=design, rule=rule, alpha=a, evaluations=len(g), groups=len(gg),
                         share_groups_fdr_above_alpha=float((gg.fdr > a).mean()), share_eval_fdr_above_alpha=float((g.fdr > a).mean()),
                         share_eval_never_selecting=float((g.prop_empty == 1).mean()), evals_ever_selecting=len(ever),
                         share_ever_selecting_fdr_above_alpha=float((ever.fdr > a).mean()) if len(ever) else np.nan,
                         share_ever_selecting_cfdp_above_alpha=float((ever.cfdp > a).mean()) if len(ever) else np.nan,
                         mean_power=float(g.power.mean()), median_power=float(g.power.median()), p_nonempty=float(1 - g.prop_empty.mean()),
                         scope="all evaluations"))
    # matched comparison: LGO-CS on exactly the (group, trait) evaluations that local calibration could be run on
    for m_ in ("local10", "local20"):
        for a in (0.1, 0.2):
            loc = u[(u.design == m_) & (u.rule == "RM-CS") & (u.alpha == a)]
            k = ["dataset", "trait", "grouping", "target"]
            lgo = u[(u.design == "newgroup") & (u.rule == "LGO-CS") & (u.alpha == a)].merge(loc[k], on=k)
            for name, g in ((f"LGO-CS on {m_} evaluations", lgo), (f"{m_} RM-CS", loc)):
                rows.append(dict(design=m_, rule=name, alpha=a, evaluations=len(g), groups=g.groupby(["dataset", "grouping", "target"]).ngroups,
                                 share_eval_fdr_above_alpha=float((g.fdr > a).mean()), mean_power=float(g.power.mean()),
                                 median_power=float(g.power.median()), p_nonempty=float(1 - g.prop_empty.mean()),
                                 share_eval_never_selecting=float((g.prop_empty == 1).mean()), scope="matched evaluations"))
    return pd.DataFrame(rows)


def unit_count_stability(raw, dsets=None):
    d = raw[(raw.exp == "E2") & (raw.q == 0.2) & (raw.alpha == 0.2) & raw.rule.isin(["LGO-CS", "CS-shared", "RM-CS"])]
    if dsets is not None:
        d = d[d.dataset.isin(dsets)]
    units = {k: g.fdp.to_numpy() for k, g in d.groupby(["rule", "dataset", "trait", "grouping"])}
    out = []
    for seed in range(20):
        rng = np.random.default_rng(1000 + seed); cnt = {}
        for (rule, *_), x in units.items():
            lo = np.quantile(rng.choice(x, (B, len(x))).mean(1), .025)
            cnt[rule] = cnt.get(rule, 0) + int(lo > 0.2)
        for rule, c in cnt.items():
            n = sum(1 for k in units if k[0] == rule)
            out.append(dict(seed=seed, rule=rule, units=n, units_ci_above_alpha=c, share=c / n, allowed=int(np.floor(0.05 * n))))
    return pd.DataFrame(out)


def main():
    rng = np.random.default_rng(20261203)
    u = pd.read_csv(R / "unit_summary_E1E2.csv", low_memory=False)
    raw = pd.read_csv(R / "raw_results_E1E2.csv.gz", usecols=["exp", "rule", "alpha", "q", "fdp", "power", "dataset", "trait", "grouping", "rep"])
    strata(u, rng).to_csv(R / "strata_E1E2.csv", index=False)
    paired(raw, rng).to_csv(R / "paired_E2_twostage.csv", index=False)
    e3_groups().to_csv(R / "e3_groups.csv", index=False)
    s = pd.concat([unit_count_stability(raw).assign(pool="all"), unit_count_stability(raw, STRATA["plant"]).assign(pool="plant")])
    s.to_csv(R / "unit_count_stability.csv", index=False)
    summ = s.groupby(["pool", "rule"]).agg(min=("units_ci_above_alpha", "min"), median=("units_ci_above_alpha", "median"),
                                          max=("units_ci_above_alpha", "max"), units=("units", "first"), allowed=("allowed", "first"))
    out = {f"{k[0]}|{k[1]}": v for k, v in summ.to_dict("index").items()}
    (R / "revision_r00_summary.json").write_text(json.dumps({"unit_count_stability_E2_a0.2": out}, indent=1))
    print(summ)


if __name__ == "__main__":
    main()
