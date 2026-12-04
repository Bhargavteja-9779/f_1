#!/usr/bin/env python3
"""Information ceiling for FDR-controlled selection (exploratory, development pool).

For every partition, phenotype y and score s of the candidates are treated as bivariate normal with the
partition's OWN within-candidate correlation rho (the observed predictive ability, i.e. oracle knowledge) and the
partition's own share pi of candidates above c. Under bivariate normality, thresholding the score is the most
powerful selection at any error level (monotone likelihood ratio), so this gives the best achievable
(FDR, power) pair of ANY rule based on that score:
  * marginal oracle: maximise mean power over partitions s.t. mean FDR <= alpha (the same average-over-selections
    error that conformal selection controls; abstaining in unfavourable partitions is allowed);
  * conditional oracle: in each partition separately, the largest list whose expected FDP <= alpha (the error of
    the list in hand).
Compared with the realised power of each rule on the same partitions.
"""
import sys
import numpy as np, pandas as pd
from scipy.stats import norm, multivariate_normal

GRID = np.r_[0.0, np.linspace(0.005, 1.0, 120)]


def curves(rho, pi):
    """Expected FDR and power of selecting the top fraction s of candidates by score, for each s in GRID."""
    rho = float(np.clip(rho, -0.99, 0.99)); a = norm.ppf(1 - pi)
    s = GRID[1:]; t = norm.ppf(1 - s)
    pts = np.column_stack([np.full(len(t), -a), -t])
    tp = multivariate_normal(mean=[0, 0], cov=[[1, rho], [rho, 1]]).cdf(pts)
    tp = np.clip(tp, 0, np.minimum(s, pi))
    fdr = np.r_[0.0, 1 - tp / s]; pw = np.r_[0.0, tp / pi]
    return fdr, pw


def main(f, m=10, rule_for_rho="TRUNC"):
    d = pd.read_csv(f)
    d = d[(d.m == m)]
    key = ["dataset", "trait", "grouping", "target", "rep"]
    base = d[(d.rule == rule_for_rho) & (d.alpha == 0.2)].copy()
    base = base[(base.n_sup > 0) & base.pa.notna()]
    base["pi"] = base.n_sup / base.m_cand
    C = [curves(r, p) for r, p in zip(base.pa, base.pi)]
    F = np.array([c[0] for c in C]); P = np.array([c[1] for c in C])
    out = []
    for a in (0.1, 0.2):
        lo, hi = 0.0, 100.0
        for _ in range(60):                                     # Lagrangian bisection on lambda
            lam = (lo + hi) / 2; j = np.argmax(P - lam * F, 1)
            fdr = F[np.arange(len(j)), j].mean()
            lo, hi = (lam, hi) if fdr > a else (lo, lam)
        j = np.argmax(P - hi * F, 1); sel = np.arange(len(j))
        marg = dict(FDR=F[sel, j].mean(), power=P[sel, j].mean(), p_list=(j > 0).mean())
        jc = np.array([np.max(np.nonzero(F[i] <= a)[0]) for i in range(len(F))])
        cond = dict(FDR=F[sel, jc].mean(), power=P[sel, jc].mean(), p_list=(jc > 0).mean())
        out.append(dict(rule=f"ORACLE-marginal ({rule_for_rho} score)", alpha=a, **marg))
        out.append(dict(rule=f"ORACLE-conditional ({rule_for_rho} score)", alpha=a, **cond))
        keys = base[key]
        for r in ["LGO-CS", "PM-LGO", "PM-LGO-FE", "OFF-LGO", "LOCAL", "PB-FDR", "EB-FDR", "TRUNC"]:
            g = d[(d.rule == r) & (d.alpha == a)].merge(keys, on=key)
            if len(g):
                out.append(dict(rule=r, alpha=a, FDR=g.fdp.mean(), power=g.power.mean(), p_list=(g.nsel > 0).mean()))
    o = pd.DataFrame(out)
    print(f"partitions with >= 1 line above c: {len(base)}; median rho {base.pa.median():.3f}, median pi {base.pi.median():.3f}")
    print(o.round(3).to_string(index=False))
    return o


if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else "results/exploratory/pilot_v1.csv"
    main(f, rule_for_rho="TRUNC"); main(f, rule_for_rho="TRUNC-P")
