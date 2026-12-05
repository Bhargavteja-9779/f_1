## Session 22 (branch claude/nifty-ritchie-k98icy) — read first
- ff to optimistic-cori-fzwkbg (session 21; contains all branches). verify_state OK; 42 tests pass; render OK; style_lint 0.
- Session 17 (same container, GitHub was unreachable) duplicated release E10 locally; stopped, outputs discarded unread; access entries kept in results/test_access_log.csv with a note.
- USER INSTRUCTION (kept): focus on FATAL/MAJOR/MODERATE issues, not minor.
- state.json issue counts corrected from issues.csv: open MAJOR 2 (R00-08, R00-09, human-only), MODERATE 0; open MINOR 11.
- The rewritten manuscript (pilot-informed selection) had not been reviewed: R03 independent review launched (fresh subagent, no author notes) -> REVIEW/review_R03.md + issues.csv round 3. If lost, relaunch with the same brief (statistician + competing researcher; majors focus; spot-check numbers vs results/).

## Session 21 (branch claude/optimistic-cori-fzwkbg) — read first
- USER: "improvise more, do more and different experiments so reviewers are interested", then write the paper. Reviews stopped.
- New experiments (all committed; analysis scripts/analyze_extra.py B|C|D; figures scripts/fig_pilot.py -> figures/release/Fig8..Fig12):
  - A design chart (scripts/design_chart.py): within-group (conditional) power ceiling ~0 for every dataset except pine (0.08 at alpha .2).
  - B known-truth simulation (scripts/sim_known_truth.py; results/exploratory/sim_v1.csv.gz; extra_B*.csv): all conformal/PPA rules FDR<=alpha in 12 settings; PPA-PM 1.7-4.8x LGO-CS power at alpha .2, gain grows with tau2. B2 non-normal residuals (sim_v2_nonnormal): max FDR 0.161 at alpha .2.
  - C pilot size m 5..40 (pilot_v5/v6; extra_C.csv): PM-LGO 0.28->0.38, PPA-PM 0.27->0.41, FDR<=0.18; selection differential: PM-LGO highest among FDR rules.
  - D biased (top-predicted) pilot (scripts/explore_biased_pilot.py; bias_v1; extra_D.csv): unmatched -> PPA-PM FDR 0.345; matched -> 0.198 (design matching principle).
  - F E16 pig/oyster: Amendment 11 committed before run; scripts/run_e16.py (restart same command: python scripts/run_e16.py; finished jobs skipped); analysis python scripts/analyze_e15.py e16. Then replace the {{E16_PARAGRAPH}} placeholder in manuscript/source/03_results.md with a paragraph using e16.* keys (manuscript_numbers.py pilot() reads e16_*.csv).
- Manuscript rewritten around pilot-informed selection: new title/abstract, methods section "Pilot-informed selection", results sections (ceiling, dev, E15, simulation, pilot size, biased pilot), discussion section, captions Fig 8-12. Keys: manuscript_numbers.py pilot(). Word count was 15.5k -> condensing first-part sections to <=11.9k (moved detail to manuscript/source/08_supplementary_moved.md).
- DONE: E16 paragraph, 11,920 words, build: python scripts/manuscript_numbers.py; render_manuscript.py; assemble_manuscript.py; build_supplementary.py; pandoc build/Manuscript.md -> Final_Manuscript.docx (--reference-doc = previous docx); soffice --convert-to pdf.

## Session 20 (branch claude/optimistic-cori-fzwkbg) — read first
- USER INSTRUCTION: stop review cycles; improve novelty; run experiments (full CPU) until remarkable results; then write the paper.
- ff to sharp-knuth-vtz61f (session 19, R2 majors closed, final build). Novelty iteration 4 on DEV pool (results/exploratory/pilot_v1..v4.csv.gz; scripts/explore_pilot.py, summarize_pilot.py, oracle_frontier.py, explore_secondary.py):
  - Oracle ceiling: marginal oracle power 0.374 at FDR 0.199 vs truncation 0.393 at 0.606; knowing group prevalence alone 0.343.
  - PPA-PM (pilot-prevalence adaptive sizing + pilot-matched LGO scores): alpha 0.2, m 10: power 0.290 vs LGO-CS 0.200 (+45%), FDR 0.147; m 20: 0.306 vs 0.184. Returned-list error ~0.55 (caveat). Covering pilot design and early secondary traits: small/no gain.
- Amendment 10 (E15) committed before any locked run. E15 running: scripts/run_e15.py (restart same command; finished jobs skipped).
- Use OMP_NUM_THREADS=1 with 4 workers (BLAS oversubscription made runs 5x slower). User's Mac folder (~/Desktop/f_1) is listed but not offered to cloud sessions (app update needed?).

## Session 17 (branch claude/practical-keller-7zjib4) — read first

## STOP POINT session 18 (user stop; continuing in a new account) — read first
- Branch: claude/pensive-faraday-mkp7ty, all work pushed. R1 COMPLETE (all FATAL/MAJOR/MODERATE closed; R01-12 closed by author after applying the verifier's single remaining fix — a later verifier should confirm). Minor R01-18..22 open.
- R2 novelty review (REVIEW/review_R02.md): reject; 5 MAJOR, 2 MODERATE, 5 MINOR. All cited references verified real (Crossref/arXiv). Decision (DECISIONS.md): novelty iteration 3 = correct claims + E12 with Lee & Ren 2025 hierarchical conformal e-values and simultaneous FDP bounds.
- Done: src/gscs/hierarchical.py (hce_select = Lee & Ren Algorithm 2, alpha_tilde 0.9 alpha, optional U-eBH boost; fdp_upper_bound = Gazin et al. DKW envelope, own transfer to conformal selection) + tests/test_hierarchical.py, tests/test_fdp_bound.py (31 tests pass). Findings: with ONE new group (E2 km10/subpop) hCe selects all-or-none (valid group-level go/no-go); FDP bound valid but loose (~0.93 vs true 0.21 at n=1000, m=200).
- NOT done: E12 wiring in run_all.py (an attempted edit failed and was not applied), Amendment 7 text, runs, manuscript changes. See state.json next_action.
- ff to nifty-ritchie-k98icy (session 16). Release E10 completed (205/205 units = E1 79 + E2 126; the '360 jobs' are trait slots, most empty); exact reproduction of GBLUP rows; analyze_r1 release done.
- E10 corrected a Results claim: with GBLUP-PC the main conclusions hold but shared calibration loses validity and Bayesian returned lists become unreliable (0.457 vs 0.188); abstract and breeder section qualified; R01-11 filled.
- Verifier R01: 9 closed, 8 partial (REVIEW/verification_R01.md). Session-17 fixes for R01-01/02/08/11 (response_R01.md addendum) await re-verification. Render 0 unknowns, style_lint clean.

## STOP POINT session 16 (user stop; continuing in a new account) — read first
- Branch: claude/nifty-ritchie-k98icy, all work pushed (contains optimistic-cori-fzwkbg session 15 + session 16).
- USER INSTRUCTION: focus mainly on major issues (FATAL/MAJOR/MODERATE), not minor ones.
- Release E10 stopped at 201/360 units DONE (0 replicate checkpoints). Restart with --workers 3 (4 workers caused OOM kills; a killed Pool worker makes the run hang). Command in state.json next_action.
- Dev E11 complete; R01-13 numbers in response_R01.md. Remaining R1 work: E10 -> R01-11, verify the pre-written E10 sentence in Results, rebuild, verifier, then R2.

## Session 16 (branch claude/nifty-ritchie-k98icy) — read first
- Merged optimistic-cori-fzwkbg (session 15). Data checksums OK; verify_state OK; 21 tests pass.
- Dev E11 was already complete (63 units); analyze_r1.py dev run; R01-13 numbers in response_R01.md (fixed cohort 11/63 RM-CS, 17/63 LGO-CS unit violations vs 0/0 re-drawn).
- Release E10 resumed at 201/360 units DONE; restarted with --workers 3 after an OOM kill of a 4-worker pool worker (Pool then hangs on the lost unit): results/full_release_run_E10_s16b.log, commit_loop (E10) pushes every 10 min; ~3 h left. Memory is tight (4 workers use ~12 of 15 GB): do not run heavy analyses alongside (analyze_r1 dev triggered an OOM kill once).
- If killed: same E10 command as in state.json next_action (log _s17). Then python scripts/check_reproduces.py release E10; python scripts/analyze_r1.py release; fill R01-11 in REVIEW/response_R01.md; render/tables/figures/supplement/assemble; verifier on R1; then R2.

## STOP POINT session 15 (user stop; continuing in a new account) — read first
- Branch: claude/optimistic-cori-fzwkbg, all work pushed. Contains everything from sharp-knuth-vtz61f (session 14) + session 15.
- Release E10 stopped at 201 units DONE; dev E11 stopped at 63 units DONE (pine remaining). Restart commands in state.json next_action (finished units are skipped).
- No manuscript/text changes in session 15 beyond the merge; R1 text revision was done in session 14, only E10/E11-dependent numbers (R01-11, R01-13) remain.
- Environment: needs zenodo.org (personal env 'f_1', or create one allowing zenodo.org, api.crossref.org, eutils.ncbi.nlm.nih.gov, export.arxiv.org, www.ebi.ac.uk, www.frontiersin.org) then scripts/setup_env.sh.
- Fix from session 10 kept: atomic bundle cache write (src/gscs/bundle.py) — parallel workers no longer read half-written caches.

## STOP POINT session 11 (user stop; continuing in a new account) — read first

## Session 14 (branch claude/sharp-knuth-vtz61f) — read first
- ff to pensive-faraday-mkp7ty (session 13). Env f_1 (zenodo OK); data checksums OK; verify_state OK; 21 tests pass.
- Dev E9 complete (57 units); direction +1 rows reproduce E1/E2 dev exactly (results/dev/e9_reproduction_check.json). Amendment 4 erratum: table has 25 directed traits (18 +1, 7 -1), not 26.
- Release E9 started (results/release_run_E9_s14.log); commit_loop pushes every 10 min.
- Amendment 5 logged then implemented (GBLUP-PC = GBLUP + 5 PCs fixed; E10 = E1/E2 partitions with GBLUP and GBLUP-PC; rows add pa, pa_s, shift). Dev E10 running (results/full_dev_run_E10_s14.log).
- Re-analyses done (post hoc, stored outputs): results/release/amendment4_reanalysis.* (random baseline FDR 0.79-0.81; seldiff; P(list|superior)); r01_sizes/strata/dataset_weighted/calibration_groups/h2_* (scripts/r01_reanalysis.py); r01_abstention.csv (LGO-CS go/no-go Youden 0.31 vs max-prediction baseline 0.28-0.32); results/dev/r01_relatedness.csv (RM-CS/LGO-CS calibration matched in relatedness, shared calibration far more related).
- Release E9 DONE (63 units; +1 rows reproduce E1/E2 exactly; results/release/pooled_E9.csv): desirable direction, shift: LGO-CS FDR 0.113 (unit share 5.3% -> not valid), RM-CS 0.217, truncation 0.724, Bayes 0.006.
- Table 1 now has directed traits, h2, candidate sizes, lines above c; Supp. Table S2 adds q = 0.3 (build_supplementary.py edited, not yet rebuilt).
- Amendment 6 / E11 (fixed vs re-drawn cohort, dev only, R01-13) implemented; dev E11 running (results/full_dev_run_E11_s14.log).
- Planned text-only responses: R01-14 drop phenotyping-cost conclusion, state 1/(m+1) arithmetic; R01-15 c must be known at selection time, no checks in EasyGeSe, q=0.3 reported; R01-17 delete early-generation recommendation, 'over random partitions of these panels'; R01-06 temporal data not available -> limitation, narrow title, pine = half-sib families; R01-07 retitle, exploratory labels; R01-21 human placeholders.
- Key facts for text: E2 candidate sets median 11 (IQR 7-19), 26.5% partitions without a superior line; rice subpop RM-CS calibrates on ONE group (FDR 0.249), km10 on 3; pine h2 0.71-0.95.

## STOP POINT session 13 (user stop; continuing in a new account) — read first
- Branch: claude/pensive-faraday-mkp7ty, all work pushed. R0 revision COMPLETE (R00-02 closed; only human-only R00-08/09/27 open). E4 complete.
- Review R1 (domain expert, REVIEW/review_R01.md): Reject; 22 issues in issues.csv (1 FATAL, 7 MAJOR, 8 MODERATE, 6 MINOR). R01-01 FATAL verified: no per-trait selection direction (disease scores count susceptible lines as superior).
- Response started: Amendment 4 in experiments/PREREGISTRATION.md + data/trait_direction.csv (26 directed traits) committed BEFORE any run; DECISIONS.md entry. E9 runner implemented (run_all.py, data.trait_directions, pa column in experiments.run_replicate); quick mode OK; dev E9 run stopped by user at 54 units DONE (resume with same command). scripts/amendment4_reanalysis.py written, not yet run.
- Next steps: see state.json next_action.

## Session 13 (branch claude/pensive-faraday-mkp7ty) — read first
- ff to practical-keller-7zjib4 (session 12): E4 COMPLETE 18/18. Dev analysis re-run; manuscript_numbers, tables, figures, supplement (S1 now 18 units with LGO-CS), render (0 unknown placeholders), assemble (8,009 words), style_lint 0.
- {{e4.text}} and {{e4.cs_shared_sentence}} written (Results 'Score model'; Discussion). response_R00.md Addendum 5 (R00-02). Next: verifier on R00-02, then review cycle R1.
- Verifier on R00-02: 0 number mismatches; text fixes (a)-(d) applied; R00-02 CLOSED. All R00 issues closed except human-only R00-08/09/27. Next: review cycle R1.
- Branch: claude/nifty-ritchie-k98icy, all work pushed (contains everything up to session 10 + session 11).
- E4 stopped by the user at 16/18 units DONE, 354 replicate checkpoints committed. Remaining: pine CWAL 17/20 reps, rice Flag_leaf_width 17/20 reps (~20 min on 4 CPUs). Restart command in state.json next_action.
- Environment: needs zenodo.org access (personal env 'f_1' or Default if it allows it); run scripts/setup_env.sh.
- Remaining open: R00-02 (E4 text), human-only R00-08/09/27.

## Session 11 (branch claude/nifty-ritchie-k98icy) — read first
- Merged optimistic-cori-fzwkbg (session 10, 15/18 E4 units DONE, 331 checkpoints). Environment allows zenodo; data checksums OK; verify_state OK; 19 tests pass.
- E4 restarted from checkpoints: results/full_dev_run_E4_s11.log, commit_loop pushes every 10 min. Remaining at restart: pine CWAC (8 reps), pine CWAL (16 reps), rice Flag_leaf_width (5 reps); ~1.5 h. If killed: python run_all.py --mode full --exp E4 --split-traits --workers 4 > results/full_dev_run_E4_s12.log 2>&1 & then bash scripts/commit_loop.sh $! results/full_dev_run_E4_s12.log &
- manuscript_numbers.py dev_only(): new E4/E6 keys fdr_lo/hi, power_lo/hi, nviol, ne, cfdr(_lo/_hi) for the E4 paragraph.

## Session 10 (branch claude/optimistic-cori-fzwkbg) — read first
- Fast-forwarded to sharp-knuth-vtz61f (session 9). Switched to env f_1; data checksums OK; verify_state OK; 19 tests pass.
- R00-23 closed (verifier pass 7; supplement one interval per estimate). E4 restarted from 305 checkpoints (13/18 DONE; first attempt hit a cache race, fixed by atomic cache write): results/full_dev_run_E4_s10c.log; commit_loop pushes every 10 min. If killed: python run_all.py --mode full --exp E4 --split-traits --workers 4 > results/full_dev_run_E4_s11.log 2>&1 & then bash scripts/commit_loop.sh $! results/full_dev_run_E4_s11.log &

# HANDOFF (updated 2026-12-02, session 7)

## STOP POINT session 9 (user stop; continuing in a new account) — read first
- Branch: claude/sharp-knuth-vtz61f, all work pushed (contains everything from pensive-faraday-mkp7ty + session 9).
- E4 stopped by the user at 13/18 units DONE, 305 replicate checkpoints committed; restart resumes from them (command in state.json next_action; ~1.5 h left on 4 CPUs).
- Environment: Default env blocks zenodo.org; switch to personal env 'f_1' (or create one allowing zenodo.org, api.crossref.org, eutils.ncbi.nlm.nih.gov, export.arxiv.org, www.ebi.ac.uk, www.frontiersin.org) and run scripts/setup_env.sh.
- Verifier pass 4: R00-12 closed; R00-23 still partial -> three text fixes applied (response_R00.md Addendum 4), need verifier pass 5. Manuscript build not yet re-rendered after these source edits (render after E4).
- Remaining open: R00-02 (E4), R00-23 (verify), human-only R00-08/09/27.

## STOP POINT session 8 (user stop; continuing in a new account) — read first
- Branch: claude/pensive-faraday-mkp7ty, all work pushed. E4 stopped by the user at 12/18 units DONE, 278 replicate checkpoints committed; restart resumes from them (command in state.json next_action; ~2-3 h left on 4 CPUs).
- Environment: needs a cloud env allowing zenodo.org (personal env 'f_1' exists in the old account; a new account must create one: zenodo.org, api.crossref.org, eutils.ncbi.nlm.nih.gov, export.arxiv.org, www.ebi.ac.uk, www.frontiersin.org) and run scripts/setup_env.sh. Container restarts killed E4 twice this session; always restart from checkpoints.
- Verifier pass 3 done: R00-03, R00-10 closed; R00-12/23 text fixes applied (response Addendum 3), need verifier pass 4. Only unknown placeholders: {{e4.text}}, {{e4.cs_shared_sentence}}.

## Session 8 (branch claude/pensive-faraday-mkp7ty) — read first
- Fast-forwarded to practical-keller-7zjib4 (session 7). Moved this session onto the personal env "f_1" (zenodo allowed); data re-downloaded, checksums OK, verify_state OK, 19 tests pass.
- E4 restarted from 140 checkpoints (6/18 DONE): results/full_dev_run_E4_s8c.log (restarted after container restart at 158 checkpoints), commit_loop pushes every 10 min. If killed: same command as in state.json next_action.
- Verifier pass 3: R00-03, R00-10 closed; R00-12 and R00-23 one text edit each, applied (response_R00.md Addendum 3); statuses stay partial until a verifier confirms.

## STOP POINT session 7 (user stop; continuing in a new account) — read first
- Branch: claude/practical-keller-7zjib4, all work pushed. E4 stopped by the user at 6/18 units DONE, 140 replicate checkpoints committed; restart resumes from them (command in state.json next_action).
- Environment: a new account needs a cloud environment that allows zenodo.org (plus api.crossref.org, eutils.ncbi.nlm.nih.gov, export.arxiv.org, www.ebi.ac.uk, www.frontiersin.org) and runs scripts/setup_env.sh.
- Only unknown placeholders in render: {{e4.text}}, {{e4.cs_shared_sentence}}. R00 statuses: see REVIEW/issues.csv; session-7 fixes (Addendum 2 in REVIEW/response_R00.md) await verifier pass 3.

## Session 7 (branch claude/practical-keller-7zjib4)
- Fast-forwarded to charming-gates-2kr5y3 (session 6). Data and caches present; verify_state OK; 19 tests pass.
- E4 restarted from checkpoints at ~15:47Z (results/full_dev_run_E4_s7.log), commit_loop pushes every 10 min; 4/18 units DONE at 16:10Z.
- Verifier pass 2 (REVIEW/verification_R00.md): R00-01 closed; R00-03/10/12/23 partial; 5 new problems. All fixed in session 7 (see REVIEW/response_R00.md Addendum 2): Table 2 per-alpha verdicts for truncation/plug-in (plug-in E2 fails at alpha 0.1), matched local-vs-LGO comparisons with CIs (scripts/e3_returned_lists.py), wording/labels/notes. Statuses still 'partial' until verifier pass 3.


## Session 6 (branch claude/charming-gates-2kr5y3) — read first
- Fast-forwarded to optimistic-faraday-koc24m (session 5). The Default environment of this account allows zenodo.org; data re-downloaded, checksums OK, verify_state OK, 19 tests pass.
- Why E4 never finished before: each unit (trait x 20 reps x 3 models) takes 1.5-2 h without checkpoints, and every session ended first. Deviation 9: run_all.py now writes per-replicate checkpoints `results/runs/E4/<hash>/dev/<ds>/<trait>__none.reps/rep_<r>.pkl.gz` (identical rows verified).
- E4 restarted (results/full_dev_run_E4_s6.log); scripts/commit_loop.sh commits+pushes checkpoints every 10 min. If killed: `python run_all.py --mode full --exp E4 --split-traits --workers 4 > results/full_dev_run_E4_s7.log 2>&1 &` then `bash scripts/commit_loop.sh $! results/full_dev_run_E4_s7.log &`. Finished replicates are skipped.
- Independent verifier on R00 (REVIEW/verification_R00.md): 18 closed, 8 partial, R00-02 open. Then fixed the partial items that are author-fixable: R00-01 (Supp. Table S10 list sizes; S8(a) cited as alpha sweep), R00-03 (Conclusion wording), R00-10 (supplement residue), R00-12 (scripts/e3_returned_lists.py: local-calibration returned lists ~0.39 at alpha 0.2), R00-23 (abstract CIs; Methods interval statement), CS-z label unified. Response addendum at the end of REVIEW/response_R00.md. These still need a verifier pass (statuses remain 'partial').
- Similarity check: scripts/similarity_check.py -> REVIEW/similarity_report.md (0 flagged; abstracts only).
- Human-only items: R00-08 (prereg deposit/DOI), R00-09 (related-manuscript details), R00-27 (placeholders).
- E4 speed: ~4-7 min per replicate per worker; 360 replicates on 4 workers ≈ 9 h (from 10:57Z).

## Session 5 (branch claude/optimistic-faraday-koc24m) — read first
- Merged quirky-darwin-5wygza (ff) and peaceful-tesla-s0dyt1 (parallel session-4 branch; quirky versions kept on conflicts; its response draft saved as REVIEW/response_R00_alt_draft_peaceful.md).
- New account: personal env 'f_1' created (zenodo.org, api.crossref.org, eutils.ncbi.nlm.nih.gov, export.arxiv.org, www.ebi.ac.uk, www.frontiersin.org) with setup script running scripts/setup_env.sh. Data re-downloaded, verify_state OK, 19 tests pass.
- E4 (Amendment 2) restarted 2026-12-02T08:56Z: results/full_dev_run_E4_s5.log; a background loop commits results/runs/E4 every 10 min. If killed: `python run_all.py --mode full --exp E4 --split-traits --workers 4` (DONE markers skip finished units).
- R00-01 list-size sentence DONE (ls.* keys in manuscript_numbers.py). response_R00.md being updated by a subagent for session-4 fixes.
- After E4: analyze.py --scope dev; fill {{e4.text}} / {{e4.cs_shared_sentence}}; numbers, render (0 unknowns), tables/figures, build_supplementary, assemble_manuscript, style_lint; R00-02 in response; independent verifier; R1.

## STOP POINT session 4 — read this first (user stop, usage limit; continuing from a new account)
- Branch: claude/quirky-darwin-5wygza (all work pushed). It contains everything from practical-keller-7zjib4 plus session 4.
- ENVIRONMENT: a new account will NOT have the personal cloud environment "f_1". The Default environment blocks zenodo.org, so data download fails. Create an environment allowing: zenodo.org, api.crossref.org, eutils.ncbi.nlm.nih.gov, export.arxiv.org, www.ebi.ac.uk, www.frontiersin.org (setup script: `if [ -d f_1 ]; then (cd f_1 && bash scripts/setup_env.sh) || true; fi`). Group files are committed (get_groups.py failure is harmless).
- E4 (Amendment 2): NOT done, 0/18 units — killed by the user stop after ~25 min. Restart: `python run_all.py --mode full --exp E4 --split-traits --workers 4` (~8-10 h on 4 CPUs). Placeholders {{e4.text}} and {{e4.cs_shared_sentence}} are the only unknowns in render.
- Session-4 fixes done (not yet reflected in REVIEW/response_R00.md, which was drafted before them): R00-03 (Table 2 'no (borderline)' for LGO-CS E2 a0.2; abstract states H2b rejected; RM-CS a0.05 above alpha), R00-04 (post hoc wording), R00-05 (dataset-level labels; limitation on no post hoc datasets), R00-06/26 (cluster bootstrap over 194 distinct groups in X1 and Fig 4B; LGO-CS relatedness CI now includes 0, text revised; Fig 5 caption), R00-08/09/27 (Methods wording; checklist items: prereg deposit, related manuscript, similarity check, cover-letter placeholders), R00-10 (readable labels in Supp. Results S1), R00-12 (unmatched candidates stated), R00-13 (Bates initials), R00-15 (scripts/table3_twostage.py; dataset-level CI column for all 26 Table 3 comparisons), R00-16/17 (S1–S9 in assembly; E1 strata plant-only 14 units), R00-18 (duplicate TableS files removed), R00-21 (E3 eligibility in Methods), R00-23 (one CI per estimate in Table 2; S8 note), R00-24 (Fig 4 panel labels), R00-25 (access-log entries by job in Supp. Methods S1), R00-01 partly (Bayesian conditional sentence in Discussion; scripts/list_sizes.py -> results/release/list_sizes.csv computed but NOT yet used in text).
- Remaining: E4 (R00-02), list-size sentence (R00-01), update response_R00.md, independent verifier, review cycle R1+.

## Session 4 (branch claude/quirky-darwin-5wygza) — read first
- Environment: personal cloud env "f_1" recreated (zenodo etc. allowed) with a setup script that runs scripts/setup_env.sh.
- E4 (Amendment 2) running, started ~07:53 UTC, 18 jobs/4 workers; a background loop commits finished E4 units every 10 min.
- REVIEW/response_R00.md drafted (subagent): 6 addressed, 20 partial, R00-02 pending E4. Since then fixed: Table 2 borderline flag (LGO-CS E2 a0.2), E1 strata plant-only (14 units), abstract (H2b rejected; post hoc wording), Bates initials, S1–S9, duplicate TableS files removed, runtime cache, R00-01/08/09/12/21/24/27 text/checklist. response_R00.md NOT yet updated for these.
- Remaining partial: R00-05 (label dataset-level intervals), R00-06/26 (group-clustered intervals, Fig 5 caption), R00-10 (raw labels/paths in supplement), R00-15 (dataset-level resampling of the Holm family), R00-23 (one CI per estimate), R00-25 (access log by job), R00-01 (list-size spread).

## STOP POINT session 3 — read this first
- Branch: claude/practical-keller-7zjib4 (all work pushed). Environment: use the personal cloud environment "f_1" (allows zenodo.org etc.); the Default environment blocks zenodo, so data download fails there.
- R0 desk check (REVIEW/review_R00.md, REVIEW/issues.csv): reject, 2 FATAL / 7 MAJOR / 8 MODERATE / 10 MINOR. All issues still status=open (no verifier yet); REVIEW/response_R00.md NOT yet written.
- Done for R0: Amendments 2-3 and Deviations 7-8 in experiments/PREREGISTRATION.md; conditional-FDR (returned lists) re-analysis; strata/two-stage/HL/E3-by-group/seed stability (scripts/revision_r00.py); E7 (release, plant datasets complete; pig 1 unit missing, external only) and E8 complete, analysed by scripts/analyze_e7e8.py; plant-only primary pool; manuscript rewritten (new title, structured abstract, Results, Discussion, Figure 7, captions, cover letter 09_cover_letter.md); references rebuilt (81 verified); supplement S1-S9; assemble_manuscript.py.
- KEY FINDINGS now in text: conformal rules control average FDR mostly by abstaining; returned lists' error ~0.44 (LGO-CS, shift) / ~0.31 (random) at alpha 0.2; lists equal size-matched truncation (split CS selects top-k by construction); LGO-CS unit-level criterion at alpha 0.2 borderline (6-7 of 124 vs 6 allowed) -> reported as not met.
- E4 (Amendment 2) RESTARTED in session 4 at 2026-12-02T07:54:07Z (results/full_dev_run_E4_s4.log). If killed, rerun the same command; DONE markers skip finished units.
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

## Session 14 end (user hit usage limit)
- response_R01.md drafted (all 22 points); R01-11 and R01-13 have "[Numbers pending]" markers to replace.
- dev E10 complete (173 units, 0 FAIL), reproduction exact. Release E10 was started and stopped part-way; dev E11 stopped part-way (pine remaining). Both resume via DONE markers; see state.json next_action.
- analyze_r1.py now has e11() (dev only) writing results/dev/pooled_E11.csv used by manuscript_numbers e11.* keys.
- Runs need the f_1 environment (zenodo access) for data download.

## Session 19 (branch claude/sharp-knuth-vtz61f) — read first
- Merged pensive-faraday-mkp7ty (session 18). Amendments 7-9 logged before runs; E12 (hCe, hCe-U, FDP bound), E13 (Choi 2026 pooling with pilot), E14 (OptCS-Full) run on release; E12 reproduces E1/E2 exactly.
- Key results (alpha=q=0.2, new group): hCe FDR 0.000, list 0.1%; hCe-U 0.171, list 22%, cFDR 0.743; FDP bound coverage 73% (RM-CS lists); pilot-CS (b=10) 0.041, list 9.8%; corrected pooling 0.004, list 1.6%; OptCS-Full 0.062, list 17.1%, cFDR 0.368 (LGO-CS 0.439).
- R02 MAJOR/MODERATE closed after independent verification (REVIEW/verification_R02.md, 15 fixes applied; response_R02.md Addendum 1).
- Authors per user: P N Bhargav Teja (first), second author placeholder (corresponding), both VIT Vellore; no funding; no competing interests; code on request.
- Final build: manuscript/Final_Manuscript.docx/.pdf (41 pages), supplementary/Supplementary_Material.docx. Main text 11,961 words (limit 12,000); abstract ~340 words.

## Branch pensive-faraday (parallel "session 19", older base c44f535) merged
Its finalisation edits (plain title, author block, CRediT, cover letter, 7 refs) were made on the pre-R02 manuscript and are superseded; refs merged by id; scripts/fix_docx_tables.py kept for DOCX table layout.

## Session 23 (branch claude/pensive-faraday-mkp7ty) — read first
- Merged nifty-ritchie (session 22). Ran pilot_v7 (Amendment 12): LGO-CS-P ≈ PM-LGO power on dev pool (expectation not met; reported). Fixed R03 text issues; verifier: 4 closed, 10 partial (see REVIEW/verification_R03.md; remaining items are figure error bars, extra baselines, tests for pilot rules).
- Authors final: P N Bhargav Teja; Ragavan K (corresponding), SCOPE, VIT Vellore. Title: "Choosing new plant lines from DNA-based predictions: how often the picks are wrong, and whether testing a few lines first helps".
- Final package: Target_Journal_Submission/Submission_FrontiersPlantSci.zip (manuscript 35 pp, supplement 48 pp, cover letter 2 pp; 0 placeholders).
- HUMAN: make repo public (+Zenodo DOI), confirm funding none / CRediT, suggest reviewers, submit.
