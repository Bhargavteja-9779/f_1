"""Post hoc (review R00-01): distribution of the size of returned (non-empty) lists, locked data, plant pool, q = 0.2.
Reads committed release metrics; no locked data are opened. Output: results/release/list_sizes.csv"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "src"))
from analyze import load  # noqa: E402
from gscs import data  # noqa: E402


def main():
    raw = load("release", ["E1", "E2"])
    raw = raw[(raw.q == 0.2) & raw.dataset.isin(list(data.DEV) + list(data.LOCKED)) & (raw.nsel > 0)]
    out = []
    for (exp, rule, a), g in raw.groupby(["exp", "rule", "alpha"]):
        q = np.quantile(g.nsel, [.25, .5, .75, .9])
        out.append(dict(exp=exp, rule=rule, alpha=a, lists=len(g), q25=q[0], median=q[1], q75=q[2], q90=q[3],
                        share_size1=float((g.nsel == 1).mean()), share_le3=float((g.nsel <= 3).mean())))
    o = pd.DataFrame(out); o.to_csv(ROOT / "results" / "release" / "list_sizes.csv", index=False)
    print(o[o.alpha == 0.2].round(3).to_string())


if __name__ == "__main__":
    main()
