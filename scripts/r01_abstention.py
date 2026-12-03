"""R01-04 (post hoc): is abstention informative? Treat "the rule returns a list" as a group-level go/no-go test for
"the candidate group contains at least k superior lines" (k = 1, 3). Release E2, plant datasets, alpha = 0.2, q = 0.2.

The plug-in rule returns a list exactly when the largest predicted value exceeds c, so its row is the baseline
"max predicted value above the threshold". Intervals: bootstrap over units (2,000 resamples) of unit-level rates.
Output: results/release/r01_abstention.csv
"""
import glob
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PLANT = ["wheatG", "rice", "pine", "barley", "bean", "lentil", "soybean"]
RULES = ["LGO-CS", "CS-shared", "RM-CS", "bayesFDR", "plugin"]
rng = np.random.default_rng(20261204); B = 2000

fs = glob.glob(str(ROOT / "results/runs/E2/*/release/*/*/metrics.csv.gz"))
d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
d = d[d.dataset.isin(PLANT) & (d.alpha == 0.2) & (d.q == 0.2) & d.rule.isin(RULES)].copy()
d["unit"] = d.dataset + "|" + d.trait + "|" + d.grouping.astype(str)
d["go"] = d.nsel > 0


def stats(g, k):
    pos = g.n_sup >= k
    tp = (g.go & pos).sum(); fn = (~g.go & pos).sum(); fp = (g.go & ~pos).sum(); tn = (~g.go & ~pos).sum()
    sens = tp / max(tp + fn, 1); spec = tn / max(tn + fp, 1); ppv = tp / max(tp + fp, 1)
    return np.array([sens, spec, sens + spec - 1, ppv, pos.mean(), g.go.mean()])


rows = []
names = ["sensitivity", "specificity", "youden", "ppv", "base_rate", "p_list"]
for rule, g in d.groupby("rule"):
    units = g.unit.unique(); by = {u: x for u, x in g.groupby("unit")}
    for k in (1, 3):
        est = stats(g, k)
        bs = np.array([stats(pd.concat([by[u] for u in rng.choice(units, len(units))]), k) for _ in range(B)])
        lo, hi = np.nanquantile(bs, .025, axis=0), np.nanquantile(bs, .975, axis=0)
        r = dict(rule=rule, k=k, partitions=len(g), units=len(units))
        for i, n in enumerate(names):
            r[n] = est[i]; r[n + "_lo"] = lo[i]; r[n + "_hi"] = hi[i]
        rows.append(r)
out = pd.DataFrame(rows); out.to_csv(ROOT / "results/release/r01_abstention.csv", index=False)
print(out[["rule", "k", "sensitivity", "specificity", "youden", "youden_lo", "youden_hi", "ppv", "base_rate", "p_list"]].round(3).to_string())
