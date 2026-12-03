# False discoveries among genomically selected lines from new genetic groups: conformal selection evaluated in public plant panels

Running title: False discoveries in genomic selection

# Abstract

**Introduction:** Genomic selection decides which untested lines to advance, but the share of advanced lines that fall below a selection threshold is rarely measured, and available error statements assume that candidates resemble the training population.

**Methods:** On seven public plant panels (77 traits), with two animal datasets as external checks, we measured the false discovery rate (FDR: expected share of advanced lines below the top 20% of the training phenotypes), how often a list was returned, the error of returned lists, power and selection differential. Candidates were random lines or a whole new genetic group. Rules were truncation, plug-in thresholds, Gaussian intervals, a Bayesian FDR rule and conformal selection with three calibration designs. The plan was fixed on development data and committed before a single evaluation on locked data; analyses added later, including a repetition in each trait's desirable direction and a structure-adjusted model, are labelled post hoc.

**Results:** Truncation had an FDR of 0.510 (95% CI 0.470–0.553) for random candidates and 0.680 (0.661–0.701) for a new group, close to random selection (0.790), because predictive ability within new groups was {{pa.release.newgroup.GBLUP.pearson}}. At a target of 0.2 under shift, the pre-registered relationship-matched split did not control the FDR (0.215; 0.203–0.227). Leave-group-out cross-conformal selection, added before the evaluation, kept the pooled FDR at 0.120 (0.104–0.135) but did not robustly meet the unit-level criterion. It returned a list in 29% of partitions, and returned lists had an error of 0.439 (0.397–0.479), nearly that of truncating equally many lines (post hoc). Abstention identified groups containing lines above the threshold, but no better than checking whether the best prediction exceeded it. Results were unchanged in the desirable trait direction and with principal-component covariates (post hoc).

**Discussion:** In these panels, FDR-controlling rules achieved average control mainly by abstaining and chose how many top-ranked lines to advance, not which. Their nominal level is an average over selections, not the error of the list in hand; for new material the limit is the within-group predictive ability of the model.
