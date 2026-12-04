#!/usr/bin/env python3
"""Design chart: best achievable power of any score-threshold selection whose expected FDR in a group is <= alpha,
as a function of within-group predictive ability (rho) and the share of candidates above c (pi), under a
bivariate-normal working model (scripts/oracle_frontier.curves). Overlays the median (rho, pi) per dataset from
E15 partitions (locked data) and the development pool.
Outputs figures/design_chart.png/.pdf and results/release/design_chart_grid.csv."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from oracle_frontier import curves      # noqa: E402

RHO = np.linspace(0.0, 0.95, 39); PI = np.linspace(0.02, 0.6, 30)


def grid(alpha):
    Z = np.zeros((len(PI), len(RHO)))
    for i, p in enumerate(PI):
        for j, r in enumerate(RHO):
            F, P = curves(r, p); ok = F <= alpha; Z[i, j] = P[ok].max()
    return Z


def points():
    import glob
    fs = [f for f in glob.glob(str(ROOT / "results/release/e15/*.csv.gz"))]
    parts = []
    for f in fs:
        try:
            parts.append(pd.read_csv(f, usecols=["rule", "alpha", "m", "pa", "n_sup", "m_cand", "dataset"]))
        except Exception:
            pass
    d = pd.concat(parts); d = d[(d.rule == "TRUNC") & (d.alpha == 0.2) & (d.m == 10)]
    d["pi"] = d.n_sup / d.m_cand
    return d.groupby("dataset").agg(rho=("pa", "median"), pi=("pi", "median"))


def main():
    rows = []; fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True, constrained_layout=True)
    pts = points()
    for ax, a in zip(axes, (0.1, 0.2)):
        Z = grid(a)
        for i, p in enumerate(PI):
            for j, r in enumerate(RHO):
                rows.append(dict(alpha=a, rho=r, pi=p, max_power=Z[i, j]))
        im = ax.contourf(RHO, PI, Z, levels=np.linspace(0, 1, 11), cmap="Blues")
        cs = ax.contour(RHO, PI, Z, levels=[0.1, 0.25, 0.5, 0.75], colors="#3d3d3a", linewidths=0.8)
        ax.clabel(cs, fmt=lambda v: f"{v:.2f}", fontsize=8)
        for ds, r in pts.iterrows():
            ax.plot(r.rho, r.pi, "o", ms=8, mfc="white", mec="#1f1f1e", mew=1.5)
            off = {"soybean": (-8, -14), "barley": (6, 6)}.get(ds, (6, 4)); ha = "right" if ds == "soybean" else "left"
            ax.annotate(ds, (r.rho, r.pi), xytext=off, textcoords="offset points", fontsize=8, color="#1f1f1e", ha=ha)
        ax.set_title(f"Target FDR α = {a}", fontsize=10); ax.set_xlabel("Within-group predictive ability ρ")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("Share of candidates above the threshold π")
    cb = fig.colorbar(im, ax=axes, shrink=0.9); cb.set_label("Best achievable power (FDR ≤ α within the group)")
    out = ROOT / "figures"; out.mkdir(exist_ok=True)
    fig.savefig(out / "design_chart.png", dpi=200); fig.savefig(out / "design_chart.pdf")
    pd.DataFrame(rows).to_csv(ROOT / "results/release/design_chart_grid.csv", index=False)
    print(pts.round(3)); print("wrote figures/design_chart.png")


if __name__ == "__main__":
    main()
