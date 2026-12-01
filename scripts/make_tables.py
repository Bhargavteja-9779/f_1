#!/usr/bin/env python3
"""All tables, generated only from results/<scope>/ (scripts/analyze.py) and data bundles.
Usage: python scripts/make_tables.py --scope release   -> tables/<scope>/Table*.csv and .md"""
import argparse, re, json
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RULE_ORDER = ["LGO-CS", "RM-CS", "CS-shared", "WBH-r", "WCS-r", "CS-z", "bayesFDR", "interval", "plugin", "truncation"]
RULE_NAME = {"LGO-CS": "LGO-CS (cross-conformal, leave-group-out)", "RM-CS": "RM-CS (relationship-matched split)",
             "CS-shared": "CS, shared calibration", "WBH-r": "Relatedness-weighted BH", "WCS-r": "Relatedness-weighted CS (pruned)",
             "CS-z": "CS, standardised-margin score", "bayesFDR": "Bayesian FDR (GBLUP)", "interval": "One-sided interval (GBLUP)",
             "plugin": "Plug-in (ŷ > c)", "truncation": "Truncation (top 20%)"}


def ci(v, lo, hi, d=3):
    return f"{v:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def write(df, out, name, caption):
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / f"{name}.csv", index=False)
    m = re.match(r"Table(\d+)_", name)
    label = f"Table {m.group(1)}" if m else name.replace("TableS_", "Supplementary table: ")
    (out / f"{name}.md").write_text(f"**{label}.** {caption}\n\n" + df.to_markdown(index=False) + "\n")


def t1(scope, out):
    import sys; sys.path.insert(0, str(ROOT / "src"))
    from gscs import data
    rows = []
    for ds in list(data.DEV) + (list(data.LOCKED) + list(data.EXTERNAL) if scope == "release" else []):
        part = "full" if scope == "release" else "dev"
        fn = ROOT / "data" / "cache" / f"{ds}_{part}.npz"
        if not fn.exists():
            continue
        z = np.load(fn, allow_pickle=True)
        Y = pd.read_csv(data.RAW / f"{ds}Y.csv", index_col=0); Y.index = Y.index.astype(str); Y = Y.loc[list(z["ids"])]
        role = "development" if ds in data.DEV else ("locked plant" if ds in data.LOCKED else "external non-plant")
        rows.append({"Dataset": ds, "Role": role, "Lines": len(z["ids"]), "Markers (MAF ≥ 0.05)": int(z["n_markers"]),
                     "Traits analysed": len(data.trait_list(Y)), "Near-duplicate pairs": int(len(z["near_dup_pairs"]))})
    if len(rows) < len(list(data.DEV) + (list(data.LOCKED) + list(data.EXTERNAL) if scope == "release" else [])):
        print(f"Table 1 ({scope}): data caches missing; keeping the committed table (building caches opens locked data)")
        return
    write(pd.DataFrame(rows), out, "Table1_datasets", "Datasets analysed (counts computed from the analysed lines; locked lines included only in the release scope).")


def t2(res, out):
    pl = pd.read_csv(res / "pooled_E1E2_allgroupings.csv"); pl = pl[pl.q == 0.2]
    rows = []
    for exp, des in (("E1", "Random split"), ("E2", "New genetic group")):
        for a in (0.1, 0.2):
            for r in RULE_ORDER:
                s = pl[(pl.exp == exp) & (pl.alpha == a) & (pl.rule == r)]
                if s.empty:
                    continue
                s = s.iloc[0]
                rows.append({"Scenario": des, "α": a, "Rule": RULE_NAME[r], "FDR [95% CI]": ci(s.fdr, s.fdr_lo, s.fdr_hi),
                             "Power [95% CI]": ci(s.power, s.power_lo, s.power_hi), "Sel. differential (SD)": f"{s.seldiff:.2f}",
                             "Empty selections": f"{s.prop_empty:.2f}", "Units": int(s.units), "Meets validity criterion": "yes" if s.valid else "no"})
    write(pd.DataFrame(rows), out, "Table2_main", "False discovery rate (FDR) and power of selection rules, top-20% target (q = 0.2), GBLUP scores. Means over dataset × trait × grouping units; 95% CIs by bootstrap over units. Validity criterion: pooled FDR ≤ α, upper CI ≤ α + 0.02 and ≤ 5% of units with CI entirely above α. Truncation and plug-in do not depend on α.")


def t3(res, out):
    s = json.loads((res / "statistics.json").read_text())
    rows = []
    for k, v in s.get("paired_power_comparisons", {}).items():
        if not v:
            continue
        exp, a, comp = k.split("|")
        rows.append({"Scenario": {"E1": "Random split", "E2": "New genetic group"}[exp], "α": a.split("=")[1], "Comparison (power)": comp,
                     "Units": v.get("n_units"), "Median paired difference [95% CI]": ci(v["median_diff"], v.get("ci_lo", np.nan), v.get("ci_hi", np.nan)),
                     "Wilcoxon p": f"{v['p']:.2g}" if v.get("p") == v.get("p") else "NA", "Holm-adjusted p": f"{v.get('p_holm', np.nan):.2g}"})
    write(pd.DataFrame(rows), out, "Table3_paired", "Paired power comparisons (same partitions). Unit = dataset × trait × grouping; per-unit mean paired difference; Wilcoxon signed-rank test across units; Holm correction over the pre-registered family.")


def t4(res, out):
    pl = pd.read_csv(res / "pooled_E1E2_by_dataset.csv")
    d = pl[(pl.exp == "E2") & (pl.q == 0.2) & (pl.alpha == 0.2) & pl.rule.isin(["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "truncation"])]
    rows = [{"Dataset": r.dataset, "Rule": RULE_NAME[r.rule], "FDR [95% CI]": ci(r.fdr, r.fdr_lo, r.fdr_hi), "Power": f"{r.power:.3f}", "Units": int(r.units)} for r in d.itertuples()]
    write(pd.DataFrame(rows), out, "Table4_by_dataset", "New-genetic-group scenario by dataset, α = 0.2, q = 0.2.")


def supp(res, out):
    for name, cap in (("summary_E3.csv", "Group-conditional FDR (E3)"), ("summary_E5.csv", "Semi-synthetic FDR on phenotype vs genetic value (E5)"),
                      ("pooled_E4.csv", "Score-model comparison (E4)"), ("pooled_E6.csv", "Sensitivity: number of clusters and calibration fraction (E6)")):
        f = res / name
        if f.exists():
            d = pd.read_csv(f, low_memory=False)
            if "q" in d:
                d = d[d.q == 0.2]
            if "alpha" in d:
                d = d[d.alpha.isin([0.1, 0.2])]
            write(d.round(4), out, "TableS_" + name.replace(".csv", ""), cap)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--scope", default="dev"); a = ap.parse_args()
    res = ROOT / "results" / a.scope; out = ROOT / "tables" / a.scope
    t1(a.scope, out); t2(res, out); t3(res, out); t4(res, out); supp(res, out)
    print("tables written to", out)


if __name__ == "__main__":
    main()
