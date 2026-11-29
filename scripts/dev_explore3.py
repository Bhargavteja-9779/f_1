#!/usr/bin/env python3
"""EXPLORATORY v3 — development pool only. Score choice for conformal selection: raw GBLUP mean (CS) vs
relatedness-aware standardized margin (CS-z), random and leave-cluster-out, cluster-conditional summaries."""
import sys, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs import data, shift, selection as S
from gscs.models import GBLUP

def ev(sel, y, c):
    return (sel & (y <= c)).sum() / max(sel.sum(), 1), (sel & (y > c)).sum() / max((y > c).sum(), 1), sel.sum()

rows = []
for ds in data.DEV:
    ids, X, Y = data.load(ds); cl = shift.genetic_clusters(X, 5, seed=0)
    for t in data.trait_list(Y)[:6]:
        yv = Y[t].values; ok = ~np.isnan(yv); rng = np.random.default_rng(2); idx = np.nonzero(ok)[0]
        for r in range(30):
            for scen in ["random"] + [f"lco{k}" for k in range(5)]:
                if scen == "random":
                    p = rng.permutation(idx); n = len(p); tr, ca, te = p[: n // 2], p[n // 2: 3 * n // 4], p[3 * n // 4:]
                else:
                    k = int(scen[3:]); te = idx[cl[idx] == k]
                    if len(te) < 20: continue
                    rest = rng.permutation(idx[cl[idx] != k]); tr, ca = rest[: len(rest) * 2 // 3], rest[len(rest) * 2 // 3:]
                m = GBLUP().fit(X[tr], yv[tr]); c = np.quantile(yv[tr], 0.8)
                mc, _, vc = m.predict(X[ca], return_var=True); mt, _, vt = m.predict(X[te], return_var=True)
                for a in (0.1, 0.2):
                    for k2, sel in {"CS": S.cs(yv[ca], mc, mt, c, a), "CS-z": S.cs_z(yv[ca], mc, np.sqrt(vc), mt, np.sqrt(vt), c, a),
                                    "bayesFDR": S.bayes_fdr(mt, vt, c, a)}.items():
                        f, pw, ns = ev(sel, yv[te], c)
                        rows.append(dict(ds=ds, trait=t, scen=scen, rep=r, alpha=a, rule=k2, fdp=f, power=pw, nsel=ns))
df = pd.DataFrame(rows); df.to_csv("results/exploratory/dev_explore_v3.csv", index=False)
df["kind"] = np.where(df.scen == "random", "random", "lco")
print(df.groupby(["kind", "alpha", "rule"])[["fdp", "power", "nsel"]].mean().round(3).to_string())
g = df.groupby(["ds", "trait", "scen", "alpha", "rule"]).agg(fdr=("fdp", "mean"), power=("power", "mean")).reset_index()
g["kind"] = np.where(g.scen == "random", "random", "lco")
print(g.groupby(["kind", "alpha", "rule"]).agg(share_fdr_gt_alpha_plus_0_08=("fdr", lambda x: None), ).to_string() if False else "")
for a in (0.1, 0.2):
    s = g[g.alpha == a]
    print(a, s.groupby(["kind", "rule"]).apply(lambda d: pd.Series({"share_viol": (d.fdr > a + 0.08).mean(), "max_fdr": d.fdr.max(), "mean_power": d.power.mean()})).round(3).to_string())
