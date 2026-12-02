# Controlling the average false discovery rate does not make genomic selection lists reliable: a pre-registered evaluation under genetic shift

Running title: False discoveries in genomic selection

# Abstract

**Introduction:** Genomic selection decides which untested lines to advance, but the share of advanced lines that are truly superior is rarely measured, and available error statements assume that candidates resemble the training population.

**Methods:** On seven public plant datasets (77 traits), with two animal datasets as external checks, we measured the false discovery rate (FDR, the expected share of selected lines not in the top 20% of the reference population), how often a list was returned, the error of returned lists and power. Candidates were random lines or a whole new genetic group. Rules were truncation selection, plug-in thresholds, Gaussian intervals, a Bayesian FDR rule and conformal selection under three calibration designs. Choices were pre-registered on development data; locked data were evaluated once; later analyses are labelled post hoc.

**Results:** Truncation selection had an FDR of 0.510 (95% CI 0.470–0.553) for random candidates and 0.680 (0.661–0.701) for a new group, where even the single best-predicted candidate was not superior in about two of three cases. At a target of 0.2 under new-group shift, the pre-registered relationship-matched split did not control the FDR (0.215; 0.203–0.227). Leave-group-out cross-conformal selection, a pre-release amendment, kept the pooled FDR at 0.120 (0.104–0.135) but did not robustly meet the pre-registered unit-level limit and had less power than the relationship-matched split, rejecting the amendment hypothesis. It returned a list in 29% of cycles, and returned lists had an error of 0.439 (0.397–0.479), 0.308 (0.246–0.377) even for random candidates, nearly that of truncating equally many lines. At α = 0.2, conformal rules also failed the unit-level limit for random candidates; a post hoc breakdown places these failures in datasets whose candidate cohort was fixed, an explanation not yet tested. The Bayesian rule's returned lists were near the target (0.188 (0.130–0.257)), but it returned one in 5% of cycles.

**Discussion:** FDR-controlling rules achieve average control mainly by abstaining; within a cycle they choose how many top-ranked lines to advance, not which. Their nominal level describes a long-run selection policy, not the error of the list in hand, and under genetic shift the limit is the ranking accuracy of the prediction model.
