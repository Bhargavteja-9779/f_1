#!/usr/bin/env python3
"""EXPLORATORY v4 — development pool only. Anchored conformal selection (ACS) under leave-cluster-out.
ACS: in every group (each calibration cluster and the target cluster) m anchor lines are phenotyped and used
only to estimate the group's prediction offset b_g = mean(y - mu) over anchors; calibration scores and
candidate scores use mu + b_g. Compared with CS_hist, CS_local, and RT (retrain GBLUP with target anchors)."""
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
        yv = Y[t].values; ok = ~np.isnan(yv); rng = np.random.default_rng(4); idx = np.nonzero(ok)[0]
        for tgt in range(5):
            tc = idx[cl[idx] == tgt]
            if len(tc) < 30: continue
            for r in range(25):
                rest = rng.permutation(idx[cl[idx] != tgt]); tr, ca = rest[: len(rest) // 2], rest[len(rest) // 2:]
                m = GBLUP().fit(X[tr], yv[tr]); c = np.quantile(yv[tr], 0.8)
                mu_ca = m.predict(X[ca]); tcp = rng.permutation(tc)
                for mloc in (5, 10, 20):
                    loc, te = tcp[:mloc], tcp[mloc:]
                    mu_loc, mu_te = m.predict(X[loc]), m.predict(X[te])
                    b_t = (yv[loc] - mu_loc).mean()
                    # anchors in each calibration cluster
                    keep, adj = [], []
                    for g in np.unique(cl[ca]):
                        gi = ca[cl[ca] == g]
                        if len(gi) <= mloc + 2: continue
                        gi = rng.permutation(gi); anc, rem = gi[:mloc], gi[mloc:]
                        bg = (yv[anc] - m.predict(X[anc])).mean()
                        keep.append(rem); adj.append(m.predict(X[rem]) + bg)
                    keep = np.concatenate(keep); mu_keep = np.concatenate(adj)
                    m2 = GBLUP().fit(X[np.r_[tr, loc]], yv[np.r_[tr, loc]])
                    for a in (0.1, 0.2):
                        rules = {"CS_hist": S.cs(yv[ca], mu_ca, mu_te, c, a),
                                 "CS_local": S.cs(yv[loc], mu_loc, mu_te, c, a),
                                 "ACS": S.cs(yv[keep], mu_keep, mu_te + b_t, c, a),
                                 "RT": S.cs(yv[ca], m2.predict(X[ca]), m2.predict(X[te]), c, a)}
                        for k, sel in rules.items():
                            f, p, ns = ev(sel, yv[te], c)
                            rows.append(dict(ds=ds, trait=t, cluster=tgt, rep=r, mloc=mloc, alpha=a, rule=k, fdp=f, power=p, nsel=ns))
        print(ds, t, flush=True)
df = pd.DataFrame(rows); df.to_csv("results/exploratory/dev_explore_v4.csv", index=False)
g = df.groupby(["ds", "trait", "cluster", "alpha", "rule", "mloc"]).agg(fdr=("fdp", "mean"), power=("power", "mean")).reset_index()
out = g.groupby(["alpha", "rule", "mloc"]).apply(lambda d: pd.Series({"mean_fdr": d.fdr.mean(), "share_viol": (d.fdr > d.alpha.iloc[0] + 0.08).mean(),
      "p90_fdr": d.fdr.quantile(.9), "max_fdr": d.fdr.max(), "power": d.power.mean()})).round(3)
print(out.to_string())
