#!/usr/bin/env python3
"""Every number quoted in the manuscript, computed from machine-generated result files (MASTER_PROMPT I.3).

Writes results/manuscript_numbers.json: {key: formatted string}. The manuscript sources use {{key}} placeholders,
which scripts/render_manuscript.py fills from this file. Key families:
  pool.<scope>.<exp>.<grouping|all>.<rule>.a<alpha>.q<q>.<fdr|fdr_lo|fdr_hi|power|power_lo|power_hi|share|units|empty|seldiff>
  pair.<scope>.<E1|E2>.a<alpha>.<A>_vs_<B>.<median|lo|hi|mean|p|p_holm|n>
  e3.<design>.<rule>.<mean_fdr|p90_fdr|share_above|share_ci_above|power|groups>        (release, alpha 0.2, q 0.2)
  e5.<scope>.<design>.h<h2>.<arch>.<truth>.<rule>.<fdr|power>                          (alpha 0.2, q 0.2)
  e4.<design>.<model>.<rule>.<fdr|power|valid|units>                                    (development, alpha 0.2, q 0.2)
  e6.<grouping>.<rule>.<fdr|power>                                                     (development, alpha 0.2, q 0.2)
  e1s.<fixed|redrawn>.<rule>.a<alpha>.<units|fdr|share>   post hoc: E1 release units by candidate design
  meta.*, groups.*, env.*, t1.*, release.*, prereg.*
"""
import json, glob
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
OUT = R / "manuscript_numbers.json"
N = {}


def f3(x):
    return f"{x:.3f}"


def fp(p):
    if p < 0.001:
        return "< 0.001"
    return f"= {p:.3f}" if p < 0.1 else f"= {p:.2f}"


def ak(a):
    return f"a{a:g}"


def pooled(scope):
    for fn, gcol in (("pooled_E1E2.csv", True), ("pooled_E1E2_allgroupings.csv", False)):
        d = pd.read_csv(R / scope / fn)
        for _, r in d.iterrows():
            g = r["grouping"] if gcol else "all"
            if gcol and r["exp"] == "E1":
                g = "none"
            base = f"pool.{scope}.{r.exp}.{g}.{r.rule}.{ak(r.alpha)}.q{r.q:g}"
            for k in ("fdr", "fdr_lo", "fdr_hi", "power", "power_lo", "power_hi"):
                N[f"{base}.{k}"] = f3(r[k])
            N[f"{base}.share"] = f"{100 * r.share_units_ci_above_alpha:.1f}%"
            N[f"{base}.units"] = str(int(r.units))
            N[f"{base}.empty"] = f"{100 * r.prop_empty:.0f}%"
            N[f"{base}.seldiff"] = f"{r.seldiff:.2f}"
            N[f"{base}.valid"] = "yes" if bool(r.valid) else "no"
            N[f"{base}.ne"] = f"{100 * (1 - r.prop_empty):.0f}%"                       # share of partitions with a list
            if "cfdr" in r and pd.notna(r.get("cfdr")):                                   # Amendment 3: error of returned lists
                for k in ("cfdr", "cfdr_lo", "cfdr_hi"):
                    N[f"{base}.{k}"] = f3(r[k])
                N[f"{base}.cshare"] = f"{100 * r.share_units_cfdp_above_alpha:.0f}%"
                N[f"{base}.nsel_ne"] = f"{r.nsel_nonempty_median:g}"
                N[f"{base}.units_ne"] = str(int(r.units_nonempty))


def paired(scope):
    s = json.loads((R / scope / "statistics.json").read_text())
    for key, v in s["paired_power_comparisons"].items():
        exp, a, comp = key.split("|")
        A, B = [x.strip() for x in comp.split(" vs ")]
        base = f"pair.{scope}.{exp}.{a.replace('alpha=', 'a')}.{A}_vs_{B}"
        N[f"{base}.median"] = f3(v["median_diff"]); N[f"{base}.mean"] = f3(v["mean_diff"])
        N[f"{base}.lo"] = f3(v["ci_lo"]); N[f"{base}.hi"] = f3(v["ci_hi"])
        N[f"{base}.p"] = fp(v["p"]); N[f"{base}.p_holm"] = fp(v["p_holm"]); N[f"{base}.n"] = str(int(v["n_units"]))
        if "hl" in v:
            N[f"{base}.hl"] = f3(v["hl"]); N[f"{base}.hl_lo"] = f3(v["hl_lo"]); N[f"{base}.hl_hi"] = f3(v["hl_hi"])
    return s


def e3(s):
    for r in s["E3_conditional"]:
        b = f"e3.{r['design']}.{r['rule']}"
        N[f"{b}.mean_fdr"] = f3(r["mean_fdr"]); N[f"{b}.p90_fdr"] = f3(r["p90_fdr"]); N[f"{b}.power"] = f3(r["power"])
        N[f"{b}.share_above"] = f"{100 * r['share_groups_fdr_above_alpha']:.1f}%"
        N[f"{b}.share_ci_above"] = f"{100 * r['share_groups_ci_above_alpha']:.1f}%"
        N[f"{b}.groups"] = str(int(r["groups"]))


def e5(scope):
    d = pd.read_csv(R / scope / "summary_E5.csv"); d = d[d.alpha == 0.2]
    for _, r in d.iterrows():
        b = f"e5.{scope}.{r.design}.h{r.h2:g}.{r.arch}.{r.truth}.{r.rule}"
        N[f"{b}.fdr"] = f3(r.fdr); N[f"{b}.power"] = f3(r.power)
    # averaged over architectures, by design x h2 x truth (RM-CS, LGO-CS absent in E5)
    for (des, h2, truth, rule), g in d.groupby(["design", "h2", "truth", "rule"]):
        N[f"e5.{scope}.{des}.h{h2:g}.mean.{truth}.{rule}.fdr"] = f3(g.fdr.mean())
    for (des, truth, rule), g in d.groupby(["design", "truth", "rule"]):
        N[f"e5.{scope}.{des}.range.{truth}.{rule}.fdr"] = f"{g.fdr.min():.3f}–{g.fdr.max():.3f}"
        words = ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
        n_above = int((g.fdr > 0.2).sum())
        N[f"e5.{scope}.{des}.n_above.{truth}.{rule}"] = words[n_above] if n_above < len(words) else str(n_above)
        N[f"e5.{scope}.{des}.n_settings.{truth}.{rule}"] = words[len(g)] if len(g) < len(words) else str(len(g))


def dev_only():
    for name, cols in (("E4", ["design", "model", "rule"]), ("E6", ["design", "grouping", "rule"])):
        d = pd.read_csv(R / "dev" / f"pooled_{name}.csv"); d = d[(d.alpha == 0.2) & (d.q == 0.2)]
        for _, r in d.iterrows():
            b = (f"e4.{r.design}.{r.model}.{r.rule}" if name == "E4" else f"e6.{r.design}.{r.grouping}.{r.rule}")
            N[f"{b}.fdr"] = f3(r.fdr); N[f"{b}.power"] = f3(r.power); N[f"{b}.units"] = str(int(r.units))
            N[f"{b}.valid"] = "yes" if bool(r.valid) else "no"
            N[f"{b}.share"] = f"{100 * r.share_units_ci_above_alpha:.1f}%"
            N[f"{b}.fdr_lo"] = f3(r.fdr_lo); N[f"{b}.fdr_hi"] = f3(r.fdr_hi)
            N[f"{b}.power_lo"] = f3(r.power_lo); N[f"{b}.power_hi"] = f3(r.power_hi)
            N[f"{b}.nviol"] = str(int(round(r.share_units_ci_above_alpha * r.units)))
            N[f"{b}.ne"] = f"{100 * (1 - r.prop_empty):.0f}%"   # share of partitions with a non-empty list
            if "cfdr" in r and pd.notna(r.cfdr):   # Amendment 3: error of returned lists
                N[f"{b}.cfdr"] = f3(r.cfdr); N[f"{b}.cfdr_lo"] = f3(r.cfdr_lo); N[f"{b}.cfdr_hi"] = f3(r.cfdr_hi)


def e1_strat():
    """Post hoc (explanatory, not pre-registered): E1 release units where the candidate cohort is the fixed locked 20%
    of a development dataset (wheatG, rice, pine) versus locked datasets where candidates are re-drawn each replicate."""
    import sys; sys.path.insert(0, str(ROOT / "src"))
    from gscs import data
    u = pd.read_csv(R / "release" / "unit_summary_E1E2.csv"); u = u[(u.exp == "E1") & (u.q == 0.2) & ~u.dataset.isin(data.EXTERNAL)]  # plant-only pool (Deviation 8)
    u["kind"] = np.where(u.dataset.isin(data.DEV), "fixed", "redrawn")
    for (kind, rule, a), g in u.groupby(["kind", "rule", "alpha"]):
        b = f"e1s.{kind}.{rule}.{ak(a)}"
        N[f"{b}.units"] = str(len(g)); N[f"{b}.fdr"] = f3(g.fdr.mean())
        N[f"{b}.share"] = f"{100 * (g.fdr_lo > a).mean():.1f}%"
        N[f"{b}.max"] = f3(g.fdr.max())


def meta():
    G = json.loads((R / "meta" / "groups.json").read_text())
    for k, v in G.items():
        if not isinstance(v, dict):
            N[f"groups.{k}"] = str(v)
    t1 = pd.read_csv(ROOT / "tables" / "release" / "Table1_datasets.csv")
    tc = [c for c in t1.columns if c.lower().startswith("traits")][0]
    N["t1.n_traits_total"] = str(int(t1[tc].sum())); N["t1.n_datasets"] = str(len(t1))
    plant = ~t1["Role"].str.contains("non-plant")
    N["t1.n_traits_plant"] = str(int(t1.loc[plant, tc].sum())); N["t1.n_datasets_plant"] = str(int(plant.sum()))
    dirs = pd.read_csv(ROOT / "data" / "trait_direction.csv")
    N["t1.n_directed"] = str(int((dirs.direction != 0).sum())); N["t1.n_dir_pos"] = str(int((dirs.direction == 1).sum()))
    N["t1.n_dir_neg"] = str(int((dirs.direction == -1).sum())); N["t1.n_dir_none"] = str(int((dirs.direction == 0).sum()))
    lc = [c for c in t1.columns if c.lower().startswith("lines")][0]
    N["t1.n_lines_total"] = f"{int(t1[lc].sum()):,}"
    for _, r in t1.iterrows():
        N[f"t1.{r.Dataset}.traits"] = str(int(r[tc])); N[f"t1.{r.Dataset}.lines"] = f"{int(r[lc]):,}"
    log = pd.read_csv(R / "test_access_log.csv")
    N["release.n_access_log_rows"] = str(len(log))
    N["release.n_e5_rerun_rows"] = str(int(log.reason.str.contains("E5 re-run").sum()))
    envs = [json.loads(Path(p).read_text()) for p in glob.glob(str(R / "runs" / "*" / "*" / "release" / "*" / "*" / "env.json"))]
    e = envs[0] if envs else {}
    N["env.n_cpu"] = str(e.get("n_cpu", "NA")); N["env.python"] = str(e.get("python", "NA"))
    for line in (ROOT / "requirements.txt").read_text().splitlines():   # pinned package versions
        if "==" in line:
            k, v = line.split("=="); N[f"ver.{k.strip().lower()}"] = v.strip()
    N["env.ram_gb"] = f"{e.get('ram_gb', 0):.0f}" if e.get("ram_gb") else "NA"
    N["prereg.R_main"] = "100"   # PREREGISTRATION.md §3 (R = 100 for E1 and E2); read from run_all.FULL below
    import importlib.util
    spec = importlib.util.spec_from_file_location("run_all", ROOT / "run_all.py"); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for k, v in m.FULL.items():
        N[f"prereg.R_{k}"] = str(v["R"])
    N["prereg.R_main"] = str(m.FULL["E2"]["R"])


def runtime():
    """Runtime per replicate; cached in results/release/runtime.json because the raw file is not in Git."""
    fn, cache = R / "release" / "raw_results_E1E2.csv.gz", R / "release" / "runtime.json"
    if fn.exists():
        d = pd.read_csv(fn, usecols=["rule", "alpha", "q", "sec"])
        d = d[(d.rule == "RM-CS") & (d.alpha == 0.2) & (d.q == 0.2)]
        cache.write_text(json.dumps({"runtime.median_sec_per_replicate": f"{d.sec.median():.2f}",
                                     "runtime.max_sec_per_replicate": f"{d.sec.max():.1f}"}, indent=1))
    if cache.exists():
        N.update(json.loads(cache.read_text()))


def sens_mech():
    s1 = pd.read_csv(R / "release" / "sensitivity_S1.csv")
    for _, r in s1.iterrows():
        b = f"s1.{r.exp}.{r.rule}.{ak(r.alpha)}"
        for k in ("fdr_lo_s1", "fdr_hi_s1", "power_lo_s1", "power_hi_s1"):
            N[f"{b}.{k.replace('_s1', '')}"] = f3(r[k])
        N[f"{b}.valid"] = "yes" if bool(r.valid_s1) else "no"; N[f"{b}.datasets"] = str(int(r.datasets))
    x = json.loads((R / "dev" / "mechanism_X1.json").read_text())
    N["x1.n_groups"] = str(x["n_groups"]); N["x1.n_distinct_groups"] = str(x.get("n_distinct_groups", ""))
    lo, t1, t2, hi = x["shift_tercile_bounds"]; N["x1.t1"] = f"{t1:.2f}"; N["x1.t2"] = f"{t2:.2f}"
    for rule, v in x["rules"].items():
        b = f"x1.{rule}"
        N[f"{b}.rho_shift"] = f"{v['spearman_shift']:.2f}"; N[f"{b}.rho_rel"] = f"{v['spearman_rel']:.2f}"
        N[f"{b}.p_rel"] = fp(v["spearman_rel_p"]); N[f"{b}.p_shift"] = fp(v["spearman_shift_p"])
        N[f"{b}.beta_shift"] = f3(v["beta_shift_per_sd"]); N[f"{b}.beta_shift_lo"] = f3(v["beta_shift_ci"][0]); N[f"{b}.beta_shift_hi"] = f3(v["beta_shift_ci"][1])
        N[f"{b}.beta_rel"] = f3(v["beta_rel_per_sd"]); N[f"{b}.beta_rel_lo"] = f3(v["beta_rel_ci"][0]); N[f"{b}.beta_rel_hi"] = f3(v["beta_rel_ci"][1])
        N[f"{b}.r2"] = f"{v['r2']:.2f}"
        for t in ("low", "mid", "high"):
            N[f"{b}.above.{t}"] = f"{100 * v['share_above_alpha_by_shift_tercile'][t]:.0f}%"
            N[f"{b}.fdr.{t}"] = f3(v["mean_fdr_by_shift_tercile"][t])


def design_counts():
    """Effective partitions per unit (infeasible E2 partitions are skipped) and candidate-set sizes (release)."""
    # E4 (development): effective partitions per unit by design
    import glob as _g
    fs = _g.glob(str(R / "runs" / "E4" / "*" / "dev" / "*" / "*__none" / "metrics.csv.gz"))
    if fs:
        e4 = pd.concat([pd.read_csv(f, usecols=["design", "model", "rep", "dataset", "trait"]) for f in fs])
        n = e4[e4.model == "GBLUP"].groupby(["design", "dataset", "trait"]).rep.nunique()
        for de, v in n.groupby(level=0):
            N[f"e4.nrep.{de}.mean"] = f"{v.mean():.1f}"; N[f"e4.nrep.{de}.min"] = str(int(v.min())); N[f"e4.nrep.{de}.total"] = str(int(v.sum()))
    u = pd.read_csv(R / "release" / "unit_summary_E1E2.csv")
    u = u[(u.rule == "RM-CS") & (u.alpha == 0.2) & (u.q == 0.2)]
    for (exp, g), d in u.groupby(["exp", "grouping"]):
        N[f"nrep.{exp}.{g}.mean"] = f"{d.n_rep.mean():.0f}"; N[f"nrep.{exp}.{g}.min"] = str(int(d.n_rep.min()))
    fn = R / "release" / "raw_results_E1E2.csv.gz"
    if fn.exists():
        import sys; sys.path.insert(0, str(ROOT / "src"))
        from gscs import data
        d = pd.read_csv(fn, usecols=["rule", "alpha", "q", "exp", "dataset", "m"])
        d = d[(d.rule == "RM-CS") & (d.alpha == 0.2) & (d.q == 0.2)]
        for exp, g in d.groupby("exp"):
            for kind, h in (("dev", g[g.dataset.isin(data.DEV)]), ("locked", g[~g.dataset.isin(data.DEV)])):
                if len(h):
                    N[f"cand.{exp}.{kind}.median"] = f"{h.m.median():.0f}"; N[f"cand.{exp}.{kind}.min"] = str(int(h.m.min()))
                    N[f"cand.{exp}.{kind}.max"] = str(int(h.m.max()))
        u2 = pd.read_csv(R / "release" / "unit_summary_E1E2.csv"); u2 = u2[(u2.exp == "E2") & (u2.rule == "RM-CS") & (u2.alpha == 0.2) & (u2.q == 0.2)]
        N["units.E2.dev"] = str(int(u2.dataset.isin(data.DEV).sum())); N["units.E2.locked"] = str(int((~u2.dataset.isin(data.DEV)).sum()))


def revision():
    """Amendment 3 / Deviation 8 outputs (release)."""
    rel = R / "release"
    if (rel / "strata_E1E2.csv").exists():
        for _, r in pd.read_csv(rel / "strata_E1E2.csv").iterrows():
            b = f"st.{r.exp}.{r.stratum}.{r.rule}.{ak(r.alpha)}"
            for k in ("fdr", "fdr_lo", "fdr_hi", "fdr_lo2", "fdr_hi2", "cfdr", "cfdr_lo2", "cfdr_hi2", "power", "power_lo2", "power_hi2"):
                if pd.notna(r[k]):
                    N[f"{b}.{k}"] = f3(r[k])
            N[f"{b}.units"] = str(int(r.units)); N[f"{b}.datasets"] = str(int(r.datasets)); N[f"{b}.ne"] = f"{100 * r.p_nonempty:.0f}%"
            N[f"{b}.share"] = f"{100 * r.share_units_ci_above_alpha:.1f}%"
    if (rel / "paired_E2_twostage.csv").exists():
        for _, r in pd.read_csv(rel / "paired_E2_twostage.csv").iterrows():
            b = f"p2.{ak(r.alpha)}.{r.comparison.replace(' - ', '_vs_')}"
            for k in ("hl", "hl_lo", "hl_hi", "mean", "mean_lo", "mean_hi", "mean_lo2", "mean_hi2"):
                N[f"{b}.{k}"] = f3(r[k])
    if (rel / "paired_twostage_all.csv").exists():   # one dataset-level interval per estimate: the Table 3 column wins (R00-23)
        for _, r in pd.read_csv(rel / "paired_twostage_all.csv").iterrows():
            if r.exp == "E2":
                b = f"p2.{ak(r.alpha)}.{r.comparison.replace(' vs ', '_vs_')}"
                N[f"{b}.mean_lo2"] = f3(r.mean_lo2); N[f"{b}.mean_hi2"] = f3(r.mean_hi2)
    if (rel / "e3_groups.csv").exists():
        for _, r in pd.read_csv(rel / "e3_groups.csv").iterrows():
            b = f"e3g.{r.design}.{r.rule.replace(' ', '_')}.{ak(r.alpha)}"
            for k in ("evaluations", "groups", "evals_ever_selecting"):
                if pd.notna(r.get(k)):
                    N[f"{b}.{k}"] = str(int(r[k]))
            for k in ("share_groups_fdr_above_alpha", "share_eval_fdr_above_alpha", "share_eval_never_selecting",
                      "share_ever_selecting_fdr_above_alpha", "share_ever_selecting_cfdp_above_alpha", "p_nonempty"):
                if pd.notna(r.get(k)):
                    N[f"{b}.{k}"] = f"{100 * r[k]:.0f}%"
            for k in ("mean_power", "median_power"):
                N[f"{b}.{k}"] = f3(r[k])
    if (rel / "e3_returned_lists.csv").exists():   # R00-12: pooled FDR of returned lists in E3 (cluster bootstrap over groups)
        for _, r in pd.read_csv(rel / "e3_returned_lists.csv").iterrows():
            b = f"e3rl.{r.design}.{r.rule.replace(' ', '_')}.{ak(r.alpha)}"
            for k in ("cfdr", "cfdr_lo", "cfdr_hi", "power", "power_lo", "power_hi"):
                if k in r and pd.notna(r[k]):
                    N[f"{b}.{k}"] = f3(r[k])
            N[f"{b}.groups"] = str(int(r.groups)); N[f"{b}.evaluations"] = str(int(r.evaluations))
    if (rel / "revision_r00_summary.json").exists():
        for k, v in json.loads((rel / "revision_r00_summary.json").read_text())["unit_count_stability_E2_a0.2"].items():
            pool, rule = k.split("|"); b = f"stab.{pool}.{rule}"
            for kk in ("min", "median", "max", "units", "allowed"):
                N[f"{b}.{kk}"] = f"{v[kk]:g}"
    fx = rel / "pooled_E1E2_allgroupings_with_external.csv"
    if fx.exists():
        for _, r in pd.read_csv(fx).iterrows():
            b = f"poolx.{r.exp}.{r.rule}.{ak(r.alpha)}.q{r.q:g}"
            for k in ("fdr", "fdr_lo", "fdr_hi", "power"):
                N[f"{b}.{k}"] = f3(r[k])
            N[f"{b}.share"] = f"{100 * r.share_units_ci_above_alpha:.1f}%"; N[f"{b}.units"] = str(int(r.units))
            N[f"{b}.valid"] = "yes" if bool(r.valid) else "no"


def e7e8():
    """Amendment 3 E7/E8 (release, plant pool)."""
    rel = R / "release"
    if (rel / "e7_frontier.csv").exists():
        for _, r in pd.read_csv(rel / "e7_frontier.csv").iterrows():
            b = f"e7f.{r.design}.{r.rule}" + ("" if pd.isna(r.alpha) else f".{ak(r.alpha)}")
            for k in ("fdr", "fdr_lo", "fdr_hi", "power", "cfdr"):
                N[f"{b}.{k}"] = f3(r[k])
            N[f"{b}.ne"] = f"{100 * r.p_nonempty:.0f}%"; N[f"{b}.nsel"] = f"{r.mean_nsel:.1f}"; N[f"{b}.units"] = str(int(r.units))
    if (rel / "e7_matched.csv").exists():
        for _, r in pd.read_csv(rel / "e7_matched.csv").iterrows():
            b = f"e7m.{r.design}.{r.rule}.{ak(r.alpha)}"
            for k in ("fdr_rule", "fdr_trunc", "cfdp_rule", "cfdp_trunc", "d_cfdp", "d_cfdp_lo", "d_cfdp_hi", "d_cfdp_lo2", "d_cfdp_hi2",
                      "d_power", "d_power_lo2", "d_power_hi2"):
                N[f"{b}.{k}"] = f3(r[k])
            N[f"{b}.units_ne"] = str(int(r.units_ne))
    if (rel / "e7_threshold.csv").exists():
        for _, r in pd.read_csv(rel / "e7_threshold.csv").iterrows():
            b = f"e7t.{r.design}.{r.rule}.{ak(r.alpha)}"
            for k in ("fdr", "fdr_lo", "fdr_hi", "power", "cfdr"):
                N[f"{b}.{k}"] = f3(r[k])
            N[f"{b}.share"] = f"{100 * r.share_units_ci_above_alpha:.1f}%"; N[f"{b}.valid"] = "yes" if bool(r.valid) else "no"
    if (rel / "e8_summary.csv").exists():
        e = pd.read_csv(rel / "e8_summary.csv")
        for _, r in e.iterrows():
            b = f"e8.{r.design}.h{r.h2:g}.{r.arch}.{r.truth}.{r.rule}"
            for k in ("fdr", "fdr_lo", "fdr_hi", "power", "cfdr"):
                N[f"{b}.{k}"] = f3(r[k])
        for (des, truth, rule), g in e.groupby(["design", "truth", "rule"]):
            N[f"e8.{des}.{truth}.{rule}.fdr_min"] = f3(g.fdr.min()); N[f"e8.{des}.{truth}.{rule}.fdr_max"] = f3(g.fdr.max())
            N[f"e8.{des}.{truth}.{rule}.fdrhi_max"] = f3(g.fdr_hi.max())


def list_sizes():
    """R00-01: spread of returned-list sizes (release; scripts/list_sizes.py)."""
    f = R / "release" / "list_sizes.csv"
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            b = f"ls.{r.exp}.{r.rule}.{ak(r.alpha)}"
            for k in ("q25", "median", "q75", "q90"):
                N[f"{b}.{k}"] = f"{r[k]:.0f}"
            N[f"{b}.size1"] = f"{100 * r.share_size1:.0f}%"; N[f"{b}.le3"] = f"{100 * r.share_le3:.0f}%"
            N[f"{b}.lists"] = str(int(r.lists))


def r1():
    """Review R01 (post hoc; Amendments 4-6 and re-analyses of stored outputs). Key families:
      e9.<random|newgroup>.<all|neg>.<rule>.<fdr|fdr_lo|fdr_hi|power|share|valid|cfdr|ne|units>   (release, alpha=q=0.2)
      a4.<design>.<rule>.<seldiff|seldiff_ne|plist_sup|plist_nosup>[_lo|_hi], a4.<design>.random_fdr[_lo|_hi], a4.<design>.m_*/nsup_*
      sz.<design>.<ds|all>.<m|n_cal|n_tr|n_sup>_<p10|median|p90>, sz.<design>.<ds|all>.no_sup
      ab.<rule>.k<1|3>.<sensitivity|specificity|youden|ppv|base_rate|p_list>[_lo|_hi]
      cg.<ds>.<grouping>.<n_cal_groups|fdr|lo|hi>; h2.<ds>.<median|min|max>; rel.<ds>.<grouping>.<set>.smd
      e10.<design>.<model>.<rule>.<...>, pa.<design>.<model>.<pearson|spearman>[_lo|_hi], sh.<model>.<rule>.<rho_all|rho_ret>
      e11.<fixed_cohort|redrawn_cohort>.<rule>.<fdr|share|nviol|units|cfdr|ne>"""
    rel = R / "release"
    f = rel / "pooled_E9.csv"
    if f.exists():
        d = pd.read_csv(f); d = d[(d.alpha == 0.2) & (d.q == 0.2)]
        for _, r in d.iterrows():
            b = f"e9.{r.design}.{'all' if r.traits == 'all directed' else 'neg'}.{r.rule}"
            for k in ("fdr", "fdr_lo", "fdr_hi", "power", "power_lo", "power_hi", "cfdr", "cfdr_lo", "cfdr_hi"):
                if k in r and pd.notna(r[k]):
                    N[f"{b}.{k}"] = f3(r[k])
            N[f"{b}.share"] = f"{100 * r.share_units_ci_above_alpha:.1f}%"; N[f"{b}.valid"] = "yes" if r.valid else "no"
            N[f"{b}.ne"] = f"{100 * (1 - r.prop_empty):.0f}%"; N[f"{b}.units"] = str(int(r.units))
            N[f"{b}.nviol"] = str(int(round(r.share_units_ci_above_alpha * r.units)))
    f = rel / "amendment4_reanalysis.csv"
    if f.exists():
        lab = {"FDR of random selection": "random_fdr", "selection differential (non-empty lists, SD units)": "seldiff_ne",
               "selection differential (empty lists = 0)": "seldiff", "P(list | some superior candidate)": "plist_sup",
               "P(list | no superior candidate)": "plist_nosup"}
        for _, r in pd.read_csv(f).iterrows():
            b = f"a4.{r.design}.random_fdr" if r.rule == "random" else f"a4.{r.design}.{r.rule}.{lab[r.quantity]}"
            pct = lab[r.quantity].startswith("plist")
            fm = (lambda x: f"{100 * x:.0f}%") if pct else f3
            N[b] = fm(r.est); N[b + "_lo"] = fm(r.lo); N[b + "_hi"] = fm(r.hi)
    f = rel / "r01_sizes.csv"
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            b = f"sz.{r.design}.{r.dataset}"
            for c in ("m", "n_cal", "n_tr", "n_sup"):
                for q in ("p10", "median", "p90"):
                    N[f"{b}.{c}_{q}"] = f"{r[f'{c}_{q}']:.0f}"
            N[f"{b}.no_sup"] = f"{100 * r.share_no_superior:.0f}%"; N[f"{b}.partitions"] = f"{int(r.partitions):,}"
            N[f"{b}.units"] = str(int(r.units))
    f = rel / "r01_strata.csv"
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            b = f"st1.{r.design}.{r.rule}.{r.stratum}.{str(r.level).replace('<=', 'le').replace('<', 'lt').replace('>', 'gt').replace(' ', '')}"
            N[f"{b}.fdr"] = f3(r.fdr); N[f"{b}.p_list"] = f"{100 * r.p_list:.0f}%"; N[f"{b}.partitions"] = f"{int(r.partitions):,}"
            if pd.notna(r.cfdr):
                N[f"{b}.cfdr"] = f3(r.cfdr)
    f = rel / "r01_dataset_weighted.csv"
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            b = f"dw.{r.design}.{r.rule}"
            N[f"{b}.fdr"] = f3(r.fdr_dataset_weighted); N[f"{b}.fdr_lo"] = f3(r.fdr_dw_lo); N[f"{b}.fdr_hi"] = f3(r.fdr_dw_hi)
            N[f"{b}.power"] = f3(r.power_dataset_weighted)
            for c in r.index:
                if c.startswith("above_"):
                    N[f"{b}.{c}"] = str(r[c])
    f = rel / "r01_abstention.csv"
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            b = f"ab.{r.rule}.k{int(r.k)}"
            for k in ("sensitivity", "specificity", "ppv", "base_rate", "p_list"):
                for suf in ("", "_lo", "_hi"):
                    N[f"{b}.{k}{suf}"] = f"{100 * r[k + suf]:.0f}%"
            for suf in ("", "_lo", "_hi"):
                N[f"{b}.youden{suf}"] = f"{r['youden' + suf]:.2f}"
    f = rel / "r01_calibration_groups.csv"
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            b = f"cg.{r.dataset}.{r.grouping}"
            N[f"{b}.n_cal_groups"] = str(int(r.n_cal_groups)); N[f"{b}.fdr"] = f3(r.rmcs_fdr); N[f"{b}.lo"] = f3(r.lo); N[f"{b}.hi"] = f3(r.hi)
    f = rel / "r01_h2_by_dataset.csv"
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            for k in ("median", "min", "max"):
                N[f"h2.{r.dataset}.{k}"] = f"{r[k]:.2f}"
    f = R / "dev" / "r01_relatedness.csv"
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            key = {"candidates": "cand", "RM-CS calibration": "rmcs", "shared calibration": "shared", "LGO-CS fold calibration": "lgo",
                   "candidates vs LGO-CS fold training": "cand_lgo"}[r.set]
            N[f"rel.{r.dataset}.{r.grouping}.{key}.median"] = f"{r['median']:.2f}"
            if pd.notna(r.smd_vs_candidates):
                N[f"rel.{r.dataset}.{r.grouping}.{key}.smd"] = f"{r.smd_vs_candidates:.2f}"
    for sc in ("dev", "release"):
        f = R / sc / "pooled_E10.csv"
        if f.exists():
            d = pd.read_csv(f); d = d[(d.alpha == 0.2) & (d.q == 0.2)]
            for _, r in d.iterrows():
                b = f"e10.{sc}.{r.design}.{r.model}.{r.rule}"
                for k in ("fdr", "fdr_lo", "fdr_hi", "power", "power_lo", "power_hi", "cfdr", "cfdr_lo", "cfdr_hi"):
                    if pd.notna(r.get(k)):
                        N[f"{b}.{k}"] = f3(r[k])
                N[f"{b}.share"] = f"{100 * r.share_units_ci_above_alpha:.1f}%"; N[f"{b}.valid"] = "yes" if r.valid else "no"
                N[f"{b}.ne"] = f"{100 * (1 - r.prop_empty):.0f}%"; N[f"{b}.units"] = str(int(r.units))
                N[f"{b}.nviol"] = str(int(round(r.share_units_ci_above_alpha * r.units)))
        f = R / sc / "e10_predictive_ability.csv"
        if f.exists():
            for _, r in pd.read_csv(f).iterrows():
                b = f"pa.{sc}.{r.design}.{r.model}.{r.measure.replace(' ', '_')}"
                N[b] = f"{r['mean']:.2f}"
                if pd.notna(r.lo):
                    N[b + "_lo"] = f"{r.lo:.2f}"; N[b + "_hi"] = f"{r.hi:.2f}"
        f = R / sc / "e10_shift_dependence.csv"
        if f.exists():
            for _, r in pd.read_csv(f).iterrows():
                b = f"sh.{sc}.{r.model}.{r.rule}"
                N[f"{b}.rho_all"] = f"{r.spearman_fdp_shift_all:.2f}"
                if pd.notna(r.spearman_fdp_shift_returned):
                    N[f"{b}.rho_ret"] = f"{r.spearman_fdp_shift_returned:.2f}"
                N[f"{b}.fdr_upper"] = f3(r.fdr_upper_third_shift)
    f = R / "dev" / "pooled_E11.csv"
    if f.exists():
        d = pd.read_csv(f); d = d[(d.alpha == 0.2) & (d.q == 0.2)]
        for _, r in d.iterrows():
            b = f"e11.{r.design}.{r.rule}"
            N[f"{b}.fdr"] = f3(r.fdr); N[f"{b}.fdr_lo"] = f3(r.fdr_lo); N[f"{b}.fdr_hi"] = f3(r.fdr_hi)
            N[f"{b}.share"] = f"{100 * r.share_units_ci_above_alpha:.1f}%"; N[f"{b}.units"] = str(int(r.units))
            N[f"{b}.nviol"] = str(int(round(r.share_units_ci_above_alpha * r.units))); N[f"{b}.valid"] = "yes" if r.valid else "no"
            if pd.notna(r.get("cfdr")):
                N[f"{b}.cfdr"] = f3(r.cfdr)
            N[f"{b}.ne"] = f"{100 * (1 - r.prop_empty):.0f}%"
    # Amendment 7 (E12): e12.<design>.<rule>.<fdr|fdr_lo|fdr_hi|share|nviol|units|valid|cfdr|ne|power>,
    # e12b.<design>.<rule>.<cov|cov_lo|cov_hi|medb|lists>
    f = R / "release" / "pooled_E12.csv"
    if f.exists():
        d = pd.read_csv(f); d = d[(d.alpha == 0.2) & (d.q == 0.2)]
        for _, r in d.iterrows():
            b = f"e12.{r.design}.{r.rule}"
            N[f"{b}.fdr"] = f3(r.fdr); N[f"{b}.fdr_lo"] = f3(r.fdr_lo); N[f"{b}.fdr_hi"] = f3(r.fdr_hi)
            N[f"{b}.share"] = f"{100 * r.share_units_ci_above_alpha:.1f}%"; N[f"{b}.units"] = str(int(r.units))
            N[f"{b}.nviol"] = str(int(round(r.share_units_ci_above_alpha * r.units))); N[f"{b}.valid"] = "yes" if r.valid else "no"
            if pd.notna(r.get("cfdr")):
                N[f"{b}.cfdr"] = f3(r.cfdr)
            N[f"{b}.ne"] = f"{100 * (1 - r.prop_empty):.1f}%"; N[f"{b}.power"] = f3(r.power)
    f = R / "release" / "e12_fdp_bound.csv"
    if f.exists():
        d = pd.read_csv(f); d = d[(d.alpha == 0.2) & (d.q == 0.2)]
        for _, r in d.iterrows():
            b = f"e12b.{r.design}.{r.rule}"
            N[f"{b}.cov"] = f"{100 * r.coverage:.0f}%"; N[f"{b}.cov_lo"] = f"{100 * r.coverage_lo:.0f}%"
            N[f"{b}.cov_hi"] = f"{100 * r.coverage_hi:.0f}%"; N[f"{b}.medb"] = f"{r.median_bound:.2f}"; N[f"{b}.lists"] = f"{int(r.lists):,}"

    # Amendments 8-9 (E13, E14): e13.<design>.<rule>.*, e14.<design>.<rule>.*
    for ex in ("E13", "E14"):
        f = R / "release" / f"pooled_{ex}.csv"
        if not f.exists():
            continue
        d = pd.read_csv(f); d = d[(d.alpha == 0.2) & (d.q == 0.2)]
        for _, r in d.iterrows():
            b = f"{ex.lower()}.{r.design}.{r.rule}"
            if pd.notna(r.get("cfdr_lo")):
                N[f"{b}.cfdr_lo"] = f3(r.cfdr_lo); N[f"{b}.cfdr_hi"] = f3(r.cfdr_hi)
            N[f"{b}.fdr"] = f3(r.fdr); N[f"{b}.fdr_lo"] = f3(r.fdr_lo); N[f"{b}.fdr_hi"] = f3(r.fdr_hi)
            N[f"{b}.units"] = str(int(r.units)); N[f"{b}.nviol"] = str(int(round(r.share_units_ci_above_alpha * r.units)))
            N[f"{b}.valid"] = "yes" if r.valid else "no"; N[f"{b}.power"] = f3(r.power)
            if pd.notna(r.get("cfdr")):
                N[f"{b}.cfdr"] = f3(r.cfdr)
            N[f"{b}.ne"] = f"{100 * (1 - r.prop_empty):.1f}%"


def pilot():
    """Pilot-informed selection (Amendments 10-11, post hoc) and exploratory experiments A-D.
    e15.<rule>.a<alpha>.m<m>.*, e15p.<rule>.a.m.*, e15o.m<m>.a.<rule>.*, e15d.<dataset>.<rule>.*, e16.* (as e15),
    dev.<rule>.a.m<m>.*, sim.h<h2>.t<tau2>.<rule>.a.*, sim.maxfdr.<rule>.a, simnn.*, msz.m<m>.<rule>.a.*, bias.<design>.<rule>.a.*,
    chart.<dataset>.*"""
    rel = R / "release"; ex = R / "exploratory"
    for exp in ("e15", "e16"):
        f = rel / f"{exp}_summary.csv"
        if not f.exists():
            continue
        for _, r in pd.read_csv(f).iterrows():
            b = f"{exp}.{r.rule}.{ak(r.alpha)}.m{r.m}"
            for k in ("FDR", "FDR_lo", "FDR_hi", "power", "power_lo", "power_hi", "cFDR", "PA"):
                if pd.notna(r[k]):
                    N[f"{b}.{k.lower()}"] = f3(r[k])
            N[f"{b}.p_list"] = f"{100 * r.p_list:.0f}%"; N[f"{b}.share_units"] = f"{100 * r.share_units_fdr_above_alpha:.0f}%"
            N[f"{b}.units"] = str(int(r.units)); N[f"{b}.datasets"] = str(int(r.datasets)); N[f"{b}.median_list"] = f"{r.median_list:g}"
        f = rel / f"{exp}_paired.csv"
        for _, r in pd.read_csv(f).iterrows():
            b = f"{exp}p.{r.rule}.{ak(r.alpha)}.m{r.m}"
            for k in ("d_power", "d_power_lo", "d_power_hi", "d_fdr", "d_fdr_lo", "d_fdr_hi"):
                N[f"{b}.{k}"] = f3(r[k])
            N[f"{b}.ratio"] = f"{r.power_ratio:.2f}"; N[f"{b}.better"] = f"{100 * r.units_better:.0f}%"
        for _, r in pd.read_csv(rel / f"{exp}_oracle.csv").iterrows():
            b = f"{exp}o.m{r.m}.{ak(r.alpha)}.{r.rule}"; N[f"{b}.fdr"] = f3(r.FDR); N[f"{b}.power"] = f3(r.power)
            N[f"{b}.p_list"] = f"{100 * r.p_list:.0f}%"
        o = pd.read_csv(rel / f"{exp}_oracle.csv")
        for (m, a), g in o.groupby(["m", "alpha"]):
            om = g[g.rule == "ORACLE-marginal"].power.iloc[0]
            for _, r in g.iterrows():
                N[f"{exp}o.m{m}.{ak(a)}.{r.rule}.share"] = f"{100 * r.power / om:.0f}%"
        for _, r in pd.read_csv(rel / f"{exp}_by_dataset.csv").iterrows():
            if r.m == 10:
                N[f"{exp}d.{r.dataset}.{r.rule}.fdr"] = f3(r.FDR); N[f"{exp}d.{r.dataset}.{r.rule}.power"] = f3(r.power)
    # development pool (pilot_v6: m 10, 20 with selection differential)
    f = ex / "pilot_v6_msize.csv.gz"
    if f.exists():
        d = pd.read_csv(f); d["hasl"] = d.nsel > 0
        g = d.groupby(["rule", "alpha", "m"])
        S = g.agg(fdr=("fdp", "mean"), power=("power", "mean"), p_list=("hasl", "mean"), seldiff=("seldiff", "mean"))
        S["cfdr"] = d[d.hasl].groupby(["rule", "alpha", "m"]).fdp.mean()
        for (rule, a, m), r in S.iterrows():
            b = f"dev.{rule}.{ak(a)}.m{m}"
            for k in ("fdr", "power", "cfdr", "seldiff"):
                N[f"{b}.{k}"] = f3(r[k])
            N[f"{b}.p_list"] = f"{100 * r.p_list:.0f}%"
        N["dev.partitions.m10"] = f"{len(d[(d.m == 10) & (d.rule == 'TRUNC') & (d.alpha == 0.2)]):,}"
    # simulation
    f = ex / "extra_B.csv"
    if f.exists():
        S = pd.read_csv(f)
        for _, r in S.iterrows():
            b = f"sim.h{r.h2:g}.t{r.tau2:g}.{r.rule}.{ak(r.alpha)}"
            N[f"{b}.fdr"] = f3(r.FDR); N[f"{b}.power"] = f3(r.power)
            if pd.notna(r.cFDR):
                N[f"{b}.cfdr"] = f3(r.cFDR)
        for (rule, a), g in S.groupby(["rule", "alpha"]):
            N[f"sim.maxfdr.{rule}.{ak(a)}"] = f3(g.FDR.max()); N[f"sim.minfdr.{rule}.{ak(a)}"] = f3(g.FDR.min())
        for a in (0.1, 0.2):
            x = S[S.alpha == a].pivot_table(index=["h2", "tau2"], columns="rule", values="power")
            rt = x["PPA-PM"] / x["LGO-CS"]
            N[f"sim.ratio.PPA-PM_LGO-CS.{ak(a)}.min"] = f"{rt.min():.1f}"; N[f"sim.ratio.PPA-PM_LGO-CS.{ak(a)}.max"] = f"{rt.max():.1f}"
        N["sim.settings"] = str(S[["h2", "tau2"]].drop_duplicates().shape[0])
        O = pd.read_csv(ex / "extra_B_oracle.csv")
        for _, r in O.iterrows():
            b = f"simo.h{r.h2:g}.t{r.tau2:g}.{ak(r.alpha)}"
            N[f"{b}.power_marg"] = f3(r.power_marg); N[f"{b}.power_cond"] = f3(r.power_cond)
        N["simo.maxcond.a0.2"] = f3(O[O.alpha == 0.2].power_cond.max())
    f = ex / "extra_B2_nonnormal.csv"
    if f.exists():
        S = pd.read_csv(f)
        for (rule, a), g in S[S.noise != "normal"].groupby(["rule", "alpha"]):
            N[f"simnn.maxfdr.{rule}.{ak(a)}"] = f3(g.FDR.max())
        for _, r in S.iterrows():
            b = f"simnn.{r.noise}.t{r.tau2:g}.{r.rule}.{ak(r.alpha)}"; N[f"{b}.fdr"] = f3(r.FDR); N[f"{b}.power"] = f3(r.power)
        c = [r for r in S.rule.unique() if r not in ("TRUNC", "TRUNC-P")]
        N["simnn.maxfdr.any.a0.2"] = f3(S[(S.noise != "normal") & S.rule.isin(c) & (S.alpha == 0.2)].FDR.max())
        N["simnn.maxfdr.any.a0.1"] = f3(S[(S.noise != "normal") & S.rule.isin(c) & (S.alpha == 0.1)].FDR.max())
    f = ex / "extra_C.csv"
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            b = f"msz.m{r.m}.{r.rule}.{ak(r.alpha)}"
            for k in ("FDR", "power", "cFDR", "seldiff"):
                if pd.notna(r[k]):
                    N[f"{b}.{k.lower()}"] = f3(r[k])
            N[f"{b}.p_list"] = f"{100 * r.p_list:.0f}%"
    f = ex / "extra_D.csv"
    if f.exists():
        for _, r in pd.read_csv(f).iterrows():
            b = f"bias.{r.design}.{r.rule}.{ak(r.alpha)}"
            for k in ("FDR", "power", "cFDR"):
                if pd.notna(r[k]):
                    N[f"{b}.{k.lower()}"] = f3(r[k])
            N[f"{b}.share"] = f"{100 * r.share_fdp_gt_alpha:.0f}%"
    f = rel / "design_chart_grid.csv"
    if f.exists():
        G = pd.read_csv(f)
        import glob as _g
        parts = []
        for fn in _g.glob(str(rel / "e15" / "*.csv.gz")):
            try:
                parts.append(pd.read_csv(fn, usecols=["rule", "alpha", "m", "pa", "n_sup", "m_cand", "dataset"]))
            except Exception:
                pass
        d = pd.concat(parts); d = d[(d.rule == "TRUNC") & (d.alpha == 0.2) & (d.m == 10)]; d["pi"] = d.n_sup / d.m_cand
        P = d.groupby("dataset").agg(rho=("pa", "median"), pi=("pi", "median"))
        for ds, r in P.iterrows():
            N[f"chart.{ds}.rho"] = f"{r.rho:.2f}"; N[f"chart.{ds}.pi"] = f"{r.pi:.2f}"
            for a in (0.1, 0.2):
                g = G[G.alpha == a]; i = ((g.rho - r.rho) ** 2 + (g.pi - r.pi) ** 2).idxmin()
                N[f"chart.{ds}.{ak(a)}.maxpower"] = f"{g.loc[i, 'max_power']:.2f}"


def r03():
    """Review R03 reanalysis (post hoc; scripts/r03_reanalysis.py).
    r3g.<exp>.m<m>.<dataset|all>.<units|groups|median_cand>; r3e2.m<m>.share; r3c.<rule>.a.m.<fdr|fdr_glo|fdr_ghi|power|power_glo|power_ghi|fdr_dsw|power_dsw|uviol|valid>;
    r3p.<rule>.a.m.<p_boot|p_holm|p_sign|ds_gain|d_power_dsw>; r3o.m.a.<score>.<cond_share|cond_power|marg_power|PPA-PM_share|...>;
    r3x.<B|B2|C|D|v7>.<setting>.<rule>.a.<fdr|fdr_lo|fdr_hi|power|power_lo|power_hi|valid|gshare|pcredit>"""
    rel = R / "release"; ex = R / "exploratory"
    words = {True: "met", False: "not met"}
    f = rel / "r03_groups.csv"
    if not f.exists():
        return
    g = pd.read_csv(f)
    for _, r in g.iterrows():
        b = f"r3g.{r.exp}.m{r.m}.{r.dataset}"; N[f"{b}.units"] = str(int(r.units)); N[f"{b}.groups"] = str(int(r.target_groups))
        N[f"{b}.median_cand"] = f"{r.median_candidates:g}"
    for (e, m), x in g.groupby(["exp", "m"]):
        N[f"r3g.{e}.m{m}.all.groups"] = str(int(x.target_groups.sum())); N[f"r3g.{e}.m{m}.all.units"] = str(int(x.units.sum()))
        N[f"r3g.{e}.m{m}.all.datasets"] = str(len(x))
    for exp in ("e15", "e16"):   # R03-06: share of target groups whose group-level FDR exceeds alpha
        for _, r in pd.read_csv(rel / f"{exp}_summary.csv").iterrows():
            N[f"r3sg.{exp}.{r.rule}.{ak(r.alpha)}.m{r.m}"] = f"{100 * r.share_groups_fdr_above_alpha:.0f}%"
    for _, r in pd.read_csv(rel / "r03_e2_sizes.csv").iterrows():
        N[f"r3e2.m{int(r.m)}.share"] = f"{100 * r.share_partitions_ge_m_plus_15:.0f}%"
    for _, r in pd.read_csv(rel / "r03_e15_cluster.csv").iterrows():
        b = f"r3c.{r.rule}.{ak(r.alpha)}.m{r.m}"
        for k, v in (("fdr", r.FDR), ("fdr_glo", r.FDR_glo), ("fdr_ghi", r.FDR_ghi), ("power", r.power), ("power_glo", r.power_glo),
                     ("power_ghi", r.power_ghi), ("fdr_dsw", r.FDR_dsw), ("power_dsw", r.power_dsw)):
            N[f"{b}.{k}"] = f3(v)
        N[f"{b}.uviol"] = f"{100 * r.share_units_ci_above_alpha:.1f}%"; N[f"{b}.valid"] = words[bool(r.valid_full)]
        N[f"{b}.groups"] = str(int(r.target_groups))
    for _, r in pd.read_csv(rel / "r03_e15_paired.csv").iterrows():
        b = f"r3p.{r.rule}.{ak(r.alpha)}.m{r.m}"
        N[f"{b}.p_boot"] = fp(r.p_boot); N[f"{b}.p_holm"] = fp(r.p_holm20); N[f"{b}.p_sign"] = f"{r.p_sign_exact:.3f}"
        N[f"{b}.ds_gain"] = str(int(r.datasets_gain)); N[f"{b}.datasets"] = str(int(r.datasets)); N[f"{b}.d_power_dsw"] = f3(r.d_power_dsw)
    for _, r in pd.read_csv(rel / "r03_ceiling.csv").iterrows():
        b = f"r3o.m{r.m}.{ak(r.alpha)}.{r.score}"
        N[f"{b}.cond_share"] = f"{100 * r.cond_share_nonzero:.0f}%"; N[f"{b}.cond_power"] = f3(r.cond_mean_power)
        N[f"{b}.marg_power"] = f3(r.marg_power); N[f"{b}.partitions_share"] = f"{100 * r.share_all_partitions:.0f}%"
        for rule in ("LGO-CS", "PM-LGO", "PPA-PM"):
            N[f"{b}.{rule}.share"] = f"{100 * r[f'{rule}_share_of_marg']:.0f}%"; N[f"{b}.{rule}.power"] = f3(r[f"{rule}_power"])
    setting = {"B": lambda r: f"h{r.h2:g}.t{r.tau2:g}", "B2": lambda r: f"{r.noise}.t{r.tau2:g}", "C": lambda r: f"m{int(r.m)}",
               "D": lambda r: str(r.design), "v7": lambda r: f"m{int(r.m)}"}
    for n, sf in setting.items():
        f = ex / f"r03_ci_{n}.csv"
        if not f.exists():
            continue
        x = pd.read_csv(f)
        for _, r in x.iterrows():
            b = f"r3x.{n}.{sf(r)}.{r.rule}.{ak(r.alpha)}"
            for k in ("FDR", "FDR_lo", "FDR_hi", "power", "power_lo", "power_hi"):
                N[f"{b}.{k.lower()}"] = f3(r[k])
            N[f"{b}.valid"] = words[bool(r.valid)]; N[f"{b}.gshare"] = f"{100 * r.share_clusters_fdr_above_alpha:.0f}%"
            if "power_pilot_credit" in r and pd.notna(r.power_pilot_credit):
                N[f"{b}.pcredit"] = f3(r.power_pilot_credit)
        for (rule, a), y in x.groupby(["rule", "alpha"]):   # how many settings meet the criterion
            N[f"r3x.{n}.{rule}.{ak(a)}.n_valid"] = f"{int(y.valid.sum())} of {len(y)}"
            N[f"r3x.{n}.{rule}.{ak(a)}.maxfdr"] = f3(y.FDR.max()); N[f"r3x.{n}.{rule}.{ak(a)}.maxfdr_hi"] = f3(y.FDR_hi.max())


def main():
    for sc in ("dev", "release"):
        pooled(sc); s = paired(sc); e5(sc)
        if sc == "release":
            e3(s)
    dev_only(); e1_strat(); meta(); runtime(); sens_mech(); design_counts(); revision(); e7e8(); list_sizes(); r1(); pilot(); r03()
    OUT.write_text(json.dumps(dict(sorted(N.items())), indent=0, ensure_ascii=False))
    print(f"{len(N)} numbers -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
