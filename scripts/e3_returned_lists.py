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
rows = []
for (design, rule, a), g in u.groupby(["design", "rule", "alpha"]):
    if rule not in ("RM-CS", "LGO-CS"):
        continue
    agg = g.groupby("cl")[["w", "wc"]].sum()
    est = agg.wc.sum() / agg.w.sum() if agg.w.sum() > 0 else np.nan
    rng = np.random.default_rng(20261202); bs = []
    W, C = agg.w.to_numpy(), agg.wc.to_numpy()
    for _ in range(2000):
        i = rng.integers(0, len(agg), len(agg))
        if W[i].sum() > 0:
            bs.append(C[i].sum() / W[i].sum())
    rows.append(dict(design=design, rule=rule, alpha=a, groups=len(agg), evaluations=len(g),
                     nonempty_replicates=int(g.w.sum()), replicates=int(g.n_rep.sum()), cfdr=est,
                     cfdr_lo=np.quantile(bs, 0.025) if bs else np.nan, cfdr_hi=np.quantile(bs, 0.975) if bs else np.nan))
out = pd.DataFrame(rows)
out.to_csv(R / "e3_returned_lists.csv", index=False)
print(out.round(3).to_string(index=False))
