#!/usr/bin/env python3
"""Analysis of exploratory experiments B (known-truth simulation), C (pilot size) and D (biased pilot).
Usage: analyze_extra.py [B] [C] [D]. Writes results/exploratory/extra_<X>.csv and figures/extra_<X>.png/.pdf."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from oracle_frontier import curves      # noqa: E402

EX = ROOT / "results" / "exploratory"; FIG = ROOT / "figures"
RULES = ["TRUNC", "TRUNC-P", "LOCAL", "LGO-CS", "PM-LGO", "PM-LGO-FE", "PPA", "PPA-PM"]
COL = {"TRUNC": "#8c8c8c", "TRUNC-P": "#5c5c5c", "LOCAL": "#b07aa1", "LGO-CS": "#4e79a7", "PM-LGO": "#59a14f",
       "PM-LGO-FE": "#9c755f", "PPA": "#f28e2b", "PPA-PM": "#e15759", "ORACLE": "#1f1f1e"}
pd.set_option("display.width", 220)


def summ(d, by):
    d = d.copy(); d["hasl"] = d.nsel > 0
    g = d.groupby(by)
    s = g.agg(FDR=("fdp", "mean"), power=("power", "mean"), p_list=("hasl", "mean"), n=("fdp", "size"))
    s["cFDR"] = d[d.hasl].groupby(by).fdp.mean()
    s["share_fdp_gt_alpha"] = d.assign(x=d.fdp > d.alpha).groupby(by).x.mean()
    if "seldiff" in d:
        s["seldiff"] = g.seldiff.mean()
    return s


def oracle(base, a):
    """Marginal oracle (Lagrangian) and conditional oracle from the TRUNC rows' (pa, pi)."""
    base = base[(base.n_sup > 0) & base.pa.notna()]
    C = [curves(r, p) for r, p in zip(base.pa, base.n_sup / base.m_cand)]
    F = np.array([c[0] for c in C]); P = np.array([c[1] for c in C]); i = np.arange(len(F))
    lo, hi = 0.0, 200.0
    for _ in range(60):
        lam = (lo + hi) / 2; j = np.argmax(P - lam * F, 1); lo, hi = (lam, hi) if F[i, j].mean() > a else (lo, lam)
    j = np.argmax(P - hi * F, 1); jc = np.array([np.max(np.nonzero(f <= a)[0]) for f in F])
    return dict(FDR_marg=F[i, j].mean(), power_marg=P[i, j].mean(), power_cond=P[i, jc].mean())


def exp_B():
    d = pd.read_csv(EX / "sim_v1.csv"); d = d[d.rule.isin(RULES)]
    S = summ(d, ["alpha", "h2", "tau2", "rule"]).reset_index()
    O = []
    for (a, h2, t2), g in d[d.rule == "TRUNC"].groupby(["alpha", "h2", "tau2"]):
        O.append(dict(alpha=a, h2=h2, tau2=t2, rule="ORACLE", **oracle(g, a)))
    O = pd.DataFrame(O); S.to_csv(EX / "extra_B.csv", index=False); O.to_csv(EX / "extra_B_oracle.csv", index=False)
    for a in (0.1, 0.2):
        print(f"--- B alpha={a}"); x = S[S.alpha == a]
        print(x.pivot_table(index=["h2", "tau2"], columns="rule", values="power")[RULES].round(3))
        print(x.pivot_table(index=["h2", "tau2"], columns="rule", values="FDR")[RULES].round(3))
        print(x.pivot_table(index=["h2", "tau2"], columns="rule", values="cFDR")[RULES].round(3))
        print(O[O.alpha == a].round(3).to_string(index=False))
    show = ["TRUNC", "LGO-CS", "PM-LGO", "PM-LGO-FE", "PPA-PM"]
    fig, ax = plt.subplots(2, 3, figsize=(11, 6), sharex=True, sharey="row", constrained_layout=True)
    x = S[S.alpha == 0.2]; o = O[O.alpha == 0.2]
    for j, h2 in enumerate(sorted(x.h2.unique())):
        for r in show:
            z = x[(x.h2 == h2) & (x.rule == r)].sort_values("tau2")
            ax[0, j].plot(z.tau2, z.power, "-o", ms=4, lw=1.8, color=COL[r], label=r)
            ax[1, j].plot(z.tau2, z.FDR, "-o", ms=4, lw=1.8, color=COL[r])
        z = o[o.h2 == h2].sort_values("tau2")
        ax[0, j].plot(z.tau2, z.power_marg, "--", lw=1.2, color=COL["ORACLE"], label="oracle, marginal (score without pilot)")
        ax[1, j].axhline(0.2, color="#3d3d3a", lw=0.8, ls=":")
        ax[0, j].set_title(f"h² = {h2}", fontsize=10); ax[1, j].set_xlabel("group-offset variance τ²")
        ax[1, j].set_ylim(0, 0.8)
    ax[0, 0].set_ylabel("power"); ax[1, 0].set_ylabel("FDR (target α = 0.2)")
    h_, l_ = ax[0, 0].get_legend_handles_labels(); fig.legend(h_, l_, loc="outside lower center", ncol=6, fontsize=8, frameon=False)
    for a_ in ax.flat:
        a_.spines[["top", "right"]].set_visible(False)
    fig.savefig(FIG / "extra_B_sim.png", dpi=200); fig.savefig(FIG / "extra_B_sim.pdf")


def exp_C():
    parts = [pd.read_csv(EX / f) for f in ("pilot_v5_msize.csv", "pilot_v6_msize.csv") if (EX / f).exists()]
    d = pd.concat(parts); d = d[d.rule.isin(RULES)]
    U = ["dataset", "trait", "grouping", "target"]
    big = d[d.m == d.m.max()][U].drop_duplicates()                # targets eligible at the largest pilot
    d = d.merge(big, on=U)
    S = summ(d, ["alpha", "m", "rule"]).reset_index()
    # m = 0 reference: LGO-CS uses no pilot (its candidates differ with m only through the removed pilot lines)
    S.to_csv(EX / "extra_C.csv", index=False)
    for a in (0.1, 0.2):
        x = S[S.alpha == a]; print(f"--- C alpha={a} ({len(big)} targets eligible at m={d.m.max()})")
        for v in ("power", "FDR", "cFDR", "p_list", "seldiff"):
            print(v); print(x.pivot_table(index="m", columns="rule", values=v)[[r for r in RULES if r in set(x.rule)]].round(3))
    show = ["LGO-CS", "LOCAL", "TRUNC-P", "PM-LGO", "PM-LGO-FE", "PPA-PM"]
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.8), constrained_layout=True); x = S[S.alpha == 0.2]
    for r in show:
        z = x[x.rule == r].sort_values("m")
        for k, v in enumerate(("power", "FDR", "seldiff")):
            ax[k].plot(z.m, z[v], "-o", ms=4, lw=1.8, color=COL[r], label=r)
    ax[1].axhline(0.2, color="#3d3d3a", lw=0.8, ls=":")
    for k, t in enumerate(("power", "FDR (α = 0.2)", "selection differential (SD units)")):
        ax[k].set_title(t, fontsize=10); ax[k].set_xlabel("pilot size m"); ax[k].spines[["top", "right"]].set_visible(False)
    h_, l_ = ax[0].get_legend_handles_labels(); fig.legend(h_, l_, loc="outside lower center", ncol=6, fontsize=8, frameon=False)
    fig.savefig(FIG / "extra_C_pilotsize.png", dpi=200); fig.savefig(FIG / "extra_C_pilotsize.pdf")


def exp_D():
    d = pd.read_csv(EX / "bias_v1.csv"); d = d[d.rule.isin(RULES)]
    U = ["dataset", "trait", "grouping", "target"]
    if (EX / "pilot_v6_msize.csv").exists():
        r = pd.read_csv(EX / "pilot_v6_msize.csv"); r = r[(r.m == 10) & r.rule.isin(RULES)].merge(d[U].drop_duplicates(), on=U)
        r["design"] = "random"; d = pd.concat([d, r[d.columns.intersection(r.columns)]])
    S = summ(d, ["alpha", "design", "rule"]).reset_index(); S.to_csv(EX / "extra_D.csv", index=False)
    for a in (0.1, 0.2):
        x = S[S.alpha == a]; print(f"--- D alpha={a}")
        for v in ("FDR", "power", "cFDR", "share_fdp_gt_alpha"):
            print(v); print(x.pivot_table(index="design", columns="rule", values=v)[[r for r in RULES if r in set(x.rule)]].round(3))


if __name__ == "__main__":
    for k in sys.argv[1:] or ["B", "C", "D"]:
        globals()[f"exp_{k}"]()
