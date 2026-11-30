# Sibling projects (E.2b)

## Check 1 — 2026-11-29 ~21:45 UTC
Discovered via the session's repository listing; all public, read with `git clone` + `git show <branch>:STATE/state.json`.

| Repo | Branches read | Most advanced state | Journal | Topic | Method | Datasets |
|---|---|---|---|---|---|---|
| f_2 | main, claude/epic-ritchie-4zb9sj | C.1 only, P0 journal selection | none | none | none | none |
| f_3 | claude/modest-wright-slrnku | C.1 only, P0 journal selection | none | none | none | none |
| f_4 | pnbt/festive-feynman-mv8x2p | C.1 only, P0 journal selection | none | none | none | none |
| f_5..f_11 | not found in repository listing | — | — | — | — | — |

Implication: all four projects are running concurrently from the same starting point, so they are at risk of converging on the same journal/topic.
Mitigation: f_1 has N=1, so under E.2b.5 the higher-N project changes direction on overlap. f_1 will still
(a) write its topic/method/datasets to STATE/state.json and push immediately after choosing, and
(b) re-check siblings before tagging topic-frozen and before final packaging.

## Check 3 — 2026-11-30T02:51:22Z (before topic-frozen)
| Repo | Most advanced branch/step | Journal | Topic | Datasets |
|---|---|---|---|---|
| f_2 | main / E.4 | Frontiers in Microbiology (Antimicrobials…) | Breakpoint drift as label noise in public AST data | NCBI BioSample antibiograms, Pathogen Detection |
| f_3 | claude/modest-wright-slrnku / 4.1 | Frontiers in Plant Science (Technical Advances, provisional) | Environment-level conformal prediction intervals for GP in untested environments | G2F maize hybrids 2014–2017 (Zenodo 6366736) |
| f_4 | pnbt/festive-feynman-mv8x2p / G.E2 | Frontiers in Plant Science (Plant Breeding) | Homology/domain-controlled re-evaluation of plant R-protein predictors | RefPlantNLR, UniProt |

Overlap assessment for f_1 (FDR-controlled conformal *selection* under *genetic-group* shift, EasyGeSe):
- f_3: different research question (intervals for untested environments vs error-controlled selection of candidates under relatedness shift), different shift type and output; **shared element = conformal method family + G2F maize data** (EasyGeSe maize is the G2F 2022 competition set, Washburn et al. 2025). Action: f_1 removes maize from its study (PREREGISTRATION Deviation 2) so the two projects share no dataset. f_1 has N=1 priority; no further change required of f_1.
- f_2, f_4: no overlap.
