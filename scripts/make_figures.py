#!/usr/bin/env python3
"""All figures, generated only from results/<scope>/ files (written by scripts/analyze.py).
Usage: python scripts/make_figures.py --scope release   (or dev). Output: figures/<scope>/FigN_*.{pdf,tiff,png}
Palette: validated categorical slots 1-6 (dataviz reference palette); every rule also has its own marker shape."""
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
RULES = ["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "truncation", "plugin"]
LABEL = {"LGO-CS": "LGO-CS (leave-group-out cross-conformal)", "RM-CS": "RM-CS (relationship-matched split)",
         "CS-shared": "CS, shared calibration", "bayesFDR": "Bayesian FDR (GBLUP)", "truncation": "Truncation (top 20%)",
         "plugin": "Plug-in (ŷ > c)", "WBH-r": "Relatedness-weighted BH", "WCS-r": "Relatedness-weighted CS"}
COL = dict(zip(RULES, ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]))
MRK = dict(zip(RULES, ["o", "s", "^", "D", "v", "P"]))
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "legend.frameon": False,
                     "savefig.dpi": 300, "figure.dpi": 150})
MM = 1 / 25.4


def save(fig, out, name):
    out.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(out / f"{name}.{ext}", bbox_inches="tight")
    fig.savefig(out / f"{name}.tiff", bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)


def fig1_design(out):
    fig, axes = plt.subplots(1, 3, figsize=(180 * MM, 62 * MM))
    titles = ["(A) Shared calibration\n(CS-shared)", "(B) Relationship-matched\nsplit (RM-CS)", "(C) Leave-group-out\ncross-conformal (LGO-CS)"]
    cols = {"train": "#9dc8f7", "cal": "#f2a600", "cand": "#ee7fac", "fold": "#00b894"}
    for ax, t in zip(axes, titles):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off"); ax.set_title(t, fontsize=8, loc="left", color=INK)
        for g in range(7):                                              # 7 genetic groups as columns
            x = 0.3 + g * 1.38
            role = "cand" if g == 6 else None
            for row in range(4):
                if ax is axes[0]:
                    r = "cand" if g == 6 else ("cal" if (g < 4 and row == 3) else ("train" if g < 4 else None))
                elif ax is axes[1]:
                    r = "cand" if g == 6 else ("train" if g < 4 else "cal")
                else:
                    r = "cand" if g == 6 else ("fold" if g == 2 else "train")
                if r is None:
                    continue
                ax.add_patch(FancyBboxPatch((x, 1.2 + row * 1.6), 1.1, 1.3, boxstyle="round,pad=0.02,rounding_size=0.15",
                                            fc=cols[r], ec="white", lw=1.5))
            ax.text(x + 0.55, 0.6, f"G{g + 1}" if g < 6 else "new", ha="center", fontsize=6.5, color=INK2)
    axes[0].text(5, 8.6, "random training lines held out;\nG5–G6 not used (size-matched to B)", ha="center", fontsize=6, color=INK2)
    axes[1].text(5, 8.6, "whole groups held out\nfor calibration", ha="center", fontsize=6, color=INK2)
    axes[2].text(5, 8.6, "each fold of groups calibrated by a model\nthat never saw it (repeated over K folds)", ha="center", fontsize=6, color=INK2)
    handles = [plt.Rectangle((0, 0), 1, 1, fc=cols[k]) for k in ("train", "cal", "fold", "cand")]
    fig.legend(handles, ["training lines", "calibration lines", "held-out fold (calibration)", "candidates (new group)"],
               loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.04), fontsize=7)
    save(fig, out, "Fig1_designs")


def fig2_calibration(res, out):
    pl = pd.read_csv(res / "pooled_E1E2_allgroupings.csv"); pl = pl[pl.q == 0.2]
    fig, axes = plt.subplots(1, 2, figsize=(180 * MM, 75 * MM), sharey=True)
    for ax, (exp, title) in zip(axes, [("E1", "(A) Random split (exchangeable)"), ("E2", "(B) New genetic group (shift)")]):
        ax.plot([0, 0.32], [0, 0.32], color=INK2, lw=1, ls="--", zorder=1); ax.text(0.285, 0.352, "FDR = α", color=INK2, fontsize=7, ha="right", va="bottom")
        d = pl[pl.exp == exp]
        for r in RULES:
            s = d[d.rule == r].sort_values("alpha")
            if s.empty or r == "truncation":
                continue
            ax.errorbar(s.alpha, s.fdr, yerr=[s.fdr - s.fdr_lo, s.fdr_hi - s.fdr], color=COL[r], marker=MRK[r], ms=5, lw=2,
                        capsize=2, label=LABEL[r], markeredgecolor="white", markeredgewidth=0.8)
        ax.set_title(title, loc="left", fontsize=8); ax.set_xlabel("Target FDR level α"); ax.set_xticks([0.05, 0.1, 0.2, 0.3])
        tr = d[(d.rule == "truncation") & (d.alpha == 0.2)]
        if len(tr):
            ax.text(0.04, 0.395, f"Truncation (top 20%): FDR = {tr.fdr.iloc[0]:.2f} (off scale)", fontsize=6.5, color=INK2)
        ax.set_ylim(0, 0.42); ax.set_xlim(0.03, 0.32)
    axes[0].set_ylabel("Empirical FDR (pooled over units)")
    h, l = axes[1].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 0.0), fontsize=7)
    save(fig, out, "Fig2_fdr_calibration")


def fig3_power(res, out):
    pl = pd.read_csv(res / "pooled_E1E2_by_dataset.csv")
    R3 = [r for r in RULES if r != "plugin"]
    d = pl[(pl.exp == "E2") & (pl.alpha == 0.2) & (pl.q == 0.2) & pl.rule.isin(R3)]
    order = ["wheatG", "rice", "pine", "barley", "bean", "lentil", "soybean", "pig", "oyster"]
    ds = [x for x in order if x in set(d.dataset)]
    fig, axes = plt.subplots(1, 2, figsize=(180 * MM, 72 * MM))
    w = 0.8 / len(R3)
    for ax, metric, lab in [(axes[0], "fdr", "Empirical FDR"), (axes[1], "power", "Power (share of truly superior lines selected)")]:
        for i, r in enumerate(R3):
            s = d[d.rule == r].set_index("dataset").reindex(ds)
            x = np.arange(len(ds)) + (i - len(R3) / 2 + 0.5) * w
            ax.bar(x, s[metric], width=w * 0.92, color=COL[r], label=LABEL[r], edgecolor="white", linewidth=0.5)
            ok = (s.units >= 3).to_numpy()  # same rule as Table 4: no interval for datasets with fewer than 3 units
            ax.errorbar(x[ok], s[metric][ok], yerr=[(s[metric] - s[f"{metric}_lo"])[ok], (s[f"{metric}_hi"] - s[metric])[ok]], fmt="none", ecolor=INK2, lw=0.7, capsize=1)
        names = {"wheatG": "Wheat", "rice": "Rice", "pine": "Loblolly pine", "barley": "Barley", "bean": "Common bean", "lentil": "Lentil",
                 "soybean": "Soybean", "pig": "Pig*", "oyster": "Oyster*"}
        ax.set_xticks(np.arange(len(ds))); ax.set_xticklabels([names[x] for x in ds], rotation=45, ha="right", rotation_mode="anchor", fontsize=6.5); ax.set_ylabel(lab)
        if metric == "fdr":
            ax.axhline(0.2, color=INK, lw=1, ls="--"); ax.text(1.005, 0.2, "α", fontsize=7, color=INK, va="center", transform=ax.get_yaxis_transform())
    fig.subplots_adjust(wspace=0.32)
    axes[0].set_title("(A) FDR, new-group scenario, α = 0.2", loc="left", fontsize=8)
    axes[1].set_title("(B) Power", loc="left", fontsize=8)
    h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.12), fontsize=7)
    save(fig, out, "Fig3_by_dataset")


def fig4_groups(res, out):
    """Development data only (E6 and X1 exist only there): (A) FDR vs number of clusters; (B) group-level FDR vs the
    new group's phenotypic mean shift (exploratory analysis X1)."""
    dev = ROOT / "results" / "dev"
    e6 = pd.read_csv(dev / "pooled_E6.csv"); p2 = pd.read_csv(dev / "pooled_E1E2.csv")
    rows = [e6[(e6.grouping == g)].assign(k=k) for g, k in (("km5", 5), ("km20", 20))]
    rows.append(p2[(p2.exp == "E2") & (p2.grouping == "km10")].assign(k=10))
    d = pd.concat(rows); d = d[(d.q == 0.2) & (d.alpha == 0.2) & d.rule.isin(["LGO-CS", "RM-CS", "CS-shared"])]
    fig, axes = plt.subplots(1, 2, figsize=(180 * MM, 68 * MM))
    ax = axes[0]
    for r in ["LGO-CS", "RM-CS", "CS-shared"]:
        s = d[d.rule == r].sort_values("k")
        ax.errorbar(s.k, s.fdr, yerr=[s.fdr - s.fdr_lo, s.fdr_hi - s.fdr], color=COL[r], marker=MRK[r], ms=5, lw=2, capsize=2,
                    label=LABEL[r], markeredgecolor="white", markeredgewidth=0.8)
    ax.axhline(0.2, color=INK, lw=1, ls="--"); ax.set_xticks([5, 10, 20]); ax.set_xlabel("Number of genetic clusters (k-means)")
    ax.set_ylabel("Empirical FDR, new-group scenario"); ax.set_title("(A) FDR vs number of clusters, α = 0.2", loc="left", fontsize=8)
    ax = axes[1]
    x1 = pd.read_csv(dev / "mechanism_X1.csv", dtype={"target": str})
    x1 = x1[x1.rule.isin(["LGO-CS", "RM-CS", "CS-shared"])]
    edges = np.quantile(x1[x1.rule == "RM-CS"]["shift"], np.linspace(0, 1, 4)); mids = []   # terciles (as in the text and mechanism_X1.json)
    for r in ["LGO-CS", "RM-CS", "CS-shared"]:
        g = x1[x1.rule == r]; b = np.clip(np.searchsorted(edges, g["shift"], side="right") - 1, 0, 2)
        m = [g.fdr[b == i].mean() for i in range(3)]; c = [g["shift"][b == i].median() for i in range(3)]
        # 95% cluster-bootstrap intervals over distinct groups (each group enters once per trait; R00-26)
        rs = np.random.default_rng(20261202); lo, hi = [], []
        for i in range(3):
            gi = g[b == i]; keys = (gi.dataset + "/" + gi.grouping + "/" + gi.target).values; u = np.unique(keys)
            sums = pd.Series(gi.fdr.values).groupby(keys).sum(); cnt = pd.Series(1, index=range(len(gi))).groupby(keys).sum()
            S_, C_ = sums.loc[u].values, cnt.loc[u].values
            bm = [S_[j].sum() / C_[j].sum() for j in (rs.integers(0, len(u), len(u)) for _ in range(2000))]
            lo.append(np.quantile(bm, .025)); hi.append(np.quantile(bm, .975))
        ax.errorbar(c, m, yerr=[np.array(m) - lo, np.array(hi) - np.array(m)], color=COL[r], marker=MRK[r], ms=5, lw=2, capsize=2, markeredgecolor="white", markeredgewidth=0.8)
    ax.axhline(0.2, color=INK, lw=1, ls="--")
    ax.set_xlabel("Phenotypic mean of new group − rest (SD units)"); ax.set_ylabel("Group-level FDR (tercile mean)")
    ax.set_title("(B) FDR within a group vs its mean shift, α = 0.2", loc="left", fontsize=8)
    fig.subplots_adjust(wspace=0.38)
    h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 0.0), fontsize=7)
    save(fig, out, "Fig4_number_of_groups")


def fig5_conditional(res, out):
    f = res / "unit_summary_E3.csv"
    if not f.exists():
        return
    u = pd.read_csv(f, low_memory=False); u = u[(u.alpha == 0.2) & (u.q == 0.2) & ~u.dataset.isin(["pig", "oyster"])]   # Deviation 8
    order = [("newgroup", "LGO-CS"), ("newgroup", "RM-CS"), ("newgroup", "CS-shared"), ("newgroup", "bayesFDR"), ("local10", "RM-CS"), ("local20", "RM-CS")]
    labs = ["LGO-CS", "RM-CS", "CS\nshared", "Bayesian\nFDR", "Local\nm = 10", "Local\nm = 20"]
    cols = [COL["LGO-CS"], COL["RM-CS"], COL["CS-shared"], COL["bayesFDR"], "#6a4ce2", "#6a4ce2"]
    fig, axes = plt.subplots(1, 2, figsize=(180 * MM, 70 * MM))
    data_f = [u[(u.design == d) & (u.rule == r)].fdr.dropna().values for d, r in order]
    data_p = [u[(u.design == d) & (u.rule == r)].power.dropna().values for d, r in order]
    for ax, dat, lab in ((axes[0], data_f, "FDR within one new group"), (axes[1], data_p, "Power within one new group")):
        bp = ax.boxplot(dat, patch_artist=True, widths=0.55, medianprops=dict(color=INK, lw=1.2), flierprops=dict(marker=".", ms=3, mec=INK2))
        for patch, c in zip(bp["boxes"], cols):
            patch.set_facecolor(c); patch.set_edgecolor("white")
        ax.set_xticks(range(1, len(labs) + 1)); ax.set_xticklabels(labs, fontsize=6.5); ax.set_ylabel(lab)
    axes[0].axhline(0.2, color=INK, lw=1, ls="--")
    axes[0].set_title("(A) Group-conditional FDR, α = 0.2", loc="left", fontsize=8); axes[1].set_title("(B) Group-conditional power", loc="left", fontsize=8)
    save(fig, out, "Fig5_conditional")


def fig6_h2(res, out):
    f = res / "summary_E5.csv"
    if not f.exists():
        return
    d = pd.read_csv(f); d = d[(d.alpha == 0.2) & (d.rule == "RM-CS")]
    fig, axes = plt.subplots(1, 2, figsize=(180 * MM, 68 * MM), sharey=True)
    for ax, des in zip(axes, ("random", "newgroup")):
        for r, ls in (("RM-CS", "-"),):
            for truth, c in (("phenotype", COL["RM-CS"]), ("genetic", "#6a4ce2")):
                for arch, m in (("qtl", "o"), ("poly", "s")):
                    s = d[(d.design == des) & (d.rule == r) & (d.truth == truth) & (d.arch == arch)].sort_values("h2")
                    lab = f"truth = {truth}, {'100 QTL' if arch == 'qtl' else 'polygenic'}"
                    dx = {"qtl": -0.012, "poly": 0.012}[arch]   # small horizontal offset so the CIs do not overlap
                    if "fdr_lo" in s:
                        ax.errorbar(s.h2 + dx, s.fdr, yerr=[s.fdr - s.fdr_lo, s.fdr_hi - s.fdr], color=c, marker=m, lw=2, ms=5, ls=ls,
                                    capsize=2, label=lab, markeredgecolor="white", markeredgewidth=0.8)
                    else:
                        ax.plot(s.h2, s.fdr, color=c, marker=m, lw=2, ms=5, ls=ls, label=lab)
        ax.axhline(0.2, color=INK, lw=1, ls="--"); ax.set_xlabel("Heritability h²"); ax.set_xticks([0.2, 0.5, 0.8])
        ax.set_title(f"({'A' if des == 'random' else 'B'}) {'Random split' if des == 'random' else 'New genetic group'} — RM-CS, α = 0.2", loc="left", fontsize=8)
    axes[0].set_ylabel("Empirical FDR (95% CI over datasets)")
    h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 0.0), fontsize=7)
    save(fig, out, "FigS1_heritability")


def fig7_lists(res, out):
    """Post hoc (Amendment 3; R01-18): (A, B) error of truncation lists and of returned lists of the alpha-controlled rules by list size;
    (C) average FDR against the FDR of returned lists, alpha = 0.2."""
    f = res / "e7_frontier.csv"
    if not f.exists():
        return
    fr = pd.read_csv(f)
    pl = pd.read_csv(res / "pooled_E1E2_allgroupings.csv"); pl = pl[(pl.q == 0.2) & (pl.alpha == 0.2)]
    fig, axes = plt.subplots(1, 3, figsize=(180 * MM, 66 * MM), gridspec_kw=dict(width_ratios=[1, 1, 1.15]))
    rules = ["LGO-CS", "RM-CS", "CS-shared", "bayesFDR"]
    bs = pd.read_csv(res / "e7_by_size.csv") if (res / "e7_by_size.csv").exists() else None
    order = [str(k) for k in range(1, 10)] + ["10+"]
    for ax, (des, title) in zip(axes[:2], [("random", "(A) Random candidates"), ("newgroup", "(B) New genetic group")]):
        # R01-18: plotted against the absolute list size (number of lines), because fixed fractions of small candidate sets collapse
        t = bs[(bs.design == des) & (bs.kind == "truncation") & (bs.units >= 5)].copy()
        t["x"] = t.k.map({k: i for i, k in enumerate(order)}); t = t.sort_values("x")
        ax.fill_between(t.x, t.lo, t.hi, color=COL["truncation"], alpha=0.15, lw=0)
        ax.plot(t.x, t.fdr, color=COL["truncation"], lw=2, marker=MRK["truncation"], ms=4, label="Truncation list of k lines", zorder=2)
        for j, r in enumerate(rules):
            x = bs[(bs.design == des) & (bs.kind == "rule") & (bs.rule == r) & (bs.units >= 5)].copy()
            x["x"] = x.k.map({k: i for i, k in enumerate(order)}) + (j - 1.5) * 0.1
            ax.plot(x.x, x.fdr, color=COL[r], marker=MRK[r], ms=4, lw=0, label=LABEL[r] + ", returned lists (α = 0.2)", markeredgecolor="white", zorder=3)
        ax.axhline(0.2, color=INK, lw=0.8, ls="--")
        ax.set_xticks(range(len(order))); ax.set_xticklabels(order, fontsize=6.5)
        ax.set_xlabel("Lines in the list (k)"); ax.set_title(title, loc="left", fontsize=8); ax.set_ylim(0, 0.9)
    axes[0].set_ylabel("Mean FDP of lists of size k")
    ax = axes[2]; w = 0.38; x = np.arange(len(rules))
    for k, (des, hatch) in enumerate((("E1", ""), ("E2", "///"))):
        d = pl[pl.exp == des].set_index("rule").reindex(rules)
        ax.bar(x + (k - 0.5) * w, d.fdr, width=w * 0.9, color=[COL[r] for r in rules], alpha=0.35, hatch=hatch, edgecolor="white")
        ax.bar(x + (k - 0.5) * w, d.cfdr - d.fdr, bottom=d.fdr, width=w * 0.9, color=[COL[r] for r in rules], hatch=hatch, edgecolor="white")
        ax.errorbar(x + (k - 0.5) * w, d.cfdr, yerr=[d.cfdr - d.cfdr_lo, d.cfdr_hi - d.cfdr], fmt="none", ecolor=INK2, lw=0.7, capsize=1.5)
    ax.axhline(0.2, color=INK, lw=1, ls="--"); ax.set_xticks(x)
    ax.set_xticklabels(["LGO-CS", "RM-CS", "CS\nshared", "Bayesian\nFDR"], fontsize=6.5)
    ax.set_ylabel("Error rate")
    ax.set_title("(C) Returned lists, α = 0.2", loc="left", fontsize=8)
    h, l = axes[1].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 0.0), fontsize=7)
    fig.subplots_adjust(wspace=0.4)
    save(fig, out, "Fig6_returned_lists")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--scope", default="dev"); a = ap.parse_args()
    res = ROOT / "results" / a.scope; out = ROOT / "figures" / a.scope
    fig1_design(out); fig2_calibration(res, out); fig3_power(res, out); fig4_groups(res, out); fig5_conditional(res, out); fig6_h2(res, out); fig7_lists(res, out)
    print("figures written to", out)


if __name__ == "__main__":
    main()
