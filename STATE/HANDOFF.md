# HANDOFF (updated 2026-12-02, session 4 — user stop, switching account)

## STOP POINT session 4 — read this first
- Branch: claude/peaceful-tesla-s0dyt1 (all work pushed; contains everything from practical-keller).
- ENVIRONMENT (new account!): data download needs zenodo.org. The Default cloud environment blocks it. Create a personal environment
  (e.g. "f_1") allowing: zenodo.org, api.crossref.org, eutils.ncbi.nlm.nih.gov, export.arxiv.org, www.ebi.ac.uk, www.frontiersin.org;
  then `bash scripts/setup_env.sh` (get_groups failure is expected; group files are committed).
- raw_results_*.csv.gz are gitignored: run `python scripts/analyze.py --scope release` (~3 min) before manuscript_numbers.py,
  otherwise runtime.* placeholders are unknown. Session 4 verified it reproduces all committed release outputs exactly.
- Done in session 4: Supplementary Table S10 (access log -> jobs, git-diff code check; R00-25), duplicate TableS files removed and
  no longer generated (R00-18), dev table captions relabelled, REVIEW/response_R00.md drafted (all 27 items; R00-02 marked pending E4),
  full re-render: only {{e4.text}} and {{e4.cs_shared_sentence}} unknown; style_lint 0 errors.
- NOT done: E4 (Amendment 2) — relaunched, killed again at user stop after ~40 min, 0/18 units DONE (units only write at completion).
  Restart: `python run_all.py --mode full --exp E4 --split-traits --workers 4` (~6-9 h, 4 CPUs). Consider running it as a foreground/
  background job early in a fresh session and committing results/runs/E4 as units finish.
- Independent verifier for R00 fixes was started and stopped before writing anything; rerun it (fresh subagent; inputs: review_R00.md,
  issues.csv, response_R00.md, manuscript/build, supplementary, tables/release, results; must NOT read STATE/; writes
  REVIEW/verification_R00.md and sets status in issues.csv; R00-02 stays open until E4 is in).
- Next: E4 -> analyze --scope dev -> write E4 paragraph (03_results.md {{e4.text}}, 04_discussion.md {{e4.cs_shared_sentence}}; use
  e4.<design>.<model>.<rule>.fdr keys incl. LGO-CS) -> update response_R00 R00-02 -> render/tables/figures/supplement/assemble/lint ->
  verifier -> next full review cycle (R1..R13).


## STOP POINT session 3 — read this first
- Branch: claude/practical-keller-7zjib4 (session 3); session 4 continues on claude/peaceful-tesla-s0dyt1. Environment: personal cloud environment "f_1" (re-created in session 4) (allows zenodo.org etc.); the Default environment blocks zenodo, so data download fails there.
- R0 desk check (REVIEW/review_R00.md, REVIEW/issues.csv): reject, 2 FATAL / 7 MAJOR / 8 MODERATE / 10 MINOR. All issues still status=open (no verifier yet); REVIEW/response_R00.md NOT yet written.
- Done for R0: Amendments 2-3 and Deviations 7-8 in experiments/PREREGISTRATION.md; conditional-FDR (returned lists) re-analysis; strata/two-stage/HL/E3-by-group/seed stability (scripts/revision_r00.py); E7 (release, plant datasets complete; pig 1 unit missing, external only) and E8 complete, analysed by scripts/analyze_e7e8.py; plant-only primary pool; manuscript rewritten (new title, structured abstract, Results, Discussion, Figure 7, captions, cover letter 09_cover_letter.md); references rebuilt (81 verified); supplement S1-S9; assemble_manuscript.py.
- KEY FINDINGS now in text: conformal rules control average FDR mostly by abstaining; returned lists' error ~0.44 (LGO-CS, shift) / ~0.31 (random) at alpha 0.2; lists equal size-matched truncation (split CS selects top-k by construction); LGO-CS unit-level criterion at alpha 0.2 borderline (6-7 of 124 vs 6 allowed) -> reported as not met.
- NOT done: E4 (Amendment 2) — killed twice by worker restarts, 0/18 units finished. Render has exactly 2 unknown placeholders ({{e4.text}}, {{e4.cs_shared_sentence}}) waiting for E4.
- Remaining R0 items after E4: response_R00.md; R00-16 check abstract format against template (structured abstract written); human placeholders (R00-27) in AUTHOR_VERIFICATION_CHECKLIST.md.


## Session 3, R0 revision in progress — read first
- R0 desk check (REVIEW/review_R00.md, issues.csv): Desk reject; 2 FATAL, 7 MAJOR, 8 MODERATE, 10 MINOR.
- KEY FINDING (R00-01, confirmed): conformal FDR control is marginal; lists actually returned have conditional FDR far above alpha (release E2 alpha=0.2: LGO-CS 0.444, RM-CS 0.587, CS-shared 0.518; even E1 random: LGO-CS 0.314) while Bayesian FDR lists are near target (E2 0.188) but rarely non-empty (5%). Paper framing must change: marginal vs conditional error is the central practical finding. Columns cfdr* in results/release/pooled_*.csv (Amendment 3, A3.1).
- Running: E4 re-run with LGO-CS for all models (Amendment 2; results/full_dev_run_E4_amend2.log; 18 jobs, --split-traits, est. 7-9 h from 22:43 UTC). Release post hoc run E7+E8 (Amendment 3; results/release_run_amend3.log). If killed, rerun the same commands (DONE markers skip finished units):
  `python run_all.py --mode full --exp E4 --split-traits --workers 4`
  `python run_all.py --mode full --exp E8 E7 --release --reason "Amendment 3 (post hoc, review R00) ..." --workers 2`
- Done for R0: Amendments 2-3 in PREREGISTRATION.md; references rebuilt (81 verified, full author lists, disambiguation, new refs Vovk 2005/2015, Dunn 2023, Storey 2002/2003 — still to be cited in text).
- Next: task list = re-analysis (strata dev-lines vs independent datasets, plant-only, E3 by 64 distinct groups, dataset-level paired tests, unit-count seed stability) -> integrate E7/E8/E4 -> rewrite title/abstract/results/discussion around marginal vs conditional error -> fix remaining R00 items -> response_R00.md -> independent verifier closes issues -> next review cycle.

## Session 3 (branch claude/practical-keller-7zjib4)
- New cloud environment "f_1" (personal) allows zenodo.org, api.crossref.org, eutils.ncbi.nlm.nih.gov, export.arxiv.org, www.ebi.ac.uk, www.frontiersin.org. The Default environment blocks zenodo (data download fails there).
- Done: captions (05_figure_captions.md), back matter (07_backmatter.md: keywords, DAS, ethics, COI, AI statement with model/version left for authors), scripts/build_references.py -> 06_references.md (52 refs, 0 unmatched; Jin&Candès 2023 JMLR, Tibshirani 2019 NeurIPS, Bai 2025 ICML now cited as published versions), scripts/build_supplementary.py -> supplementary/Supplementary_Material.md (Methods S1-S2, Results S1, Tables S1-S6), Deviation 7 (E5 cluster-bootstrap CIs; Fig 6 now has CIs), CS-z disclosed in Methods, Fig 1 cited, Fig 4 layout.
- Release re-analysis reproduced committed results exactly (only E5 CIs added).
- The 16-item scorer list from gate v3 was never saved; fixes were applied in session 2. Part J reviews will re-check.
- Running: dev analysis (results/analyze_dev_2000.log); E4 (results/full_dev_run_E4c.log, ~7 h from 22:15 UTC). If killed: `python run_all.py --mode full --exp E4 --workers 2`.


## Done (sessions 1–2)
- Journal: Frontiers in Plant Science (Plant Breeding). Topic frozen: FDR-controlled selection of breeding candidates via conformal selection under relatedness shift.
- Pre-registration v1 + Deviations 1–3 + Amendment 1 (LGO-CS).
- Dev runs E1–E6 complete; release run E1, E2, E3 complete (36/36); E5 re-run (Deviation 3, h2 tag bug) dev complete, release complete.
- Manuscript drafts: manuscript/source/01_introduction.md, 02_methods.md (placeholders). Citations 73/73 verified.
- Session 2: requirements.txt, scripts/setup_env.sh, data/LEAKAGE_AUDIT.md (generated by scripts/leakage_audit.py --report).

## Key confirmatory findings so far (results/release/pooled_E1E2.csv)
- H2 (RM-CS controls FDR in E2) FAILS on release data: km10 FDR 0.125 (α=0.1), 0.207 (α=0.2); rice subpop worse. Must be reported as a negative result (prereg §7).
- CS-shared meets the validity criterion in all E2 groupings; LGO-CS meets it at α=0.1 for km10/subpop, borderline elsewhere (share criterion 0.051–0.067).
- E1 release: unit-level violations occur ONLY in dev datasets (wheatG, rice, pine), where the candidate set is the fixed locked 20% (conditional-on-cohort FDR); on locked datasets (fresh random candidates) RM-CS has no violating unit. Explanatory, post hoc stratification — label as such.

## Running
- E4 completion (7 dev units, LightGBM/RKHS; ~7 h est.): results/full_dev_run_E4b.log. If killed: `python run_all.py --mode full --exp E4 --workers 2` (DONE markers skip finished units). Then `python scripts/analyze.py --scope dev`, `scripts/manuscript_numbers.py`, `scripts/render_manuscript.py`, make_tables/figures.
- Independent benchmark rescoring v3 of the full draft (subagent). If lost, rerun with the brief in benchmark_report_v2 'Proposed upgrades' context.

## Session 2 progress (2026-12-01)
- E5 re-run dev+release complete (9/9); release analysis done; milestone experiments-v1; G.7 decision in DECISIONS.md.
- Release tables/figures; scripts/manuscript_numbers.py + render_manuscript.py (all numbers via {{key}}); Results draft manuscript/source/03_results.md.
- Benchmark gate v2 (independent subagent): FAILED on clarity only (2 < 3); total 36. Upgrade plan in benchmark/benchmark_report_v2.md.
- Done from plan: prior-art update (Lee & Ren 2025 hierarchical conformal e-values; Villar-Hernandez 2018), Deviation 4, S1 dataset-level bootstrap (results/*/sensitivity_S1.csv: verdicts unchanged), X1 mechanism (results/dev/mechanism_X1.json: group FDR rises with group phenotypic mean shift).
- arXiv/DataCite are blocked by this session's network policy; Crossref and web search work.

## Session 2, later
- Done: figure fixes (Fig1, Fig3, Fig4 = dev E6 + X1 panel), Results S1/X1, Methods fixes, Deviation 5 (E4 R=20; E4 found 11/18 complete), Discussion, Abstract (277 words), title (H.2).

## Next three actions (older, partly done)
1. Figure fixes: Fig1 overlapping panel titles; Fig3 density; Fig4 use dev E6 k=5/10/20; Fig6 CIs. Relabel E1 release design "random split; fixed candidate cohort (dev datasets)".
2. Add S1/X1 keys to manuscript_numbers.py; Results paragraphs for S1 and X1; Discussion draft; Methods fixes (E4 partitions 20 vs prereg 50 → deviation note; release-evaluation count incl. E5 re-run); cite Lee & Ren, Villar-Hernandez.
3. Independent rescoring v3 (fresh subagent) → gate; if passed, proceed to Part J reviews (R0...).

## Known problems
- Git tags cannot be pushed (403) → STATE/milestones.md.
- get_data.py default list still includes maize (not used); setup_env.sh passes the explicit list.

## HUMAN BLOCKERS
- None.

## STOP POINT (session 2 ended by user, usage limit) — read this first
- Benchmark gate v3 PASSED (independent scorer, total 39 vs ref median 27; benchmark/benchmark_report_v3.md).
- Scorer listed 16 manuscript errors/overclaims; text fixes applied in manuscript/source/* (E1 all-rule reporting, H2b power failure, paired-CI wording, LGO grouping order, heritability wording, partitions/candidate sizes, abstract overclaims). NOT yet rendered/verified.
- Deviation 6 (unit bootstrap 500→2000): release re-analysis DONE and committed; dev re-analysis was KILLED → rerun `python scripts/analyze.py --scope dev`.
- E4 run KILLED (pine 6/6, wheatG 4/6, rice 1/6 units DONE) → rerun `python run_all.py --mode full --exp E4 --workers 2` (~7 h).
- Uncommitted-then: scripts/make_figures.py (Fig4B terciles) and manuscript_numbers.py (design_counts keys) — committed in this stop commit; regenerate figures/numbers.
- Then: render_manuscript.py must report 0 unknown placeholders; then Part J (R0 desk check, J.2b patterns already in REVIEW/real_reviewer_patterns.md).
