#!/usr/bin/env python3
"""Assemble supplementary/Supplementary_Material.md from committed sources only:
data/LOCK.md, data/LEAKAGE_AUDIT.md, experiments/PREREGISTRATION.md (deviation log) and results/<scope>/*.csv.
No number is typed by hand. Run after scripts/analyze.py for both scopes."""
import re
import subprocess
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
RULE = {"truncation": "Truncation (top q)", "plugin": "Plug-in", "interval": "Gaussian interval", "bayesFDR": "Bayesian FDR",
        "CS-shared": "CS, shared calibration", "RM-CS": "RM-CS", "LGO-CS": "LGO-CS", "wCS": "Weighted CS", "wBH": "Weighted BH",
        "CS-z": "CS, standardised-margin score (CS-z)", "CS-hist": "CS, historical", "WCS-r": "Weighted CS (relatedness weights)",
        "WBH-r": "Weighted BH (relatedness weights)"}
RULE_NOTE = ("CS-z is conformal selection with the score (c − μ̂)/√PEV, i.e. the GBLUP margin divided by its predictive standard deviation; "
             "it was carried along from the exploratory development runs (Supplementary Results S1), is not part of any pre-registered "
             "hypothesis and is reported for completeness. Weighted rules use the one-dimensional relatedness weights described in Methods.")
GROUPING = {"none": "random split", "km10": "genetic clusters (k = 10)", "km5": "genetic clusters (k = 5)", "km20": "genetic clusters (k = 20)",
            "subpop": "rice subpopulations", "family": "pine families", "all": "all groupings"}


CLEAN = [
    ("(none yet)\n", ""),
    ("(all method development, tuning, novelty iterations, review-driven fixes)", "(all method development, tuning and later revisions)"),
    ("Exploratory (pre-registration design check) — development pool only, never locked lines/datasets. ", ""),
    ("EXPLORATORY (pre-registration design check) — development pool only, never locked lines/datasets. ", ""),
    ("(all dev datasets)", "(all three development datasets)"),
    ("(as in v2-v4)", "(as in runs v2–v4)"),
    ("tests/ check no overlap", "unit tests in the repository check that the parts do not overlap"),
    ("(src/gscs/bundle.py)", "(repository module src/gscs/bundle.py)"),
    ("sibling project f_3 (same journal) uses Genomes-to-Fields maize with conformal methods; EasyGeSe maize is G2F-derived. Removing it avoids any shared dataset between the two projects (MASTER_PROMPT E.2b).",
     "a related project by the same authors uses Genomes-to-Fields maize data with conformal methods, and the EasyGeSe maize set is derived from Genomes to Fields. Removing it avoids any shared dataset between the two projects."),
    (" (novelty-improvement iteration 1, E.6.5; before any release run)", " (before any release run)"),
    ("; novelty iteration 2)", ")"),
    ("independent benchmark scorer (benchmark/benchmark_report_v2.md) flagged", "an internal pre-submission assessment by an AI agent flagged"),
    ("found by the independent benchmark scorer", "found during an internal pre-submission assessment by an AI agent"),
    ("response to editorial review R00", "response to an internal pre-submission review by an AI agent"),
    ("(post hoc, review R00)", "(post hoc, internal review)"),
    ("because the earlier session ended during the run", "because the run was interrupted"),
    ("(PREREGISTRATION Deviation 3)", "(Deviation 3, Supplementary Methods S2)"),
    ("requested by editorial review R00", "requested by an internal pre-submission review"),
    ("(post hoc, review R00)", "(post hoc, internal review)"),
]


# Readable labels for the exploratory runs (R00-10): internal column and rule codes -> names used in the paper.
EXPL_COLS = {"scen": "Scenario", "grouping": "Grouping", "mloc": "Local calibration lines (m)", "rule": "Rule",
             "replicates": "Replicates", "mean_FDP": "Mean FDP", "mean_power": "Mean power"}
EXPL_VALS = {"random": "random split", "lco": "leave-cluster-out", "family": "pine families", "km10": "genetic clusters (k = 10)",
             "subpop": "rice subpopulations", "CS": "CS (split, shared calibration)", "trunc": "Truncation", "plugin": "Plug-in",
             "interval": "Gaussian interval", "bayesFDR": "Bayesian FDR", "WBH": "Weighted BH (density-ratio weights)",
             "WCS": "Weighted CS (density-ratio weights)", "CS_hist": "CS, historical calibration",
             "CS_hist+local": "CS, historical + local calibration", "CS_local": "CS, local calibration only",
             "ACS": "Anchored CS", "RT": "GBLUP retrained with anchors", "CS_gd": "CS, group-disjoint calibration (RM-CS)",
             "CS_shared": "CS, shared calibration", "WBH_r": "Weighted BH (relatedness weights)", "WCS_r": "Weighted CS (relatedness weights)", **{f"lco{i}": f"leave-cluster-out, held-out cluster {i + 1}" for i in range(5)}}
EXPL_TEXT = [("CS_hist+local", "historical + local calibration"), ("CS_hist", "historical calibration"), ("CS_local", "local calibration only"),
             ("RT (retrain GBLUP with target anchors)", "retraining GBLUP with the anchors"), ("EXPLORATORY", "Exploratory"),
             ("wheatG", "wheat"), ("Rules: CS_shared (calibration shares groups with training), CS_gd (group-disjoint calibration), WBH_r / WCS_r (1-D relatedness weights, on group-disjoint calibration), plugin, truncation, bayesFDR.",
              "Rules: CS with shared calibration (calibration shares groups with training), CS with group-disjoint calibration (later RM-CS), weighted BH and weighted CS with one-dimensional relatedness weights on group-disjoint calibration, plug-in, truncation and Bayesian FDR."),
             ("k=10", "k = 10"), ("b_g = mean(y - mu) over anchors; calibration scores and candidate scores use mu + b_g", "(the mean difference between observed phenotype and GBLUP prediction over the anchors); calibration and candidate scores use the GBLUP prediction plus this offset")]


TRUNC_NOTE = ("Truncation and plug-in do not depend on α; their rows at different α are the same estimate and carry the same interval "
              "(the bootstrap of the α = 0.2 block, as in Table 2); only the validity verdict changes with α.")
CI_COLS = ["fdr_lo", "fdr_hi", "power_lo", "power_hi", "cfdr_lo", "cfdr_hi", "fdr_lo2", "fdr_hi2", "power_lo2", "power_hi2", "cfdr_lo2", "cfdr_hi2"]


def unify_alpha_free(p):
    """R00-23: one interval per estimate. Alpha-free rules are bootstrapped in every alpha block; use the alpha = 0.2 draw everywhere."""
    p = p.copy(); keys = [k for k in ("exp", "design", "grouping", "stratum", "q") if k in p]
    ref = p[p.rule.isin(["truncation", "plugin"]) & (p.alpha == 0.2)].set_index(keys + ["rule"])
    cols = [c for c in CI_COLS if c in p]
    for i in p.index[p.rule.isin(["truncation", "plugin"])]:
        k = tuple(p.loc[i, keys]) + (p.loc[i, "rule"],)
        if k in ref.index:
            p.loc[i, cols] = ref.loc[k, cols].values
    return p


def canonical_ci(src, exp, rule, alpha, est, q=0.2):
    """Interval stored for the same estimate in the source of Table 2 (or of S9); checks the point estimate agrees."""
    a = 0.2 if rule in ("truncation", "plugin") else alpha
    r = src[(src.exp == exp) & (src.rule == rule) & (src.q == q) & ((src.alpha - a).abs() < 1e-9)]
    if r.empty:
        return None
    r = r.iloc[0]
    for m in est:
        assert abs(r[m] - est[m]) < 1e-9, (exp, rule, alpha, m, r[m], est[m])
    return r


def clean(t):
    for a, b in CLEAN:
        t = t.replace(a, b)
    return t


def ci(m, lo, hi):
    if pd.isna(m):
        return "–"
    return f"{m:.3f} ({lo:.3f}–{hi:.3f})" if pd.notna(lo) else f"{m:.3f}"


def md(df):
    return df.to_markdown(index=False)


def shift_headings(txt, by=2):
    return re.sub(r"^(#+)", lambda m: "#" * min(6, len(m.group(1)) + by), txt, flags=re.M)


def pooled_table(d, extra_keys):
    d = d.copy()
    d["Rule"] = d.rule.map(RULE).fillna(d.rule)
    d["FDR (95% CI)"] = [ci(*x) for x in zip(d.fdr, d.fdr_lo, d.fdr_hi)]
    d["Power (95% CI)"] = [ci(*x) for x in zip(d.power, d.power_lo, d.power_hi)]
    d["Lists returned"] = (1 - d.prop_empty).map(lambda x: f"{100 * x:.0f}%")
    d["FDR of returned lists"] = d["cfdr"].map(lambda x: "–" if pd.isna(x) else f"{x:.3f}") if "cfdr" in d else "–"
    d["Share of units with CI > α"] = d.share_units_ci_above_alpha.map(lambda x: f"{x:.3f}")
    d["Criterion met"] = d.valid.map({True: "yes", False: "no"})
    d["Empty selections"] = d.prop_empty.map(lambda x: f"{x:.2f}")
    cols = extra_keys + ["Rule", "α", "Units", "FDR (95% CI)", "Lists returned", "FDR of returned lists", "Power (95% CI)", "Share of units with CI > α", "Criterion met"]
    d = d.rename(columns={"alpha": "α", "units": "Units"})
    return md(d[cols])


DSN = {"wheatG": "Wheat", "rice": "Rice", "pine": "Loblolly pine", "barley": "Barley", "bean": "Common bean", "lentil": "Lentil", "soybean": "Soybean"}


def r01_tables():
    """Supplementary Tables S11-S15 (post hoc, review R01; Amendments 4-6 and re-analyses of stored outputs)."""
    S = []; rel = R / "release"
    NAME = {"candidates": "Candidates (target group)", "RM-CS calibration": "RM-CS calibration lines", "shared calibration": "Shared calibration lines",
            "LGO-CS fold calibration": "LGO-CS calibration lines (relative to their fold's training lines)",
            "candidates vs LGO-CS fold training": "Candidates (relative to the LGO-CS fold training lines)"}
    f = R / "dev" / "r01_relatedness.csv"
    if f.exists():
        d = pd.read_csv(f); d["Set"] = d.set.map(NAME); d["Dataset"] = d.dataset.map(DSN).fillna(d.dataset); d["Grouping"] = d.grouping.map(GROUPING).fillna(d.grouping)
        d["Relatedness, median (IQR)"] = [f"{a:.2f} ({b:.2f}–{c:.2f})" for a, b, c in zip(d["median"], d.q25, d.q75)]
        d["SMD vs candidates"] = d.smd_vs_candidates.map(lambda x: "–" if pd.isna(x) else f"{x:.2f}")
        S += ["## Supplementary Table S11. Relatedness to the training lines of candidates and calibration lines, new-group design, development genotypes (post hoc)", "",
              "Relatedness of a line is the mean of its five largest genomic relationships with the training lines (as used by the weighted rules). Partitions drawn with the E2 split code on all genotyped development lines (no phenotypes used; up to 50 partitions per grouping). SMD: standardised mean difference to the candidates, averaged over partitions; for LGO-CS, calibration lines and candidates are both compared with the training lines of each fold. RM-CS and LGO-CS calibration lines were about as related to their training lines as the candidates were (except in wheat), whereas shared calibration lines were much more related.", "",
              md(d[["Dataset", "Grouping", "Set", "n_partitions", "Relatedness, median (IQR)", "SMD vs candidates"]].rename(columns={"n_partitions": "Partitions"})), ""]
    rows = []
    for sc in ("release",):
        f = R / sc / "pooled_E10.csv"
        if f.exists():
            d = pd.read_csv(f); d = d[(d.alpha == 0.2) & (d.q == 0.2) & d.rule.isin(["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "plugin", "truncation"])].copy()
            d["Scenario"] = d.design.map({"random": "random split", "newgroup": "new genetic group"}); d["Score model"] = d.model; d["α"] = 0.2
            pa = pd.read_csv(R / sc / "e10_predictive_ability.csv")
            S += ["## Supplementary Table S12. Structure-adjusted GBLUP (GBLUP-PC) against GBLUP, locked data of the seven plant datasets, α = 0.2, q = 0.2 (post hoc, E10, Amendment 5)", "",
                  "GBLUP-PC adds the first five genotype principal components as fixed covariates. GBLUP rows reproduce the planned analysis exactly. Predictive ability (Pearson correlation of predicted and observed values among the candidates, unit means, 95% bootstrap interval over units): " +
                  "; ".join(f"{r.design} {r.model} {r['mean']:.2f} ({r.lo:.2f}–{r.hi:.2f})" for _, r in pa[pa.measure == "pearson"].iterrows()) + ". " + RULE_NOTE, "",
                  pooled_table(d.rename(columns={}), ["Scenario", "Score model"]), ""]
    f = rel / "pooled_E9.csv"
    if f.exists():
        d = pd.read_csv(f); d = d[(d.alpha == 0.2) & (d.q == 0.2) & d.rule.isin(["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "interval", "plugin", "truncation"])].copy()
        d["Traits"] = d.traits.map({"all directed": "all directed traits", "direction -1": "lower-is-better traits"}); d["Scenario"] = d.design.map({"random": "random split", "newgroup": "new genetic group"})
        S += ["## Supplementary Table S13. Desirable trait direction, locked data of the seven plant datasets, α = 0.2, q = 0.2 (post hoc, E9, Amendment 4)", "",
              "E1 and E2 repeated on the traits with a documented desirable direction (data/trait_direction.csv), with the phenotype multiplied by −1 where lower values are desirable, so that the target is the desirable top 20%. Same partitions and seeds as the planned analysis; rows of higher-is-better traits reproduce it exactly. " + TRUNC_NOTE + " " + RULE_NOTE, "",
              pooled_table(d.sort_values(["traits", "design", "alpha", "rule"]), ["Traits", "Scenario"]), ""]
    f = rel / "r01_abstention.csv"
    if f.exists():
        d = pd.read_csv(f); d["Rule"] = d.rule.map(RULE).fillna(d.rule)
        d["Target"] = d.k.map({1: "≥ 1 candidate above c", 3: "≥ 3 candidates above c"})
        for c in ("sensitivity", "specificity", "ppv"):
            d[c] = [f"{100 * a:.0f}% ({100 * b:.0f}–{100 * e:.0f})" for a, b, e in zip(d[c], d[c + "_lo"], d[c + "_hi"])]
        d["youden"] = [f"{a:.2f} ({b:.2f}–{e:.2f})" for a, b, e in zip(d.youden, d.youden_lo, d.youden_hi)]
        d["base_rate"] = d.base_rate.map(lambda x: f"{100 * x:.0f}%")
        S += ["## Supplementary Table S14. Returning a list as a group-level go/no-go test, new-group design, locked data of the seven plant datasets, α = 0.2, q = 0.2 (post hoc)", "",
              "Sensitivity: share of partitions containing the target in which the rule returned a list; specificity: share of partitions without it in which the rule abstained; PPV: share of returned lists from partitions containing the target; base rate: share of partitions containing the target. The plug-in rule returns a list exactly when the largest prediction exceeds c, so its row is the baseline 'best prediction above the threshold'. 95% bootstrap intervals over units (2,000 resamples).", "",
              md(d[["Target", "Rule", "base_rate", "sensitivity", "specificity", "ppv", "youden"]].rename(columns={"base_rate": "Base rate", "sensitivity": "Sensitivity", "specificity": "Specificity", "ppv": "PPV", "youden": "Youden index"})), ""]
    f = rel / "r01_strata.csv"
    if f.exists():
        d = pd.read_csv(f); d = d[(d.design == "newgroup") & d.rule.isin(["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "truncation"])].copy()
        d["Rule"] = d.rule.map(RULE).fillna(d.rule); d["Stratum"] = d.stratum.map({"m_bin": "candidates per partition", "sup_bin": "candidates above c"})
        d["Level"] = d.level.str.replace("<=", "≤").str.replace("m", "", regex=False)
        d["FDR"] = d.fdr.map(lambda x: f"{x:.3f}"); d["Lists returned"] = d.p_list.map(lambda x: f"{100 * x:.0f}%")
        d["FDR of returned lists"] = d.cfdr.map(lambda x: "–" if pd.isna(x) else f"{x:.3f}"); d["Power"] = d.power.map(lambda x: "–" if pd.isna(x) else f"{x:.3f}")
        cg = pd.read_csv(rel / "r01_calibration_groups.csv"); cg["Dataset"] = cg.dataset.map(DSN).fillna(cg.dataset); cg["Grouping"] = cg.grouping.map(GROUPING).fillna(cg.grouping)
        cg["RM-CS FDR (95% CI)"] = [f"{a:.3f} ({b:.3f}–{c:.3f})" for a, b, c in zip(cg.rmcs_fdr, cg.lo, cg.hi)]
        dw = pd.read_csv(rel / "r01_dataset_weighted.csv"); dw = dw[dw.rule.isin(["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "plugin", "truncation"])].copy()
        dw["Rule"] = dw.rule.map(RULE).fillna(dw.rule); dw["Scenario"] = dw.design.map({"random": "random split", "newgroup": "new genetic group"})
        dw["FDR, unit-weighted"] = dw.fdr_unit_weighted.map(lambda x: f"{x:.3f}")
        dw["FDR, dataset-weighted (95% CI)"] = [f"{a:.3f} ({b:.3f}–{c:.3f})" for a, b, c in zip(dw.fdr_dataset_weighted, dw.fdr_dw_lo, dw.fdr_dw_hi)]
        ab = [c for c in dw.columns if c.startswith("above_")]
        dw["Units with CI above α, by dataset"] = dw[ab].apply(lambda r: "; ".join(f"{DSN.get(c[6:], c[6:])} {v}" for c, v in r.items() if isinstance(v, str)), axis=1)
        S += ["## Supplementary Table S15. Design diagnostics, locked data of the seven plant datasets, α = 0.2, q = 0.2 (post hoc)", "",
              "(a) New-group design stratified by the number of candidates per partition and by the number of candidates above c (partition-level means; no intervals, descriptive). (b) Number of calibration groups used by RM-CS under the pre-registered 70:30 split of the non-target groups, and RM-CS FDR (95% bootstrap interval over units). (c) Pooled FDR with units weighted equally (planned analysis) and with the seven datasets weighted equally (units averaged within dataset; interval from resampling datasets), and the units whose FDR interval lies entirely above α, by dataset.", "",
              "(a)", "", md(d[["Stratum", "Level", "Rule", "partitions", "FDR", "Lists returned", "FDR of returned lists", "Power"]].rename(columns={"partitions": "Partitions"})), "",
              "(b)", "", md(cg[["Dataset", "Grouping", "n_groups", "n_cal_groups", "units", "RM-CS FDR (95% CI)"]].rename(columns={"n_groups": "Groups", "n_cal_groups": "Calibration groups", "units": "Units"})), "",
              "(c)", "", md(dw[["Scenario", "Rule", "FDR, unit-weighted", "FDR, dataset-weighted (95% CI)", "Units with CI above α, by dataset"]]), ""]
    # Table S16 (post hoc, review R01-12): heritability and predictive ability by trait
    hf = R / "release" / "r01_h2_by_trait.csv"
    if hf.exists():
        import glob as _g
        h = pd.read_csv(hf); h = h[h.design == "random"].drop(columns="design")
        fs = _g.glob(str(R / "runs" / "E10" / "*" / "release" / "*" / "*" / "metrics.csv.gz"))
        if fs:
            e = pd.concat([pd.read_csv(f, usecols=lambda c: c in ("design", "model", "rep", "dataset", "trait", "pa", "rule", "alpha", "q")) for f in fs])
            e = e[(e.model == "GBLUP") & (e.rule == "truncation") & (e.alpha == 0.2) & (e.q == 0.2)]
            pa = e.groupby(["dataset", "trait", "design"]).agg(pa=("pa", "mean"), n=("pa", "count")).reset_index()
            pa = pa.pivot_table(index=["dataset", "trait"], columns="design", values=["pa", "n"]).reset_index()
            pa.columns = ["dataset", "trait"] + [f"{a}_{b}" for a, b in pa.columns[2:]]
            h = h.merge(pa, on=["dataset", "trait"], how="left")
        h["Dataset"] = h.dataset.map(lambda x: DSN.get(x, x)); h["Trait"] = h.trait; h["h² (GBLUP, REML)"] = h.h2.map(lambda x: f"{x:.2f}")
        cols = ["Dataset", "Trait", "h² (GBLUP, REML)"]
        for de, lab in (("random", "random split"), ("newgroup", "new group")):
            if f"pa_{de}" in h:
                h[f"Predictive ability, {lab}"] = h[f"pa_{de}"].map(lambda x: "–" if pd.isna(x) else f"{x:.2f}")
                h[f"Partitions, {lab}"] = h[f"n_{de}"].map(lambda x: "–" if pd.isna(x) else f"{int(x)}")
                cols += [f"Predictive ability, {lab}", f"Partitions, {lab}"]
        S += ["## Supplementary Table S16. Heritability and predictive ability by trait, locked data (post hoc)", "",
              "h²: mean GBLUP REML estimate over random-split partitions (training lines). Predictive ability: mean Pearson correlation between GBLUP predictions and phenotypes of the candidates (E10, GBLUP rows), with the number of partitions. New-group values are pooled over groupings. EasyGeSe does not report the number of environments or which pine values it distributes; the original pine study analysed estimated breeding values deregressed into phenotypes (Resende et al., 2012).", "",
              md(h[cols]), ""]
    return S


def main():
    out = ROOT / "supplementary"; out.mkdir(exist_ok=True)
    S = ["# Supplementary Material", ""]

    # Methods S1: lock, splits, leakage
    S += ["## Supplementary Methods S1. Test-set lock, data partition and leakage audit", "",
          "The lock was written and committed before any model was fitted. It is reproduced verbatim below; the maize set listed there was later removed from the study before any locked data were opened (Deviation 2 in Supplementary Methods S2). The identifiers of the locked lines of the development datasets are in data/splits/ of the code repository.", "",
          shift_headings(clean((ROOT / "data" / "LOCK.md").read_text().split("\n", 1)[1].strip())), "",
          "### Leakage audit (generated by scripts/leakage_audit.py)", "",
          shift_headings(clean((ROOT / "data" / "LEAKAGE_AUDIT.md").read_text().split("\n", 1)[1].strip())), ""]
    acc = pd.read_csv(R / "test_access_log.csv")
    S += [f"The locked-data access log (results/test_access_log.csv) has {len(acc)} entries. Each entry records the repository commit "
          "checked out at the time of access; during a long run this advances when unrelated files are committed, while the running "
          "jobs keep the code they were started with. The table groups the entries by run and lists every change to the analysis "
          "code (src/ and run_all.py) between the first and the last commit recorded for that run.", ""]
    acc["run"] = acc.reason.map(lambda r: clean(r.split(";")[0].split(":")[0])[:90])
    rows = []
    for run, g in acc.groupby("run", sort=False):
        commits = list(dict.fromkeys(g.sort_values("timestamp_utc").commit))
        try:
            ch = subprocess.check_output(["git", "-C", str(ROOT), "log", "--format=%h %s", f"{commits[0]}..{commits[-1]}", "--", "src", "run_all.py"], text=True).strip()
        except subprocess.CalledProcessError:
            ch = "n/a"
        ch = "; ".join(clean(re.sub(r"\s*\|.*", "", re.sub(r"^\[[^]]*\]\s*", "", l.split(" ", 1)[1]))) for l in ch.splitlines()) if ch else "none"
        rows.append({"Run": run, "First access (UTC)": g.timestamp_utc.min(), "Last access (UTC)": g.timestamp_utc.max(),
                     "Entries": len(g), "Datasets": g.dataset.nunique(), "Commits recorded": len(commits),
                     "Analysis-code changes during the run": ch})
    S += [md(pd.DataFrame(rows)), ""]
    # R00-25: entries of the confirmatory release v1, assigned to jobs by time window (windows read from the run logs:
    # attempt 1 aborted after six units; cache builds release_cache_build2/3; release_run2 with 36 jobs = 4 experiments x 9 datasets).
    v1 = acc[acc.reason.str.startswith("confirmatory release v1")].sort_values("timestamp_utc").reset_index(drop=True)
    win = [("aborted attempt 1 (outputs discarded unread)", "", "2026-11-30T04:42"),
           ("locked-data cache construction (genotype caches; no model fitted)", "2026-11-30T04:42", "2026-11-30T09:23:40"),
           ("release run (E1, E2, E3, E5; one entry per experiment and dataset)", "2026-11-30T09:23:40", "2026-11-30T23")]
    br = []
    for name, lo, hi in win:
        g = v1[(v1.timestamp_utc >= lo) & (v1.timestamp_utc < hi)]
        br.append({"Job": name, "Entries": len(g), "Entries by dataset": ", ".join(f"{k.replace('wheatG', 'wheat')} {n}" for k, n in g.dataset.value_counts().sort_index().items())})
    S += ["Entries of the confirmatory release v1 by job. Barley appears twice under cache construction because the first cache-build attempt left no output and was repeated.", "", md(pd.DataFrame(br)), ""]

    # Methods S2: study plan and deviation log (light rewording; file names kept; verbatim file in the repository)
    pr = (ROOT / "experiments" / "PREREGISTRATION.md").read_text()
    for a, b in CLEAN:
        pr = pr.replace(a, b)
    plan = pr[pr.index("## 0."):pr.index("## Deviations")].strip()
    dev = pr[pr.index("## Deviations"):].split("\n", 1)[1].strip()
    v1 = subprocess.check_output(["git", "-C", str(ROOT), "log", "--diff-filter=A", "--format=%h %cI", "--", "experiments/PREREGISTRATION.md"], text=True).split()
    S += ["## Supplementary Methods S2. Study plan, deviations and amendments", "",
          f"The study plan was committed to the project repository at {v1[1]} (commit {v1[0]}), before any experiment of the main study was run and before any locked phenotype was opened. "
          "Each later deviation or amendment was committed at the time stated in its heading; the Git history holds every version. "
          "The plan and the log are reproduced below with minor wording changes for readability; "
          "file names, scripts and commands are kept as in the repository so that each step can be traced, and the verbatim file is experiments/PREREGISTRATION.md in the repository.", "",
          "### Study plan (as committed)", "", shift_headings(plan, 2), "", "### Deviations and amendments", "", shift_headings(dev, 1), ""]

    # Results S1: exploratory development runs (before the pre-registration)
    import ast
    S += ["## Supplementary Results S1. Exploratory runs on the development pool before pre-registration", "",
          "These runs used only the development pool (80% of the lines of wheat, rice and pine) and were done before the pre-registration was committed; they informed the designs compared in the main study (pre-registration §0). Each table gives the mean false discovery proportion and mean power over all replicates, traits and datasets of a run at α = 0.2, without intervals; they are descriptive. Raw outputs and code are in the code repository.", ""]
    for i, suf in enumerate(["", "2", "3", "4", "5"], 1):
        f = R / "exploratory" / f"dev_explore_v{i}.csv"
        if not f.exists():
            continue
        doc = ast.get_docstring(ast.parse((ROOT / "scripts" / f"dev_explore{suf}.py").read_text())) or ""
        doc = clean(" ".join(doc.split()))
        doc = re.sub(r"^EXPLORATORY v\d+\s*[\u2014-]+\s*development pool only\.\s*", "", doc)   # R00-10: drop internal run labels
        for a, b in EXPL_TEXT:
            doc = doc.replace(a, b)
        e = pd.read_csv(f); e = e[e.alpha == 0.2]
        keys = [k for k in ("scen", "grouping", "mloc", "rule") if k in e]
        t = e.groupby(keys).agg(replicates=("fdp", "size"), mean_FDP=("fdp", "mean"), mean_power=("power", "mean")).reset_index().round(3)
        for k in ("scen", "grouping", "rule"):
            if k in t:
                t[k] = t[k].map(lambda v: EXPL_VALS.get(v, v))
        t = t.rename(columns=EXPL_COLS)
        S += [f"### Run v{i}", "", doc, "", md(t), ""]

    # Table S1: E4 score models (development)
    f4 = R / "dev" / "pooled_E4.csv"
    if f4.exists():
        d = pd.read_csv(f4); d = d[(d.q == 0.2) & (d.alpha == 0.2)].sort_values(["design", "model", "rule"])
        d["Design"] = d.design.map({"random": "random split", "newgroup": "new genetic group"}); d["Score model"] = d.model
        S += ["## Supplementary Table S1. Score-model comparison (E4), development data, α = 0.2, q = 0.2", "",
              "Means over dataset × trait units with 95% bootstrap confidence intervals over units (2,000 resamples). New-group units use genetic clusters (k = 10). "
              "Each unit used 20 partitions (pre-registered: 50; Supplementary Methods S2, Deviation 5); new-group partitions that left too few calibration, training or candidate lines were skipped as in E2. "
              "LGO-CS rows are post hoc (Amendment 2); for RKHS and LightGBM their fold models share hyperparameters tuned once on all non-candidate lines.", "",
              pooled_table(d, ["Design", "Score model"]), ""]

    # Table S2: q = 0.1, release
    p = unify_alpha_free(pd.read_csv(R / "release" / "pooled_E1E2_allgroupings.csv"))
    d = p[p.q.isin([0.1, 0.3]) & p.alpha.isin([0.1, 0.2])].sort_values(["q", "exp", "alpha", "rule"])
    d["Scenario"] = d.exp.map({"E1": "random split", "E2": "new genetic group"})
    d["Target"] = d.q.map({0.1: "top 10% (q = 0.1)", 0.3: "top 30% (q = 0.3)"})
    S += ["## Supplementary Table S2. Other definitions of the upper tail (top 10%, q = 0.1; top 30%, q = 0.3; both pre-registered), locked data", "",
          "Means over dataset × trait × grouping units with 95% bootstrap confidence intervals over units (2,000 resamples). The validity criterion requires a pooled FDR ≤ α, an upper confidence limit ≤ α + 0.02 and at most 5% of units whose own interval lies entirely above α. " + TRUNC_NOTE + " " + RULE_NOTE, "",
          pooled_table(d, ["Target", "Scenario"]), ""]

    # Table S3: by grouping, q = 0.2, release
    p2 = unify_alpha_free(pd.read_csv(R / "release" / "pooled_E1E2.csv"))
    d = p2[(p2.exp == "E2") & (p2.q == 0.2) & p2.alpha.isin([0.1, 0.2])].sort_values(["grouping", "alpha", "rule"])
    d["Grouping"] = d.grouping.map(GROUPING).fillna(d.grouping)
    S += ["## Supplementary Table S3. New-genetic-group scenario by grouping, locked data, q = 0.2", "", "As Supplementary Table S2. " + TRUNC_NOTE + " " + RULE_NOTE, "",
          pooled_table(d, ["Grouping"]), ""]

    # Table S4: E3 group-conditional, at the level of distinct groups (A3.2)
    g3 = pd.read_csv(R / "release" / "e3_groups.csv")
    g3 = g3[g3.scope == "all evaluations"].copy()
    g3["Design"] = g3.design.map({"newgroup": "new group (historical calibration)", "local10": "local calibration, m = 10", "local20": "local calibration, m = 20"})
    g3["Rule"] = [("Split CS calibrated on the m target-group lines" if str(d).startswith("local") else RULE.get(r, r)) for d, r in zip(g3.design, g3.rule)]
    pct = lambda x: "–" if pd.isna(x) else f"{100 * x:.0f}%"
    t = pd.DataFrame({"Design": g3.Design, "Rule": g3.Rule, "α": g3.alpha, "Groups": g3.groups, "Group × trait evaluations": g3.evaluations,
                      "Groups with trait-averaged FDR > α": g3.share_groups_fdr_above_alpha.map(pct),
                      "Evaluations never selecting": g3.share_eval_never_selecting.map(pct),
                      "Of evaluations selecting: FDR > α": g3.share_ever_selecting_fdr_above_alpha.map(pct),
                      "Of evaluations selecting: FDR of returned lists > α": g3.share_ever_selecting_cfdp_above_alpha.map(pct),
                      "Mean power": g3.mean_power.round(3), "Median power": g3.median_power.round(3)})
    rl = R / "release" / "e3_returned_lists.csv"   # R00-12: pooled FDR of returned lists (cluster bootstrap over groups)
    if rl.exists():
        r3 = pd.read_csv(rl).set_index(["design", "rule", "alpha"])
        t["Pooled FDR of returned lists (95% CI)"] = [
            (f"{r3.loc[k].cfdr:.3f} [{r3.loc[k].cfdr_lo:.3f}, {r3.loc[k].cfdr_hi:.3f}]" if k in r3.index else "–")
            for k in zip(g3.design, g3.rule, g3.alpha)]
    S += ["## Supplementary Table S4. FDR within individual new groups (E3), locked data of the seven plant datasets, q = 0.2", "",
          "A group-level value is the mean over 50 partitions of the remaining groups for one target group and trait; groups are summarised by averaging over their traits. A partition without a selected line counts as FDP = 0. "
          "Local calibration was possible only in groups large enough to spare m lines, so it covers fewer evaluations; Results compare it with LGO-CS on the same group × trait evaluations; that comparison is not matched on candidate lines, because local calibration removes m lines from the candidates. "
          "The pooled FDR of returned lists (post hoc) weights each evaluation by its number of non-empty partitions, with 95% intervals from a cluster bootstrap over distinct groups (2,000 resamples).", "",
          md(t.sort_values(["Design", "α", "Rule"])), ""]

    # Table S5: E5
    s5 = pd.read_csv(R / "release" / "summary_E5.csv"); s5 = s5[s5.alpha == 0.2]
    if (R / "release" / "e8_summary.csv").exists():
        e8 = pd.read_csv(R / "release" / "e8_summary.csv"); e8 = e8[e8.rule == "LGO-CS"].assign(alpha=0.2)
        s5 = pd.concat([s5, e8], ignore_index=True)
    s5 = s5.sort_values(["design", "truth", "arch", "rule", "h2"])
    s5 = s5.assign(Rule=s5.rule.map(RULE).fillna(s5.rule), Architecture=s5.arch.map({"qtl": "100 QTL", "poly": "polygenic"}))
    s5["FDR (95% CI)"] = [ci(*x) for x in zip(s5.fdr, s5.get("fdr_lo", pd.Series(dtype=float)).reindex(s5.index), s5.get("fdr_hi", pd.Series(dtype=float)).reindex(s5.index))]
    s5["Power (95% CI)"] = [ci(*x) for x in zip(s5.power, s5.get("power_lo", pd.Series(dtype=float)).reindex(s5.index), s5.get("power_hi", pd.Series(dtype=float)).reindex(s5.index))]
    s5 = s5.rename(columns={"design": "Design", "truth": "Truth", "h2": "h²"})
    S += ["## Supplementary Table S5. Semi-synthetic experiment (E5), locked data, α = 0.2", "",
          "Seven plant datasets. Confidence intervals by cluster bootstrap over datasets (2,000 resamples; Deviation 7). LGO-CS rows come from the post hoc run E8 on the same partitions and simulated traits (Amendment 3).", "",
          md(s5[["Design", "Truth", "Architecture", "h²", "Rule", "FDR (95% CI)", "Power (95% CI)"]]), ""]

    # Table S6: E6 (development)
    f6 = R / "dev" / "pooled_E6.csv"
    if f6.exists():
        d = unify_alpha_free(pd.read_csv(f6)); d = d[(d.q == 0.2) & (d.alpha == 0.2)].sort_values(["grouping", "rule"])
        d["Grouping"] = d.grouping.map(GROUPING).fillna(d.grouping)
        S += ["## Supplementary Table S6. Sensitivity to the number of genetic clusters (E6), development data, α = 0.2, q = 0.2", "", "As Supplementary Table S2.", "",
              pooled_table(d, ["Grouping"]), ""]

    rel = R / "release"
    if (rel / "strata_E1E2.csv").exists():
        st = pd.read_csv(rel / "strata_E1E2.csv"); st = unify_alpha_free(st[st.rule.isin(["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "truncation"])])
        # R00-23: unit intervals of the seven-plant and all-nine strata are those of Table 2 and Supplementary Table S9
        srcs = {"plant": p, "all": unify_alpha_free(pd.read_csv(rel / "pooled_E1E2_allgroupings_with_external.csv"))}
        for i, r in st.iterrows():
            if r.stratum in srcs:
                c = canonical_ci(srcs[r.stratum], r.exp, r.rule, r.alpha, {"fdr": r.fdr})
                if c is not None:
                    st.loc[i, ["fdr_lo", "fdr_hi"]] = [c.fdr_lo, c.fdr_hi]
        lab = {"all": "all nine datasets", "plant": "seven plant datasets", "devlines": "locked lines of wheat, rice, pine", "independent": "barley, bean, lentil, soybean"}
        t = pd.DataFrame({"Scenario": st.exp.map({"E1": "random split", "E2": "new genetic group"}), "Data": st.stratum.map(lab),
                          "Rule": st.rule.map(RULE).fillna(st.rule), "α": st.alpha, "Units": st.units, "Datasets": st.datasets,
                          "FDR (unit CI)": [ci(*x) for x in zip(st.fdr, st.fdr_lo, st.fdr_hi)],
                          "FDR (dataset-level CI)": [ci(*x) for x in zip(st.fdr, st.fdr_lo2, st.fdr_hi2)],
                          "Lists returned": st.p_nonempty.map(lambda x: f"{100 * x:.0f}%"),
                          "FDR of returned lists (dataset-level CI)": [ci(*x) for x in zip(st.cfdr, st.cfdr_lo2, st.cfdr_hi2)],
                          "Power (dataset-level CI)": [ci(*x) for x in zip(st.power, st.power_lo2, st.power_hi2)]})
        S += ["## Supplementary Table S7. Primary endpoints by data stratum, locked data, q = 0.2 (post hoc, Amendment 3)", "",
              "Unit CI: bootstrap over units; dataset-level CI: two-stage bootstrap over datasets and then units (2,000 resamples). Only the candidates are new for the locked lines of the development datasets; the four independent datasets were never used to set any rule or parameter. The unit intervals of the seven-plant rows are those of Table 2 and those of the all-nine-dataset rows those of Supplementary Table S9; rules without α (truncation, plug-in) carry one interval for all α.", "",
              md(t), ""]
    if (rel / "e7_frontier.csv").exists():
        fr = pd.read_csv(rel / "e7_frontier.csv")
        # R00-23: rows that repeat a Table 2 estimate print the Table 2 interval
        for i, r in fr.iterrows():
            rule = "truncation" if r.rule == "trunc0.2" else r.rule
            if str(r.rule).startswith("trunc") and r.rule != "trunc0.2":
                continue
            c = canonical_ci(p, {"random": "E1", "newgroup": "E2"}[r.design], rule, r.alpha, {"fdr": r.fdr, "power": r.power})
            if c is not None:
                fr.loc[i, ["fdr_lo", "fdr_hi", "power_lo", "power_hi"]] = [c.fdr_lo, c.fdr_hi, c.power_lo, c.power_hi]
        fr = pd.DataFrame({"Scenario": fr.design.map({"random": "random split", "newgroup": "new genetic group"}),
                           "Rule": fr.rule,
                           "α": fr.alpha.map(lambda a: "–" if pd.isna(a) else a), "Units": fr.units, "FDR (95% CI)": [ci(*x) for x in zip(fr.fdr, fr.fdr_lo, fr.fdr_hi)],
                           "Power (95% CI)": [ci(*x) for x in zip(fr.power, fr.power_lo, fr.power_hi)], "Lists returned": fr.p_nonempty.map(lambda x: f"{100 * x:.0f}%"),
                           "FDR of returned lists": fr.cfdr.map(lambda x: "–" if pd.isna(x) else f"{x:.3f}"), "Mean list size": fr.mean_nsel.round(2)})
        fr["Rule"] = fr.Rule.map(lambda r: f"Truncation, top {100 * float(r[5:]):g}%" if r.startswith("trunc") else RULE.get(r, r))
        mt = pd.read_csv(rel / "e7_matched.csv")
        mt = pd.DataFrame({"Scenario": mt.design.map({"random": "random split", "newgroup": "new genetic group"}), "Rule": mt.rule.map(RULE).fillna(mt.rule),
                           "α": mt.alpha, "Units with a list": mt.units_ne,
                           "FDR of returned lists: rule": mt.cfdp_rule.round(3), "FDR of returned lists: size-matched truncation": mt.cfdp_trunc.round(3),
                           "Difference (dataset-level CI)": [ci(*x) for x in zip(mt.d_cfdp, mt.d_cfdp_lo2, mt.d_cfdp_hi2)],
                           "Power difference (dataset-level CI)": [ci(*x) for x in zip(mt.d_power, mt.d_power_lo2, mt.d_power_hi2)]})
        th = pd.read_csv(rel / "e7_threshold.csv")
        th = pd.DataFrame({"Scenario": th.design.map({"random": "random split", "newgroup": "new genetic group"}),
                           "Rule": th.rule.map(lambda r: RULE.get(r.replace("_cN", ""), r) + (", c from all non-candidate lines" if r.endswith("_cN") else ", c from training lines")),
                           "α": th.alpha, "Units": th.units, "FDR (95% CI)": [ci(*x) for x in zip(th.fdr, th.fdr_lo, th.fdr_hi)], "Power": th.power.round(3),
                           "Share of units with CI > α": th.share_units_ci_above_alpha.round(3), "Criterion met": th.valid.map({True: "yes", False: "no"})})
        S += ["## Supplementary Table S8. Post hoc analyses E7 on the locked data (Amendment 3), seven plant datasets, q = 0.2", "",
              "(a) Truncation of fixed fractions of the candidates and the α-controlled rules (FDR–power frontier). (b) Each rule against truncation of exactly as many lines in the same partition; with the GBLUP score, the split conformal rules select the top-ranked candidates, so their lists are identical to size-matched truncation. (c) Threshold c computed from all non-candidate lines instead of the training lines; the rows with c from the training lines repeat the main analysis with an independent bootstrap of the unit intervals, so their share of units above α can differ by one unit from Table 2 (for LGO-CS at α = 0.2, 7 instead of 6 of 124 units; see the seed-stability analysis in Results); both threshold definitions are resampled in the same draw, so each row compares like with like. Intervals: bootstrap over units unless stated; in (a), the top-20% truncation row and the rows of the α-controlled rules repeat estimates of the main analysis and print the same intervals as Table 2 (and as the main analysis at α = 0.05 and 0.3).", "",
              "(a)", "", md(fr), "", "(b)", "", md(mt), "", "(c)", "", md(th), ""]
    fx = rel / "pooled_E1E2_allgroupings_with_external.csv"
    if fx.exists():
        d = unify_alpha_free(pd.read_csv(fx)); d = d[(d.q == 0.2) & d.alpha.isin([0.1, 0.2])].sort_values(["exp", "alpha", "rule"])
        d["Scenario"] = d.exp.map({"E1": "random split", "E2": "new genetic group"})
        S += ["## Supplementary Table S9. All nine datasets pooled (pig and oyster included), locked data, q = 0.2", "",
              "As originally analysed before Deviation 8; shown for comparison. " + RULE_NOTE + " " + TRUNC_NOTE + " The all-nine-dataset rows of Supplementary Table S7 print the same intervals.", "", pooled_table(d, ["Scenario"]), ""]
    ls = R / "release" / "list_sizes.csv"   # R00-01: size distribution of returned lists for every rule
    if ls.exists():
        L = pd.read_csv(ls); L = L[L.alpha.isin([0.1, 0.2])].copy()
        L["Scenario"] = L.exp.map({"E1": "random split", "E2": "new genetic group"}); L["Rule"] = L.rule.map(RULE).fillna(L.rule)
        L["order"] = L.rule.map({r: i for i, r in enumerate(["LGO-CS", "RM-CS", "CS-shared", "CS-z", "WCS-r", "WBH-r", "bayesFDR", "interval", "plugin", "truncation"])})
        L = L.sort_values(["exp", "alpha", "order"])
        t = pd.DataFrame({"Scenario": L.Scenario, "α": L.alpha, "Rule": L.Rule, "Returned lists": L.lists,
                          "Median size [IQR]": [f"{m:.0f} [{a:.0f}–{b:.0f}]" for m, a, b in zip(L["median"], L.q25, L.q75)],
                          "90th percentile": L.q90.map(lambda v: f"{v:.0f}"),
                          "Lists of one line": L.share_size1.map(lambda v: f"{100 * v:.0f}%"),
                          "Lists of ≤ 3 lines": L.share_le3.map(lambda v: f"{100 * v:.0f}%")})
        S += ["## Supplementary Table S10. Size of returned lists, locked data of the seven plant datasets, q = 0.2 (post hoc, Amendment 3)", "",
              "Distribution of the number of selected lines over all non-empty selections (replicate × trait × grouping), pooled over datasets. "
              "Empty selections are excluded; how often a list was returned is given in Table 2. Truncation and plug-in do not depend on α. "
              "The FDR of returned lists at α = 0.05–0.3 for the conformal designs (LGO-CS, RM-CS, shared calibration), the Bayesian FDR rule and the one-sided interval is in Supplementary Table S8(a); for the remaining rules at α = 0.1 and 0.2 it is in Table 2 (pooled) and Supplementary Table S3 (by grouping).", "", md(t.drop(columns=[])), ""]
    S += r01_tables()
    S += pilot_tables()
    txt = "\n".join(S) + "\n"
    txt = txt.replace("wheat** (wheatG)", "wheat** (WHEATG_DEF)").replace("wheatG", "wheat").replace("WHEATG_DEF", "wheatG")   # R00-10
    (out / "Supplementary_Material.md").write_text(txt)
    print("wrote supplementary/Supplementary_Material.md")


def pilot_tables():
    """Supplementary S3 (moved main-text detail) and Tables S17-S20 (pilot-informed selection, post hoc)."""
    S = []
    mv = ROOT / "manuscript" / "build" / "08_supplementary_moved.md"
    if mv.exists():
        t = mv.read_text().split("\n", 1)[1]
        S += ["## Supplementary Methods S3 and Results S3. Details moved from the main text", "", t.replace("\n# ", "\n### ").replace("\n## ", "\n### "), ""]
    fs1 = ROOT / "manuscript" / "build" / "10_supp_figure_S1.md"
    if fs1.exists():   # Figure moved from the main text (display-item limit, review R03-13)
        S += ["## Supplementary Figure S1", "", "![](figures/release/FigS1_heritability.png)", "", fs1.read_text().strip(), ""]
    rel = R / "release"; ex = R / "exploratory"
    def summ(f, title, note):
        if not f.exists():
            return []
        d = pd.read_csv(f)
        t = pd.DataFrame({"Pilot m": d.m, "α": d.alpha, "Rule": d.rule, "Units": d.units,
                          "FDR (95% CI)": [f"{a:.3f} ({b:.3f}–{c:.3f})" for a, b, c in zip(d.FDR, d.FDR_lo, d.FDR_hi)],
                          "Power (95% CI)": [f"{a:.3f} ({b:.3f}–{c:.3f})" for a, b, c in zip(d.power, d.power_lo, d.power_hi)],
                          "Lists returned": d.p_list.map(lambda x: f"{100 * x:.0f}%"),
                          "FDR of returned lists": d.cFDR.map(lambda x: "–" if pd.isna(x) else f"{x:.3f}"),
                          "Units with FDR > α": d.share_units_fdr_above_alpha.map(lambda x: f"{100 * x:.0f}%"),
                          "Predictive ability": d.PA.round(3)})
        return [f"## {title}", "", note, "", md(t), ""]
    note = ("A random pilot of m lines of the target group is phenotyped and removed from the candidates for every rule. TRUNC: truncation; TRUNC-P: truncation with the pilot in training; "
            "LOCAL: conformal selection calibrated on the pilot only; LGO-CS: leave-group-out cross-conformal selection (no pilot); OFF-LGO: pilot-residual offsets; PM-LGO: pilot-matched LGO-CS; "
            "PM-LGO-FE: PM-LGO with fixed pilot-group intercepts; EB-FDR / PB-FDR: empirical-Bayes group-offset Bayesian FDR without / with pilot update; PPA: pilot-prevalence adaptive selection; "
            "PPA-PM: PPA with pilot-matched scores. Intervals: bootstrap over units.")
    S += summ(rel / "e15_summary.csv", "Supplementary Table S17. Pilot-informed selection on the locked data (E15, Amendment 10, post hoc), five plant datasets with eligible target groups", note)
    S += summ(rel / "e16_summary.csv", "Supplementary Table S18. Pilot-informed selection in pig and oyster (E16, Amendment 11, post hoc)",
              note + " One analysed trait per dataset: two units, so intervals are not informative.")
    f = rel / "e15_paired.csv"
    if f.exists():
        p = pd.read_csv(f)
        t = pd.DataFrame({"Pilot m": p.m, "α": p.alpha, "Rule": p.rule, "Units": p.units,
                          "Power difference vs LGO-CS (dataset-bootstrap 95% CI)": [f"{a:.3f} ({b:.3f} to {c:.3f})" for a, b, c in zip(p.d_power, p.d_power_lo, p.d_power_hi)],
                          "Power ratio": p.power_ratio.round(2),
                          "FDR difference (95% CI)": [f"{a:.3f} ({b:.3f} to {c:.3f})" for a, b, c in zip(p.d_fdr, p.d_fdr_lo, p.d_fdr_hi)],
                          "Units with higher power": p.units_better.map(lambda x: f"{100 * x:.0f}%")})
        S += ["## Supplementary Table S19. Paired comparisons with LGO-CS on the locked data (E15)", "",
              "Paired by unit (dataset × trait × grouping); two-stage bootstrap over datasets, then units within datasets (2,000 resamples). The pre-specified primary comparison (H10) is PPA-PM, α = 0.2, m = 10.", "", md(t), ""]
    f = ex / "extra_B.csv"
    if f.exists():
        b = pd.read_csv(f); b = b[b.rule.isin(["TRUNC", "LGO-CS", "PM-LGO", "PM-LGO-FE", "PPA", "PPA-PM"])]
        t = b.pivot_table(index=["alpha", "h2", "tau2"], columns="rule", values=["FDR", "power"]).round(3)
        t.columns = [f"{v} {r}" for v, r in t.columns]; t = t.reset_index().rename(columns={"alpha": "α", "h2": "h²", "tau2": "τ²"})
        S += ["## Supplementary Table S20. Semi-synthetic simulation with known truth (development genotypes, post hoc)", "",
              "y = √h²·g + √(1 − h²)·e + d_group, d_group ~ N(0, τ²) independent of genotype; pilot m = 10; 25 simulated datasets per setting; every genetic cluster with at least 25 lines is the target in turn.", "", md(t), ""]
    f = ex / "r03_ci_v7.csv"
    if f.exists():
        d = pd.read_csv(f); d = d[d.rule.isin(["TRUNC-P", "TRUNC-PPS", "LGO-CS", "LGO-CS-P", "PM-LGO", "PM-LGO-FE", "PPA-PM"])].sort_values(["m", "alpha", "rule"])
        t = pd.DataFrame({"Pilot m": d.m, "α": d.alpha, "Rule": d.rule, "Target groups": d.clusters,
                          "FDR (95% CI)": [f"{a:.3f} ({b:.3f}–{c:.3f})" for a, b, c in zip(d.FDR, d.FDR_lo, d.FDR_hi)],
                          "Power (95% CI)": [f"{a:.3f} ({b:.3f}–{c:.3f})" for a, b, c in zip(d.power, d.power_lo, d.power_hi)],
                          "Pilot-credited power": d.power_pilot_credit.round(3),
                          "Target groups with FDR > α": d.share_clusters_fdr_above_alpha.map(lambda x: f"{100 * x:.0f}%"),
                          "Pooled criterion": d.valid.map({True: "met", False: "not met"})})
        S += ["## Supplementary Table S21. Comparators added in response to review (Amendment 12; development pool, post hoc)", "",
              "LGO-CS-P: LGO-CS with the target pilot added to every fold's training set, without calibration pilots. TRUNC-PPS: truncation with the pilot in training, list size = pilot share above c × number of candidates. "
              "Pilot-credited power counts the pilot's own lines above c as found. Intervals: bootstrap over target groups (2,000 resamples). Existing rules reproduce run pilot_v6 exactly.", "", md(t), ""]
    return S


if __name__ == "__main__":
    main()
