#!/usr/bin/env python3
"""EXPLORATORY (pre-registration design check) — development pool only, never locked lines/datasets.
Estimates FDR/power of selection rules under random and leave-cluster-out scenarios with GBLUP scores."""
import sys, json, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs import data, shift, selection as S
from gscs.models import GBLUP

def fdp_pow(sel, y, c):
    tp = (sel & (y > c)).sum(); fp = (sel & (y <= c)).sum()
    return fp / max(sel.sum(), 1), tp / max((y > c).sum(), 1), sel.sum()

def run(ds, reps=40, q=0.2, alphas=(0.1, 0.2), seed=0, ntraits=6):
    ids, X, Y = data.load(ds)
    traits = data.trait_list(Y)[:ntraits]
    P = shift.pcs(X, 10); cl = shift.genetic_clusters(X, 5, seed=0)
    rows = []
    rng = np.random.default_rng(seed)
    for t in traits:
        ok = ~Y[t].isna().values; yv = Y[t].values
        for r in range(reps):
            for scen in ("random", "lco"):
                idx = np.nonzero(ok)[0]
                if scen == "random":
                    perm = rng.permutation(idx); n = len(perm)
                    tr, ca, te = perm[: n // 2], perm[n // 2: 3 * n // 4], perm[3 * n // 4:]
                else:
                    tgt = rng.integers(5)
                    te = idx[cl[idx] == tgt]; rest = rng.permutation(idx[cl[idx] != tgt])
                    tr, ca = rest[: len(rest) * 2 // 3], rest[len(rest) * 2 // 3:]
                    if len(te) < 15: continue
                m = GBLUP().fit(X[tr], yv[tr])
                c = np.quantile(yv[tr], 1 - q)
                mu_ca = m.predict(X[ca]); mu_te, vg, vy = m.predict(X[te], return_var=True)
                wc, wt = shift.density_ratio_weights(P[ca], P[te])
                for a in alphas:
                    rules = {"plugin": S.plugin(mu_te, c), "trunc": S.truncation(mu_te, q),
                             "interval": S.interval_rule(mu_te, vy, c, a), "bayesFDR": S.bayes_fdr(mu_te, vy, c, a),
                             "CS": S.cs(yv[ca], mu_ca, mu_te, c, a),
                             "WCS": S.wcs(yv[ca], mu_ca, mu_te, c, a, wc, wt), "WBH": S.wbh(yv[ca], mu_ca, mu_te, c, a, wc, wt)}
                    for k, sel in rules.items():
                        f, p, ns = fdp_pow(sel, yv[te], c)
                        rows.append(dict(ds=ds, trait=t, rep=r, scen=scen, alpha=a, rule=k, fdp=f, power=p, nsel=ns,
                                         prev=(yv[te] > c).mean(), m=len(te)))
    return pd.DataFrame(rows)

if __name__ == "__main__":
    df = pd.concat([run(d) for d in data.DEV])
    df.to_csv("results/exploratory/dev_explore_v1.csv", index=False)
    g = df.groupby(["scen", "alpha", "rule"])[["fdp", "power", "nsel", "prev"]].mean().round(3)
    print(g.to_string())
    print(df.groupby(["ds", "scen", "alpha", "rule"])["fdp"].mean().unstack("rule").round(3).to_string())
