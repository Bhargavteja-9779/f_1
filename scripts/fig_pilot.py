#!/usr/bin/env python3
"""Figures for pilot-informed selection: figures/pilot_e15.png/.pdf (locked data, E15) and figures/pilot_bias.png/.pdf
(experiment D, development pool)."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; REL = ROOT / "results" / "release"; EX = ROOT / "results" / "exploratory"
FIG = ROOT / "figures"
COL = {"TRUNC": "#8c8c8c", "TRUNC-P": "#5c5c5c", "LOCAL": "#b07aa1", "LGO-CS": "#4e79a7", "OFF-LGO": "#76b7b2", "PM-LGO": "#59a14f",
       "PM-LGO-FE": "#9c755f", "EB-FDR": "#bab0ac", "PB-FDR": "#d4a6c8", "PPA": "#f28e2b", "PPA-PM": "#e15759"}
INK = "#1f1f1e"


def e15():
    S = pd.read_csv(REL / "e15_summary.csv"); O = pd.read_csv(REL / "e15_oracle.csv"); D = pd.read_csv(REL / "e15_by_dataset.csv")
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.9), constrained_layout=True, gridspec_kw=dict(width_ratios=[1, 1, 1.25]))
    for k, a in enumerate((0.1, 0.2)):
        x = S[(S.alpha == a) & (S.m == 10) & S.rule.isin(["TRUNC", "LOCAL", "PB-FDR", "LGO-CS", "PM-LGO", "PM-LGO-FE", "PPA-PM"])]
        for _, r in x.iterrows():
            ax[k].errorbar(r.FDR, r.power, xerr=[[r.FDR - r.FDR_lo], [r.FDR_hi - r.FDR]], yerr=[[r.power - r.power_lo], [r.power_hi - r.power]],
                           fmt="o", ms=7, color=COL[r.rule], ecolor=COL[r.rule], elinewidth=0.8, capsize=0, mec="white", mew=1, label=r.rule)
        o = O[(O.alpha == a) & (O.m == 10) & (O.rule == "ORACLE-marginal")].iloc[0]
        ax[k].plot(o.FDR, o.power, marker="*", ms=12, color=INK, ls="none", label="information ceiling")
        ax[k].axvline(a, color="#3d3d3a", lw=0.8, ls=":")
        ax[k].set_xlabel("FDR"); ax[k].set_title(f"({'AB'[k]}) α = {a}, pilot m = 10", fontsize=10, loc="left")
        ax[k].set_xlim(0, 0.7); ax[k].set_ylim(0, 0.6)
    ax[0].set_ylabel("power"); ax[1].legend(fontsize=7, frameon=False, loc="center right")
    rules = ["TRUNC", "LGO-CS", "PM-LGO", "PM-LGO-FE", "PPA-PM"]; x = D[(D.m == 10)]
    dss = ["barley", "bean", "lentil", "soybean", "pine"]; w = 0.16
    for i, r in enumerate(rules):
        v = [x[(x.dataset == d) & (x.rule == r)].power.mean() for d in dss]
        ax[2].bar(np.arange(len(dss)) + (i - 2) * w, v, w * 0.9, color=COL[r], label=r)
    ax[2].set_xticks(range(len(dss))); ax[2].set_xticklabels(dss); ax[2].set_ylabel("power (α = 0.2, m = 10)")
    ax[2].set_title("(C) by dataset", fontsize=10, loc="left"); ax[2].legend(fontsize=7, frameon=False, ncol=2)
    for a_ in ax:
        a_.spines[["top", "right"]].set_visible(False)
    fig.savefig(FIG / "pilot_e15.png", dpi=200); fig.savefig(FIG / "pilot_e15.pdf")


def bias():
    S = pd.read_csv(EX / "extra_D.csv"); S = S[S.alpha == 0.2]
    rules = ["LGO-CS", "PM-LGO", "PM-LGO-FE", "PPA-PM"]; des = ["random", "top-unmatched", "top-matched"]
    lab = {"random": "random pilot", "top-unmatched": "top-predicted pilot,\nunmatched calibration", "top-matched": "top-predicted pilot,\nmatched calibration"}
    shade = {"random": "#c6dbef", "top-unmatched": "#e15759", "top-matched": "#2171b5"}
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6), constrained_layout=True); w = 0.26
    for k, v in enumerate(("FDR", "power")):
        for i, d in enumerate(des):
            vals = [S[(S.design == d) & (S.rule == r)][v].mean() for r in rules]
            ax[k].bar(np.arange(len(rules)) + (i - 1) * w, vals, w * 0.92, color=shade[d], label=lab[d])
        ax[k].set_xticks(range(len(rules))); ax[k].set_xticklabels(rules); ax[k].set_title(f"({'AB'[k]}) {v}, α = 0.2", fontsize=10, loc="left")
        ax[k].spines[["top", "right"]].set_visible(False)
    ax[0].axhline(0.2, color=INK, lw=0.8, ls=":")
    h_, l_ = ax[0].get_legend_handles_labels(); fig.legend(h_, l_, loc="outside lower center", ncol=3, fontsize=8, frameon=False)
    fig.savefig(FIG / "pilot_bias.png", dpi=200); fig.savefig(FIG / "pilot_bias.pdf")


def release_copies():
    """Copies under the manuscript figure numbers (figures/release/Fig8..Fig12, png/pdf/tiff)."""
    import shutil
    from PIL import Image
    m = {"design_chart": "Fig8_design_chart", "pilot_e15": "Fig9_pilot_locked", "extra_B_sim": "Fig10_simulation",
         "extra_C_pilotsize": "Fig11_pilot_size", "pilot_bias": "Fig12_biased_pilot"}
    for src, dst in m.items():
        for ext in ("png", "pdf"):
            shutil.copy(FIG / f"{src}.{ext}", FIG / "release" / f"{dst}.{ext}")
        Image.open(FIG / f"{src}.png").convert("RGB").save(FIG / "release" / f"{dst}.tiff", compression="tiff_lzw", dpi=(200, 200))


if __name__ == "__main__":
    e15(); bias(); release_copies(); print("ok")
