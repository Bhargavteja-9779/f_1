#!/usr/bin/env python3
"""EXPLORATORY v5 — development pool only. Relationship-matched calibration under group shift.
Groups: k-means genetic clusters with k=10 (all dev datasets) + real groups (pine full-sib families, rice subpopulations).
Per replicate: one target group = candidates. Remaining groups randomly split into training groups and
calibration groups (group-disjoint), plus a 'shared' calibration drawn from training groups' lines (as in v2-v4).
Rules: CS_shared (calibration shares groups with training), CS_gd (group-disjoint calibration),
WBH_r / WCS_r (1-D relatedness weights, on group-disjoint calibration), plugin, truncation, bayesFDR."""
import sys, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gscs import data, shift, selection as S
from gscs.models import GBLUP
ROOT = Path(__file__).resolve().parents[1]

def ev(sel, y, c):
    return (sel & (y <= c)).sum() / max(sel.sum(), 1), (sel & (y > c)).sum() / max((y > c).sum(), 1), sel.sum()

def groupings(ds, ids, X):
    out = {"km10": shift.genetic_clusters(X, 10, seed=0)}
    if ds == "pine":
        g = pd.read_csv(ROOT / "data/groups/pine_family.csv", dtype=str).set_index("line")["group"]
        out["family"] = pd.factorize(g.loc[ids].values)[0]
    if ds == "rice":
        g = pd.read_csv(ROOT / "data/groups/rice_subpopulation.csv", dtype=str).set_index("line")["group"].fillna("NA")
        out["subpop"] = pd.factorize(g.loc[ids].values)[0]
    return out

rows = []
for ds in data.DEV:
    ids, X, Y = data.load(ds)
    for gname, grp in groupings(ds, ids, X).items():
        for t in data.trait_list(Y)[:6]:
            yv = Y[t].values; ok = ~np.isnan(yv); rng = np.random.default_rng(5); idx = np.nonzero(ok)[0]
            G = np.unique(grp[idx])
            # target: groups with >= 20 lines (families: pool 3 random families as one 'new cross set' target)
            for r in range(20):
                if gname == "family":
                    tg = rng.choice(G, 4, replace=False); te = idx[np.isin(grp[idx], tg)]
                else:
                    sizes = {g: (grp[idx] == g).sum() for g in G}; elig = [g for g in G if sizes[g] >= 20]
                    tg = [rng.choice(elig)]; te = idx[np.isin(grp[idx], tg)]
                others = rng.permutation([g for g in G if g not in tg])
                ntr = int(round(0.6 * len(others)))
                trg, cag = others[:ntr], others[ntr:]
                tr_all = idx[np.isin(grp[idx], trg)]; ca_gd = idx[np.isin(grp[idx], cag)]
                tr_all = rng.permutation(tr_all); nsh = len(ca_gd)
                if len(ca_gd) < 20 or len(tr_all) - nsh < 40: continue
                # shared calibration: same number of lines, drawn from training groups (and removed from training)
                ca_sh, tr = tr_all[:nsh], tr_all[nsh:]
                m = GBLUP().fit(X[tr], yv[tr]); c = np.quantile(yv[tr], 0.8)
                mt, _, vt = m.predict(X[te], return_var=True)
                mgd = m.predict(X[ca_gd]); msh = m.predict(X[ca_sh])
                rgd = shift.relatedness_to_training(X[tr], X[ca_gd]); rte = shift.relatedness_to_training(X[tr], X[te])
                wc, wt = shift.scalar_density_ratio_weights(rgd, rte)
                for a in (0.1, 0.2):
                    rules = {"CS_shared": S.cs(yv[ca_sh], msh, mt, c, a), "CS_gd": S.cs(yv[ca_gd], mgd, mt, c, a),
                             "WBH_r": S.wbh(yv[ca_gd], mgd, mt, c, a, wc, wt), "WCS_r": S.wcs(yv[ca_gd], mgd, mt, c, a, wc, wt),
                             "plugin": S.plugin(mt, c), "trunc": S.truncation(mt, 0.2), "bayesFDR": S.bayes_fdr(mt, vt, c, a)}
                    for k, sel in rules.items():
                        f, p, ns = ev(sel, yv[te], c)
                        rows.append(dict(ds=ds, grouping=gname, trait=t, target="|".join(map(str, tg)), rep=r, alpha=a, rule=k,
                                         fdp=f, power=p, nsel=ns, m=len(te), ncal=len(ca_gd)))
            print(ds, gname, t, flush=True)
df = pd.DataFrame(rows); df.to_csv(ROOT / "results/exploratory/dev_explore_v5.csv", index=False)
