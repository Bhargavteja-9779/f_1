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
             "CS-z": "CS, standardised-margin score (CS-z)", "bayesFDR": "Bayesian FDR (GBLUP)", "interval": "One-sided interval (GBLUP)",
             "plugin": "Plug-in (ŷ > c)", "truncation": "Truncation (top 20%)"}


ALPHA_FREE = ("truncation", "plugin")
DS_NAME = {"wheatG": "Wheat", "rice": "Rice", "pine": "Loblolly pine", "barley": "Barley", "bean": "Common bean", "lentil": "Lentil",
           "soybean": "Soybean", "pig": "Pig (external)", "oyster": "Eastern oyster (external)"}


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
        rows.append({"Dataset": DS_NAME[ds].replace(" (external)", ""), "Role": role, "Lines": len(z["ids"]), "Markers (MAF ≥ 0.05)": int(z["n_markers"]),
                     "Traits analysed": len(data.trait_list(Y)), "Near-duplicate pairs": int(len(z["near_dup_pairs"]))})
    if len(rows) < len(list(data.DEV) + (list(data.LOCKED) + list(data.EXTERNAL) if scope == "release" else [])):
        print(f"Table 1 ({scope}): data caches missing; keeping the committed table (building caches opens locked data)")
        return
    df = pd.DataFrame(rows)
    # Review R01-02/R01-12 (post hoc descriptives from stored outputs; release scope, plant datasets only)
    res = ROOT / "results" / scope
    if (res / "r01_sizes.csv").exists() and (res / "r01_h2_by_dataset.csv").exists():
        inv = {v.replace(" (external)", ""): k for k, v in DS_NAME.items()}
        sz = pd.read_csv(res / "r01_sizes.csv").set_index(["design", "dataset"]); h2 = pd.read_csv(res / "r01_h2_by_dataset.csv").set_index("dataset")
        dirs = pd.read_csv(ROOT / "data" / "trait_direction.csv")
        def cell(ds, f):
            try:
                return f(ds)
            except KeyError:
                return "–"
        df["Directed traits (+1/−1)"] = [cell(inv[d], lambda k: f"{(dirs[(dirs.dataset == k)].direction == 1).sum()}/{(dirs[(dirs.dataset == k)].direction == -1).sum()}") for d in df.Dataset]
        df["GBLUP h², median (range)"] = [cell(inv[d], lambda k: f"{h2.loc[k, 'median']:.2f} ({h2.loc[k, 'min']:.2f}–{h2.loc[k, 'max']:.2f})") for d in df.Dataset]
        df["Candidates per partition, random / new group"] = [cell(inv[d], lambda k: f"{sz.loc[('random', k), 'm_median']:.0f} / {sz.loc[('newgroup', k), 'm_median']:.0f}") for d in df.Dataset]
        df["Lines above c among new-group candidates, median (share of partitions with none)"] = [cell(inv[d], lambda k: f"{sz.loc[('newgroup', k), 'n_sup_median']:.0f} ({100 * sz.loc[('newgroup', k), 'share_no_superior']:.0f}%)") for d in df.Dataset]
    write(df, out, "Table1_datasets", "Datasets analysed (counts computed from the analysed lines; locked lines included only in the release scope). "
          "Directed traits: traits with a desirable direction (+1 higher is better, −1 lower is better; data/trait_direction.csv, Amendment 4); the remaining traits have no single breeding direction or an undocumented scoring direction. "
          "GBLUP h²: REML estimate in the training lines, median over random-split partitions per trait, then median and range over traits. "
          "Candidates per partition and lines above the threshold c: medians over partitions of the release analysis at q = 0.2 (pig and oyster are external checks and not summarised).")


def t2(res, out):
    pl = pd.read_csv(res / "pooled_E1E2_allgroupings.csv"); pl = pl[pl.q == 0.2]
    # Deviation 8: a verdict that flips across bootstrap seeds (E2, alpha 0.2, plant pool) is reported as not met.
    unstable = set()
    fs = res / "unit_count_stability.csv"
    if fs.exists():
        st = pd.read_csv(fs); st = st[st.pool == "plant"]
        unstable = {r for r, g in st.groupby("rule") if (g.units_ci_above_alpha > g.allowed).any() and (g.units_ci_above_alpha <= g.allowed).any()}
    rows = []
    for exp, des in (("E1", "Random split"), ("E2", "New genetic group")):
        for a in (0.1, 0.2):
            for r in RULE_ORDER:
                s = pl[(pl.exp == exp) & (pl.alpha == (0.2 if r in ALPHA_FREE else a)) & (pl.rule == r)]
                if s.empty:
                    continue
                s = s.iloc[0]
                # alpha-free rules: one estimate (alpha = 0.2 bootstrap) but the verdict is judged against each alpha
                sv = pl[(pl.exp == exp) & (pl.alpha == a) & (pl.rule == r)].iloc[0]
                rows.append({"Scenario": des, "α": a, "Rule": RULE_NAME[r] + (" (α-independent)" if r in ALPHA_FREE else ""),
                             "FDR [95% CI]": ci(s.fdr, s.fdr_lo, s.fdr_hi),
                             "Lists returned": f"{100 * (1 - s.prop_empty):.0f}%",
                             "FDR of returned lists [95% CI]": ("same as FDR" if s.prop_empty == 0 else ci(s.cfdr, s.cfdr_lo, s.cfdr_hi)) if pd.notna(s.get("cfdr")) else "–",
                             "Power [95% CI]": ci(s.power, s.power_lo, s.power_hi),
                             "Meets validity criterion": ("no (borderline)" if (exp == "E2" and a == 0.2 and r in unstable) else ("yes" if sv.valid else "no"))})
    df = pd.DataFrame(rows)
    units = {e: int(pl[pl.exp == e].units.max()) for e in ("E1", "E2")}
    write(df, out, "Table2_main",
          f"False discovery rate (FDR), share of partitions in which a list was returned, FDR of the returned lists (mean false discovery proportion over partitions with at least one selected line) and power of the selection rules, locked data of the seven plant datasets, top-20% target (q = 0.2), GBLUP scores. "
          f"Means over dataset × trait × grouping units ({units['E1']} units with random splits, {units['E2']} with a new genetic group); 95% confidence intervals by bootstrap over units (2,000 resamples). "
          "Validity criterion (pre-registered): pooled FDR ≤ α, upper confidence limit ≤ α + 0.02, and at most 5% of units whose own interval lies entirely above α. "
          "'Same as FDR': the rule returned a list in every partition, so both columns estimate the same quantity. "
          "'No (borderline)': the number of units above α equals the allowance with the primary bootstrap seed but exceeds it with other seeds (Deviation 8); reported as not met. "
          "Truncation selection (top 20% of candidates) and the plug-in rule do not depend on α: their estimates are identical in both blocks (one bootstrap), but the validity verdict is judged against each α. The FDR of returned lists was added after the release (Amendment 3).")


def t3(res, out):
    s = json.loads((res / "statistics.json").read_text())
    rows = []
    f2 = res / "paired_twostage_all.csv"
    tw = pd.read_csv(f2).set_index("key") if f2.exists() else None
    for k, v in s.get("paired_power_comparisons", {}).items():
        if not v or "hl" not in v:
            continue
        exp, a, comp = k.split("|")
        rows.append({"Scenario": {"E1": "Random split", "E2": "New genetic group"}[exp], "α": a.split("=")[1],
                     "Comparison (power)": comp.replace("bayesFDR", "Bayesian FDR").replace("CS-shared", "CS, shared calibration").replace("WCS-r", "relatedness-weighted CS").replace("WBH-r", "relatedness-weighted BH").replace("CS-z", "CS, standardised-margin score (CS-z)"),
                     "Units": v.get("n_units"), "Hodges–Lehmann estimate [95% CI]": ci(v["hl"], v["hl_lo"], v["hl_hi"]),
                     "Mean difference": f"{v['mean_diff']:.3f}",
                     "Mean difference, dataset-level 95% CI": (f"[{tw.loc[k, 'mean_lo2']:.3f}, {tw.loc[k, 'mean_hi2']:.3f}]" if tw is not None and k in tw.index else "–"),
                     "Wilcoxon p": f"{v['p']:.2g}", "Holm-adjusted p": f"{v.get('p_holm', np.nan):.2g}"})
    write(pd.DataFrame(rows), out, "Table3_paired",
          "Paired comparisons of power on identical partitions, locked data of the seven plant datasets, q = 0.2. For each dataset × trait × grouping unit the paired difference in power is averaged over partitions; "
          "the Hodges–Lehmann estimate (median of pairwise means of the unit differences) is the location estimate that corresponds to the Wilcoxon signed-rank test, with a 95% bootstrap interval over units. "
          "Holm correction over the pre-registered family of comparisons. The Wilcoxon test and the Hodges–Lehmann interval treat units as independent, although traits of one dataset share lines; "
          "the last column (added after the release) gives a 95% interval for the mean difference from a two-stage bootstrap that resamples the seven datasets and then units within them. "
          "The pre-registered tests are kept as the primary analysis; where the dataset-level interval includes zero, the difference should not be regarded as established.")


def t4(res, out):
    pl = pd.read_csv(res / "pooled_E1E2_by_dataset.csv")
    d = pl[(pl.exp == "E2") & (pl.q == 0.2) & (pl.alpha == 0.2) & pl.rule.isin(["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "truncation"])]
    order = list(DS_NAME)
    d = d.assign(o=d.dataset.map(order.index)).sort_values(["o", "rule"])
    rows = [{"Dataset": DS_NAME[r.dataset], "Rule": RULE_NAME[r.rule], "Units": int(r.units),
             "FDR [95% CI]": ci(r.fdr, r.fdr_lo, r.fdr_hi) if r.units >= 3 else f"{r.fdr:.3f} [n/a]",
             "Lists returned": f"{100 * (1 - r.prop_empty):.0f}%",
             "FDR of returned lists": f"{r.cfdr:.3f}" if pd.notna(getattr(r, "cfdr", np.nan)) else "–",
             "Power": f"{r.power:.3f}"} for r in d.itertuples()]
    write(pd.DataFrame(rows), out, "Table4_by_dataset",
          "New-genetic-group scenario by dataset, locked data, α = 0.2, q = 0.2. Units are trait × grouping combinations; confidence intervals (bootstrap over units) are given only for datasets with at least three units. "
          "Wheat, rice and pine contribute their locked 20% of lines; barley, common bean, lentil and soybean are locked plant datasets; pig and eastern oyster are external non-plant checks that are not part of the pooled estimates.")


def supp(res, out):
    # E3 and E5 are reported as Supplementary Tables S4-S5 (build_supplementary.py); no raw duplicates here (R00-18).
    for name, cap in (("pooled_E4.csv", "Score-model comparison (E4)"), ("pooled_E6.csv", "Sensitivity: number of clusters and calibration fraction (E6)")):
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
