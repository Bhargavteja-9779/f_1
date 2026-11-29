# Verification of journal metrics (D.5)

Access date for every item: **2026-11-29**.

| Metric | Value used | Source | How verified | Caveat |
|---|---|---|---|---|
| JIF 2025 and JCR quartile, all Frontiers journals | `frontiers_impact_table_2026.csv` (144 rows) | Frontiers impact page https://www.frontiersin.org/about/impact (table "Journal Impact Factors and CiteScores", columns JIF / CiteScore / JIF rank quartile / CiteScore rank quartile), parsed by code from the page HTML | Publisher-reported values from Clarivate JCR 2026 release. | Not read directly from Clarivate JCR (subscription). Quartile column does not name the category; for multi-category journals it may be the best category. |
| Plant Science JIF 5.9 | 5.9 | Same table; also the journal's own page https://www.frontiersin.org/journals/plant-science/about ("5.9 Impact Factor, 10.8 CiteScore") | Two Frontiers pages agree. | — |
| Plant Science category rank | Plant Sciences, 33/273 → Q1 | Third-party mirror: https://manusights.com/blog/frontiers-in-plant-science-impact-factor (via web search 2026-11-29); impactfactorforjournal.com also lists "5.9, Q1, PLANT SCIENCES" | Independent of Frontiers; agrees with Frontiers' Q1. 33/273 = 0.12 → top quartile. | Mirror, not Clarivate. Human should confirm in JCR (checklist item). |
| Plant Science indexing | Web of Science SCIE | Journal about page | Read from page | — |
| Not suppressed / on hold | No action found | Web search "Clarivate Web of Science on hold suppressed delisted Frontiers…" (2026-11-29); JIF issued in June 2026 release | Suppressed titles receive no JIF; no hold reports found | Master Journal List live status not checked (login). |
| Submission→acceptance times | see `timeline_samples/` | PubMed E-utilities efetch `<History>` (received/accepted) for articles listed by Europe PMC (JATS research-article); Frontiers article pages ("Received … Accepted …", "Sec. …") for section-level and non-PubMed journals | Cross-check: article 10.3389/fpls.2026.1856220 — page dates 2026-04-15 / 2026-05-29 (44 d) | Published papers only (rejections invisible) → lower bound on the real experience. Dates measure submission→acceptance only; NOT first decision, review duration or acceptance→publication. |
| APC | CHF 3,150 (A-type) | https://www.frontiersin.org/journals/plant-science/for-authors/publishing-fees | Read from page | — |
| Article type rules | Original Research ≤ 12,000 words; IMRaD | https://www.frontiersin.org/journals/plant-science/for-authors/article-types | Read from page | — |
| Reference style | Harvard (author-date) | In-text citations on a 2026 Plant Science article page | Pattern "(Author et al., Year)" | Confirm in template. |

## Timeline-measurement limitations
1. Only published articles are observed; rejected manuscripts and those still in review are invisible, so real submission→decision experience is slower than these numbers suggest.
2. PubMed History dates are deposited by the publisher; one manual cross-check matched the article page.
3. "Original Research" filter: PubMed-route journals use JATS `research-article` (may include Brief Research Reports / Methods); article-page route uses the printed article type.
