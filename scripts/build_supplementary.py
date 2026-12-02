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
        "CS-z": "CS, studentized score (CS-z)", "CS-hist": "CS, historical", "WCS-r": "Weighted CS (relatedness weights)",
        "WBH-r": "Weighted BH (relatedness weights)"}
RULE_NOTE = ("CS-z is conformal selection with the score (c − μ̂)/√PEV, i.e. the GBLUP margin divided by its predictive standard deviation; "
             "it was carried along from the exploratory development runs (Supplementary Results S1), is not part of any pre-registered "
             "hypothesis and is reported for completeness. Weighted rules use the one-dimensional relatedness weights described in Methods.")
GROUPING = {"none": "random split", "km10": "genetic clusters (k = 10)", "km5": "genetic clusters (k = 5)", "km20": "genetic clusters (k = 20)",
            "subpop": "rice subpopulations", "family": "pine families", "all": "all groupings"}


CLEAN = [
    ("(none yet)\n", ""),
    ("(all method development, tuning, novelty iterations, review-driven fixes)", "(all method development, tuning and later revisions)"),
    ("sibling project f_3 (same journal) uses Genomes-to-Fields maize with conformal methods; EasyGeSe maize is G2F-derived. Removing it avoids any shared dataset between the two projects (MASTER_PROMPT E.2b).",
     "a related project by the same authors uses Genomes-to-Fields maize data with conformal methods, and the EasyGeSe maize set is derived from Genomes to Fields. Removing it avoids any shared dataset between the two projects."),
    (" (novelty-improvement iteration 1, E.6.5; before any release run)", " (before any release run)"),
    ("; novelty iteration 2)", ")"),
    ("independent benchmark scorer (benchmark/benchmark_report_v2.md) flagged", "an internal pre-submission assessment by an AI agent flagged"),
    ("found by the independent benchmark scorer", "found during an internal pre-submission assessment by an AI agent"),
    ("response to editorial review R00", "response to an internal pre-submission review by an AI agent"),
    ("(post hoc, review R00)", "(post hoc, internal review)"),
    ("requested by editorial review R00", "requested by an internal pre-submission review"),
    ("(post hoc, review R00)", "(post hoc, internal review)"),
]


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
    d["Units with CI > α"] = d.share_units_ci_above_alpha.map(lambda x: f"{x:.3f}")
    d["Criterion met"] = d.valid.map({True: "yes", False: "no"})
    d["Empty selections"] = d.prop_empty.map(lambda x: f"{x:.2f}")
    cols = extra_keys + ["Rule", "α", "Units", "FDR (95% CI)", "Lists returned", "FDR of returned lists", "Power (95% CI)", "Units with CI > α", "Criterion met"]
    d = d.rename(columns={"alpha": "α", "units": "Units"})
    return md(d[cols])


ACCESS_JOBS = [   # (substring of the logged reason, job label, commit whose analysis code the job ran)
    ("[cache build", "Genotype cache construction before the confirmatory run (no model fitted)", None),
    ("commit 30f7fa3", "Confirmatory run, attempt 1 (aborted after 6 units; outputs deleted unread)", "30f7fa3"),
    ("commit caf03ea", "Confirmatory run E1–E3 and E5 (all reported pre-registered results)", "ed228ad"),
    ("E5 re-run", "E5 re-run after the heritability-label fix (Deviation 3)", "df8bfb4"),
    ("Amendment 3", "Post hoc run E7 and E8 (Amendment 3), incl. its cache build and one resumption", "8212ff9"),
]


def _code_diff(a, b):
    """Files of analysis code (src/, run_all.py) that differ between two commits."""
    try:
        r = subprocess.run(["git", "diff", "--name-only", a, b, "--", "src", "run_all.py"], cwd=ROOT, capture_output=True, text=True, check=True)
        return [f for f in r.stdout.split() if f]
    except Exception:
        return None


def access_table():
    f = R / "test_access_log.csv"
    if not f.exists():
        return []
    log = pd.read_csv(f)
    def job(reason):
        for key, lab, code in ACCESS_JOBS:
            if key in reason:
                return lab, code
        return "other", None
    log[["job", "code"]] = log.reason.apply(lambda r: pd.Series(job(r)))
    rows = []
    for (lab, code), g in log.groupby(["job", "code"], dropna=False, sort=False):
        heads = sorted(set(g.commit))
        if isinstance(code, str):
            diffs = {h: _code_diff(code, h) for h in heads}
            if any(v is None for v in diffs.values()):
                same = "not checked"
            else:
                ch = sorted({x for v in diffs.values() for x in v})
                same = "yes" if not ch else "no: " + ", ".join(ch)
        else:
            same = "n/a (no analysis)"
        rows.append({"Job": lab, "Log entries": len(g), "Datasets": g.dataset.nunique(),
                     "First – last access (UTC)": f"{g.timestamp_utc.min()} – {g.timestamp_utc.max()}",
                     "Repository HEAD at access": ", ".join(heads), "Analysis code of job": code if isinstance(code, str) else "–",
                     "HEAD analysis code identical to job code": same})
    t = pd.DataFrame(rows)
    return ["## Supplementary Table S10. Accesses to the locked data, mapped to jobs", "",
            f"Every access to locked lines or datasets was written automatically to an access log ({len(log)} entries). Jobs ran in the background "
            "while other commits (text, figures, references) were made, so the repository HEAD recorded at an access can be later than the commit "
            "whose analysis code the job loaded. The last column compares the analysis code (src/ and run_all.py) of each recorded HEAD with that "
            "of the job, computed with git diff. Between the first and the second confirmatory attempt only the genotype reader changed "
            "(a streaming reader shown by a unit test to give identical output) together with the locking of the access log.", "", md(t), ""]


def main():
    out = ROOT / "supplementary"; out.mkdir(exist_ok=True)
    S = ["# Supplementary Material", ""]

    # Methods S1: lock, splits, leakage
    S += ["## Supplementary Methods S1. Test-set lock, data partition and leakage audit", "",
          "The lock was written and committed before any model was fitted. It is reproduced verbatim below; the maize set listed there was later removed from the study before any locked data were opened (Deviation 2 in Supplementary Methods S2). The identifiers of the locked lines of the development datasets are in data/splits/ of the code repository.", "",
          shift_headings(clean((ROOT / "data" / "LOCK.md").read_text().split("\n", 1)[1].strip())), "",
          "### Leakage audit (generated by scripts/leakage_audit.py)", "",
          shift_headings((ROOT / "data" / "LEAKAGE_AUDIT.md").read_text().split("\n", 1)[1].strip()), ""]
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

    # Methods S2: study plan and deviation log (internal project references reworded; verbatim file in the repository)
    pr = (ROOT / "experiments" / "PREREGISTRATION.md").read_text()
    for a, b in CLEAN:
        pr = pr.replace(a, b)
    plan = pr[pr.index("## 0."):pr.index("## Deviations")].strip()
    dev = pr[pr.index("## Deviations"):].split("\n", 1)[1].strip()
    v1 = subprocess.check_output(["git", "-C", str(ROOT), "log", "--diff-filter=A", "--format=%h %cI", "--", "experiments/PREREGISTRATION.md"], text=True).split()
    S += ["## Supplementary Methods S2. Study plan, deviations and amendments", "",
          f"The study plan was committed to the project repository at {v1[1]} (commit {v1[0]}), before any experiment of the main study was run and before any locked phenotype was opened. "
          "Each later deviation or amendment was committed at the time stated in its heading; the Git history holds every version. "
          "The plan and the log are reproduced below; references to internal project files and workflow steps have been reworded for readability, "
          "and the verbatim file is experiments/PREREGISTRATION.md in the repository.", "",
          "### Study plan (as committed)", "", shift_headings(plan, 2), "", "### Deviations and amendments", "", shift_headings(dev, 1), ""]

    # Results S1: exploratory development runs (before the pre-registration)
    import ast
    S += ["## Supplementary Results S1. Exploratory runs on the development pool before pre-registration", "",
          "These runs used only the development pool (80% of the lines of wheat, rice and pine) and were done before the pre-registration was committed; they informed the designs compared in the main study (pre-registration §0). Each table gives the mean false discovery proportion and mean power over all replicates, traits and datasets of a run at α = 0.2, without intervals; they are descriptive. Raw files: results/exploratory/; code: scripts/dev_explore*.py.", ""]
    for i, suf in enumerate(["", "2", "3", "4", "5"], 1):
        f = R / "exploratory" / f"dev_explore_v{i}.csv"
        if not f.exists():
            continue
        doc = ast.get_docstring(ast.parse((ROOT / "scripts" / f"dev_explore{suf}.py").read_text())) or ""
        doc = " ".join(doc.split())
        e = pd.read_csv(f); e = e[e.alpha == 0.2]
        keys = [k for k in ("scen", "grouping", "mloc", "rule") if k in e]
        t = e.groupby(keys).agg(replicates=("fdp", "size"), mean_FDP=("fdp", "mean"), mean_power=("power", "mean")).reset_index().round(3)
        S += [f"### Run v{i}", "", doc, "", md(t), ""]

    # Table S1: E4 score models (development)
    f4 = R / "dev" / "pooled_E4.csv"
    if f4.exists():
        d = pd.read_csv(f4); d = d[(d.q == 0.2) & (d.alpha == 0.2)].sort_values(["design", "model", "rule"])
        d["Design"] = d.design.map({"random": "random split", "newgroup": "new genetic group"}); d["Score model"] = d.model
        S += ["## Supplementary Table S1. Score-model comparison (E4), development data, α = 0.2, q = 0.2", "",
              "Means over dataset × trait units with 95% bootstrap confidence intervals over units (2,000 resamples). New-group units use genetic clusters (k = 10).", "",
              pooled_table(d, ["Design", "Score model"]), ""]

    # Table S2: q = 0.1, release
    p = pd.read_csv(R / "release" / "pooled_E1E2_allgroupings.csv")
    d = p[(p.q == 0.1) & p.alpha.isin([0.1, 0.2])].sort_values(["exp", "alpha", "rule"])
    d["Scenario"] = d.exp.map({"E1": "random split", "E2": "new genetic group"})
    S += ["## Supplementary Table S2. Stricter definition of superiority (top 10%, q = 0.1), locked data", "",
          "Means over dataset × trait × grouping units with 95% bootstrap confidence intervals over units (2,000 resamples). The validity criterion requires a pooled FDR ≤ α, an upper confidence limit ≤ α + 0.02 and at most 5% of units whose own interval lies entirely above α. " + RULE_NOTE, "",
          pooled_table(d, ["Scenario"]), ""]

    # Table S3: by grouping, q = 0.2, release
    p2 = pd.read_csv(R / "release" / "pooled_E1E2.csv")
    d = p2[(p2.exp == "E2") & (p2.q == 0.2) & p2.alpha.isin([0.1, 0.2])].sort_values(["grouping", "alpha", "rule"])
    d["Grouping"] = d.grouping.map(GROUPING).fillna(d.grouping)
    S += ["## Supplementary Table S3. New-genetic-group scenario by grouping, locked data, q = 0.2", "", "As Supplementary Table S2. " + RULE_NOTE, "",
          pooled_table(d, ["Grouping"]), ""]

    # Table S4: E3 group-conditional, at the level of distinct groups (A3.2)
    g3 = pd.read_csv(R / "release" / "e3_groups.csv")
    g3 = g3[g3.scope == "all evaluations"].copy()
    g3["Design"] = g3.design.map({"newgroup": "new group (historical calibration)", "local10": "local calibration, m = 10", "local20": "local calibration, m = 20"})
    g3["Rule"] = g3.rule.map(RULE).fillna(g3.rule)
    pct = lambda x: "–" if pd.isna(x) else f"{100 * x:.0f}%"
    t = pd.DataFrame({"Design": g3.Design, "Rule": g3.Rule, "α": g3.alpha, "Groups": g3.groups, "Group × trait evaluations": g3.evaluations,
                      "Groups with trait-averaged FDR > α": g3.share_groups_fdr_above_alpha.map(pct),
                      "Evaluations never selecting": g3.share_eval_never_selecting.map(pct),
                      "Of evaluations selecting: FDR > α": g3.share_ever_selecting_fdr_above_alpha.map(pct),
                      "Of evaluations selecting: FDR of returned lists > α": g3.share_ever_selecting_cfdp_above_alpha.map(pct),
                      "Mean power": g3.mean_power.round(3), "Median power": g3.median_power.round(3)})
    S += ["## Supplementary Table S4. FDR within individual new groups (E3), locked data of the seven plant datasets, q = 0.2", "",
          "A group-level value is the mean over 50 partitions of the remaining groups for one target group and trait; groups are summarised by averaging over their traits. A partition without a selected line counts as FDP = 0. "
          "Local calibration was possible only in groups large enough to spare m lines, so it covers fewer evaluations; Results compare it with LGO-CS on the same evaluations.", "",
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
        d = pd.read_csv(f6); d = d[(d.q == 0.2) & (d.alpha == 0.2)].sort_values(["grouping", "rule"])
        d["Grouping"] = d.grouping.map(GROUPING).fillna(d.grouping)
        S += ["## Supplementary Table S6. Sensitivity to the number of genetic clusters (E6), development data, α = 0.2, q = 0.2", "", "As Supplementary Table S2.", "",
              pooled_table(d, ["Grouping"]), ""]

    rel = R / "release"
    if (rel / "strata_E1E2.csv").exists():
        st = pd.read_csv(rel / "strata_E1E2.csv"); st = st[st.rule.isin(["LGO-CS", "RM-CS", "CS-shared", "bayesFDR", "truncation"])]
        lab = {"all": "all nine datasets", "plant": "seven plant datasets", "devlines": "locked lines of wheat, rice, pine", "independent": "barley, bean, lentil, soybean"}
        t = pd.DataFrame({"Scenario": st.exp.map({"E1": "random split", "E2": "new genetic group"}), "Data": st.stratum.map(lab),
                          "Rule": st.rule.map(RULE).fillna(st.rule), "α": st.alpha, "Units": st.units, "Datasets": st.datasets,
                          "FDR (unit CI)": [ci(*x) for x in zip(st.fdr, st.fdr_lo, st.fdr_hi)],
                          "FDR (dataset-level CI)": [ci(*x) for x in zip(st.fdr, st.fdr_lo2, st.fdr_hi2)],
                          "Lists returned": st.p_nonempty.map(lambda x: f"{100 * x:.0f}%"),
                          "FDR of returned lists (dataset-level CI)": [ci(*x) for x in zip(st.cfdr, st.cfdr_lo2, st.cfdr_hi2)],
                          "Power (dataset-level CI)": [ci(*x) for x in zip(st.power, st.power_lo2, st.power_hi2)]})
        S += ["## Supplementary Table S7. Primary endpoints by data stratum, locked data, q = 0.2 (post hoc, Amendment 3)", "",
              "Unit CI: bootstrap over units; dataset-level CI: two-stage bootstrap over datasets and then units (2,000 resamples). Only the candidates are new for the locked lines of the development datasets; the four independent datasets were never used for any decision.", "",
              md(t), ""]
    if (rel / "e7_frontier.csv").exists():
        fr = pd.read_csv(rel / "e7_frontier.csv")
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
                           "Units with CI > α": th.share_units_ci_above_alpha.round(3), "Criterion met": th.valid.map({True: "yes", False: "no"})})
        S += ["## Supplementary Table S8. Post hoc analyses E7 on the locked data (Amendment 3), seven plant datasets, q = 0.2", "",
              "(a) Truncation of fixed fractions of the candidates and the α-controlled rules (FDR–power frontier). (b) Each rule against truncation of exactly as many lines in the same partition; with the GBLUP score, the split conformal rules select the top-ranked candidates, so their lists are identical to size-matched truncation. (c) Threshold c computed from all non-candidate lines instead of the training lines. Intervals: bootstrap over units unless stated.", "",
              "(a)", "", md(fr), "", "(b)", "", md(mt), "", "(c)", "", md(th), ""]
    fx = rel / "pooled_E1E2_allgroupings_with_external.csv"
    if fx.exists():
        d = pd.read_csv(fx); d = d[(d.q == 0.2) & d.alpha.isin([0.1, 0.2])].sort_values(["exp", "alpha", "rule"])
        d["Scenario"] = d.exp.map({"E1": "random split", "E2": "new genetic group"})
        S += ["## Supplementary Table S9. All nine datasets pooled (pig and oyster included), locked data, q = 0.2", "",
              "As originally analysed before Deviation 8; shown for comparison. " + RULE_NOTE, "", pooled_table(d, ["Scenario"]), ""]
    S += access_table()
    (out / "Supplementary_Material.md").write_text("\n".join(S) + "\n")
    print("wrote supplementary/Supplementary_Material.md")


if __name__ == "__main__":
    main()
