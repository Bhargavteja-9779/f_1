#!/usr/bin/env python3
"""Post hoc (Amendment 3, internal review item R00-12). Release scope, no new runs.
Pooled FDR of returned lists (conditional FDP) in the E3 new-group experiment, for historical (LGO-CS, RM-CS) and local
calibration (m = 10, 20), seven plant datasets, q = 0.2. The pooled value weights each evaluation (group x trait x grouping)
by its number of non-empty replicates; 95% intervals come from a cluster bootstrap over distinct target groups (2,000 resamples).
Output: results/release/e3_returned_lists.csv"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gscs import data  # noqa: E402

R = ROOT / "results" / "release"
PLANT = list(data.DEV) + [d for d in data.LOCKED if d != "maize"]
u = pd.read_csv(R / "unit_summary_E3.csv", low_memory=False)
u = u[(u.q == 0.2) & u.alpha.isin([0.1, 0.2]) & u.dataset.isin(PLANT)].copy()
u["w"] = (1 - u.prop_empty) * u.n_rep
u["wc"] = u.w * u.cfdp.fillna(0)
u["cl"] = u.dataset + "|" + u.grouping + "|" + u.target.astype(str)
KEYS = ["dataset", "trait", "grouping", "target"]


def summarise(g, label, design, a, seed=20261202):
    """Pooled FDR of returned lists (weighted by non-empty replicates) and mean power, cluster bootstrap over target groups."""
    g = g.assign(p=g.power)
    agg = g.groupby("cl").agg(w=("w", "sum"), wc=("wc", "sum"), ps=("p", "sum"), pn=("p", "count"))
    W, C, PS, PN = (agg[c].to_numpy() for c in ("w", "wc", "ps", "pn"))
    rng = np.random.default_rng(seed); bc, bp = [], []
    for _ in range(2000):
        i = rng.integers(0, len(agg), len(agg))
        if W[i].sum() > 0:
            bc.append(C[i].sum() / W[i].sum())
        bp.append(PS[i].sum() / PN[i].sum())
    return dict(design=design, rule=label, alpha=a, groups=len(agg), evaluations=len(g), nonempty_replicates=int(g.w.sum()),
                replicates=int(g.n_rep.sum()), cfdr=C.sum() / W.sum() if W.sum() > 0 else np.nan,
                cfdr_lo=np.quantile(bc, .025) if bc else np.nan, cfdr_hi=np.quantile(bc, .975) if bc else np.nan,
                power=PS.sum() / PN.sum(), power_lo=np.quantile(bp, .025), power_hi=np.quantile(bp, .975))


rows = []
for (design, rule, a), g in u.groupby(["design", "rule", "alpha"]):
    if rule not in ("RM-CS", "LGO-CS"):
        continue
    rows.append(summarise(g, rule, design, a))
# matched comparison (review R00-12): LGO-CS restricted to the group x trait evaluations each local design covers
for m_ in ("local10", "local20"):
    for a in (0.1, 0.2):
        loc = u[(u.design == m_) & (u.rule == "RM-CS") & (u.alpha == a)]
        lgo = u[(u.design == "newgroup") & (u.rule == "LGO-CS") & (u.alpha == a)].merge(loc[KEYS], on=KEYS)
        rows.append(summarise(lgo, f"LGO-CS on {m_} evaluations", m_, a))
out = pd.DataFrame(rows)
out.to_csv(R / "e3_returned_lists.csv", index=False)
print(out.round(3).to_string(index=False))
