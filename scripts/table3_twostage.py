"""Post hoc (review R00-15): dataset-level intervals for every paired power comparison of Table 3.
For each comparison the unit-level paired differences (as in analyze.py) are resampled in two stages:
datasets with replacement, then units within each drawn dataset. Plant pool (Deviation 8), q = 0.2.
Reads committed release metrics (results/runs/E1|E2/*/release); no locked data are opened.
Output: results/release/paired_twostage_all.csv"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "src"))
from analyze import load  # noqa: E402
from revision_r00 import boot2  # noqa: E402
from gscs import data  # noqa: E402

PLANT = list(data.DEV) + list(data.LOCKED)


def main():
    R = ROOT / "results" / "release"
    s = json.loads((R / "statistics.json").read_text())["paired_power_comparisons"]
    raw = load("release", ["E1", "E2"])
    raw["grouping"] = raw["grouping"].fillna("none")
    raw = raw[(raw.q == 0.2) & raw.dataset.isin(PLANT)]
    keys = ["dataset", "trait", "grouping", "rep"]
    rng = np.random.default_rng(20261204); out = []
    for k in s:
        exp, a, comp = k.split("|"); a = float(a.split("=")[1]); r1, r2 = comp.split(" vs ")
        d = raw[(raw.exp == exp) & (raw.alpha == a)]
        x = d[d.rule == r1].set_index(keys).power; y = d[d.rule == r2].set_index(keys).power
        j = pd.concat([x.rename("a"), y.rename("b")], axis=1).dropna()
        u = (j.a - j.b).groupby(level=[0, 1, 2]).mean().rename("diff").reset_index()
        lo2, hi2 = boot2(u, "diff", rng)
        out.append(dict(key=k, exp=exp, alpha=a, comparison=comp, units=len(u), datasets=u.dataset.nunique(),
                        mean=float(u["diff"].mean()), mean_lo2=lo2, mean_hi2=hi2))
    o = pd.DataFrame(out); o.to_csv(R / "paired_twostage_all.csv", index=False); print(o.round(3).to_string())


if __name__ == "__main__":
    main()
