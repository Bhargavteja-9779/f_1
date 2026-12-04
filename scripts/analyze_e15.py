#!/usr/bin/env python3
"""Analysis of E15 (Amendment 10, post hoc) from results/release/e15/*.csv.gz.
Outputs results/release/e15_summary.csv, e15_paired.csv, e15_by_dataset.csv, e15_oracle.csv, e15_h10.json."""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from oracle_frontier import curves      # noqa: E402

OUT = ROOT / "results" / "release"
EXP = sys.argv[1] if len(sys.argv) > 1 else "e15"
U = ["dataset", "trait", "grouping"]
RULES = ["TRUNC", "TRUNC-P", "LOCAL", "LGO-CS", "OFF-LGO", "PM-LGO", "PM-LGO-FE", "EB-FDR", "PB-FDR", "PPA", "PPA-PM"]
B = 2000


def load():
    fs = sorted(glob.glob(str(OUT / EXP / "*.csv.gz")))
    parts = []
    for f in fs:
        try:
            parts.append(pd.read_csv(f))
        except pd.errors.EmptyDataError:          # job with no eligible target group
            pass
    d = pd.concat(parts, ignore_index=True)
    d["nonempty"] = d.nsel > 0
    return d, len(fs)


def unit_table(g):
    return g.groupby(U).agg(fdp=("fdp", "mean"), power=("power", "mean"), pne=("nonempty", "mean"), pa=("pa", "mean"))


def boot_units(u, col, rng):
    v = u[col].dropna().values
    bs = [rng.choice(v, len(v)).mean() for _ in range(B)]
    return np.percentile(bs, [2.5, 97.5])


def boot_datasets(diff, rng):
    """diff: Series indexed by unit (dataset first level). Two-stage: resample datasets, then units within."""
    by = {ds: g.values for ds, g in diff.groupby(level=0)}; keys = list(by)
    bs = []
    for _ in range(B):
        vals = np.concatenate([rng.choice(by[k], len(by[k])) for k in rng.choice(keys, len(keys))])
        bs.append(vals.mean())
    return np.percentile(bs, [2.5, 97.5])


def main():
    d, nfiles = load(); rng = np.random.default_rng(20261204)
    rows = []
    for (rule, a, m), g in d.groupby(["rule", "alpha", "m"]):
        u = unit_table(g); ne = g[g.nonempty]
        lo, hi = boot_units(u, "fdp", rng); plo, phi = boot_units(u, "power", rng)
        grp = g.groupby(U + ["target"]).fdp.mean()
        rows.append(dict(rule=rule, alpha=a, m=m, units=len(u), datasets=u.index.get_level_values(0).nunique(),
                         FDR=u.fdp.mean(), FDR_lo=lo, FDR_hi=hi, power=u.power.mean(), power_lo=plo, power_hi=phi,
                         p_list=u.pne.mean(), cFDR=ne.fdp.mean() if len(ne) else np.nan, median_list=ne.nsel.median() if len(ne) else 0,
                         share_units_fdr_above_alpha=(u.fdp > a).mean(), share_groups_fdr_above_alpha=(grp > a).mean(), PA=u.pa.mean(),
                         valid=bool(u.fdp.mean() <= a and hi <= a + 0.02)))
    S = pd.DataFrame(rows); S["o"] = S.rule.map({r: i for i, r in enumerate(RULES)})
    S = S.sort_values(["m", "alpha", "o"]).drop(columns="o"); S.to_csv(OUT / f"{EXP}_summary.csv", index=False)

    P = []
    for m in sorted(d.m.unique()):
        for a in sorted(d.alpha.unique()):
            base = unit_table(d[(d.rule == "LGO-CS") & (d.alpha == a) & (d.m == m)])
            for r in ["PPA-PM", "PPA", "PM-LGO", "PM-LGO-FE", "OFF-LGO"]:
                u = unit_table(d[(d.rule == r) & (d.alpha == a) & (d.m == m)])
                j = u.join(base, rsuffix="_lgo", how="inner")
                dp = (j.power - j.power_lgo).dropna(); df = (j.fdp - j.fdp_lgo)
                lo, hi = boot_datasets(dp, rng); flo, fhi = boot_datasets(df, rng)
                P.append(dict(rule=r, vs="LGO-CS", alpha=a, m=m, units=len(dp), d_power=dp.mean(), d_power_lo=lo, d_power_hi=hi,
                              power_ratio=j.power.mean() / j.power_lgo.mean(), d_fdr=df.mean(), d_fdr_lo=flo, d_fdr_hi=fhi,
                              units_better=(dp > 0).mean()))
    P = pd.DataFrame(P); P.to_csv(OUT / f"{EXP}_paired.csv", index=False)

    D = d[d.alpha == 0.2].groupby(["m", "dataset", "rule"]).agg(FDR=("fdp", "mean"), power=("power", "mean"),
                                                                   p_list=("nonempty", "mean"), PA=("pa", "mean")).reset_index()
    D.to_csv(OUT / f"{EXP}_by_dataset.csv", index=False)

    O = []
    key = U + ["target", "rep"]
    for m in sorted(d.m.unique()):
        base = d[(d.rule == "TRUNC") & (d.alpha == 0.2) & (d.m == m) & (d.n_sup > 0) & d.pa.notna()].copy()
        base["pi"] = base.n_sup / base.m_cand
        C = [curves(r, p) for r, p in zip(base.pa, base.pi)]
        F = np.array([c[0] for c in C]); Pw = np.array([c[1] for c in C])
        for a in (0.1, 0.2):
            lo, hi = 0.0, 200.0
            for _ in range(60):
                lam = (lo + hi) / 2; j = np.argmax(Pw - lam * F, 1); f = F[np.arange(len(j)), j].mean()
                lo, hi = (lam, hi) if f > a else (lo, lam)
            j = np.argmax(Pw - hi * F, 1); i = np.arange(len(j))
            O.append(dict(m=m, alpha=a, rule="ORACLE-marginal", FDR=F[i, j].mean(), power=Pw[i, j].mean(), p_list=(j > 0).mean()))
            for r in ["LGO-CS", "PM-LGO", "PPA", "PPA-PM", "TRUNC"]:
                g = d[(d.rule == r) & (d.alpha == a) & (d.m == m)].merge(base[key], on=key)
                O.append(dict(m=m, alpha=a, rule=r, FDR=g.fdp.mean(), power=g.power.mean(), p_list=g.nonempty.mean()))
    O = pd.DataFrame(O); O.to_csv(OUT / f"{EXP}_oracle.csv", index=False)

    s = S[(S.rule == "PPA-PM") & (S.alpha == 0.2) & (S.m == 10)].iloc[0]
    p = P[(P.rule == "PPA-PM") & (P.alpha == 0.2) & (P.m == 10)].iloc[0]
    h = dict(files=nfiles, units=int(s.units), datasets=int(s.datasets), fdr=s.FDR, fdr_ci=[s.FDR_lo, s.FDR_hi],
             d_power=p.d_power, d_power_ci=[p.d_power_lo, p.d_power_hi], power_ratio=p.power_ratio,
             supported=bool(p.d_power_lo > 0 and s.FDR <= 0.2 and s.FDR_hi <= 0.22))
    json.dump(h, open(OUT / f"{EXP}_h10.json", "w"), indent=2, default=float)
    pd.set_option("display.width", 220)
    print(S.round(3).to_string(index=False)); print(); print(P.round(3).to_string(index=False)); print()
    print(O.round(3).to_string(index=False)); print(); print(json.dumps(h, indent=2, default=float))


if __name__ == "__main__":
    main()
