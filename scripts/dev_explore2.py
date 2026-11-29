#!/usr/bin/env python3
"""EXPLORATORY v2 — development pool only. Cluster-conditional FDR of conformal selection under
leave-cluster-out, and local-calibration variants (m phenotyped lines of the target cluster)."""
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
        yv = Y[t].values; ok = ~np.isnan(yv); rng = np.random.default_rng(1)
        for tgt in range(5):
            idx = np.nonzero(ok)[0]; tc = idx[cl[idx] == tgt]
            if len(tc) < 30: continue
            for r in range(25):
                rest = rng.permutation(idx[cl[idx] != tgt]); tr, ca = rest[: len(rest) * 2 // 3], rest[len(rest) * 2 // 3:]
                m = GBLUP().fit(X[tr], yv[tr]); c = np.quantile(yv[tr], 0.8)
                tcp = rng.permutation(tc)
                for mloc in (0, 10, 20):
                    loc, te = tcp[:mloc], tcp[mloc:]
                    mu_ca, mu_loc, mu_te = m.predict(X[ca]), m.predict(X[loc]) if mloc else np.zeros(0), m.predict(X[te])
                    for a in (0.1, 0.2):
                        rules = {}
                        if mloc == 0:
                            rules["CS_hist"] = S.cs(yv[ca], mu_ca, mu_te, c, a)
                        else:
                            rules["CS_local"] = S.cs(yv[loc], mu_loc, mu_te, c, a)
                            rules["CS_hist+local"] = S.cs(np.r_[yv[ca], yv[loc]], np.r_[mu_ca, mu_loc], mu_te, c, a)
                        for k, sel in rules.items():
                            f, p, ns = ev(sel, yv[te], c)
                            rows.append(dict(ds=ds, trait=t, cluster=tgt, rep=r, mloc=mloc, alpha=a, rule=k, fdp=f, power=p, nsel=ns,
                                             prev=(yv[te] > c).mean(), bias=(mu_te - yv[te]).mean()))
df = pd.DataFrame(rows); df.to_csv("results/exploratory/dev_explore_v2.csv", index=False)
g = df.groupby(["ds", "trait", "cluster", "alpha", "rule", "mloc"]).agg(fdr=("fdp", "mean"), power=("power", "mean"), prev=("prev", "mean"), bias=("bias", "mean")).reset_index()
print(g.groupby(["alpha", "rule", "mloc"]).agg(mean_fdr=("fdr", "mean"), share_viol=("fdr", lambda x: (x > 0).mean()), max_fdr=("fdr", "max"), p90_fdr=("fdr", lambda x: np.quantile(x, .9)), power=("power", "mean")).round(3).to_string())
a = g[(g.rule == "CS_hist") & (g.alpha == 0.2)]
print("CS_hist alpha=0.2: share of (ds,trait,cluster) with FDR > 0.2+MCerr(0.08):", round((a.fdr > 0.28).mean(), 3))
print(a.sort_values("fdr", ascending=False).head(12).round(3).to_string())
print("corr(fdr, bias) =", round(np.corrcoef(a.fdr, a.bias)[0, 1], 3))
