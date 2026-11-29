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
