#!/usr/bin/env python3
"""Sensitivity analysis S1 (PREREGISTRATION Deviation 4): two-stage (dataset, then unit) bootstrap of pooled FDR/power.
Input: results/<scope>/unit_summary_E1E2.csv. Output: results/<scope>/sensitivity_S1.csv.
Point estimate = mean over units (identical to the primary analysis); only the CI changes.
Validity under S1 re-applies the pre-registered criterion with the S1 upper limit."""
import argparse
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
B = 2000


def two_stage(df, col, rng):
    dsets = df.dataset.unique(); by = {d: df[df.dataset == d][col].values for d in dsets}
    est = []
    for _ in range(B):
        pick = rng.choice(dsets, len(dsets))
        vals = np.concatenate([rng.choice(by[d], len(by[d])) for d in pick])
        est.append(np.nanmean(vals))
    return float(np.quantile(est, .025)), float(np.quantile(est, .975))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--scope", default="release"); a = ap.parse_args()
    u = pd.read_csv(ROOT / "results" / a.scope / "unit_summary_E1E2.csv")
    if a.scope == "release":   # Deviation 8: primary pool = plant datasets (pig and oyster are external checks)
        u = u[~u.dataset.isin(["pig", "oyster"])]
    u = u[(u.q == 0.2) & (u.model == "GBLUP")]
    rng = np.random.default_rng(20261201); rows = []
    for (exp, rule, alpha), g in u.groupby(["exp", "rule", "alpha"]):
        lo, hi = two_stage(g, "fdr", rng); plo, phi = two_stage(g, "power", rng)
        f = g.fdr.mean(); share = (g.fdr_lo > alpha).mean()
        rows.append(dict(exp=exp, rule=rule, alpha=alpha, units=len(g), datasets=g.dataset.nunique(), fdr=f, fdr_lo_s1=lo, fdr_hi_s1=hi,
                         power=g.power.mean(), power_lo_s1=plo, power_hi_s1=phi,
                         valid_s1=bool(f <= alpha and hi <= alpha + 0.02 and share <= 0.05)))
    out = pd.DataFrame(rows); out.to_csv(ROOT / "results" / a.scope / "sensitivity_S1.csv", index=False)
    print(out[(out.alpha.isin([0.1, 0.2]))].round(3).to_string())


if __name__ == "__main__":
    main()
