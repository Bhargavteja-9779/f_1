# Design-matched pilots for false-discovery-controlled genomic selection in new genetic groups

Running title: Pilot-informed error-controlled selection

# Abstract

**Introduction:** Genomic selection decides which lines to advance, but how many of them fall below a selection threshold is rarely measured. Error statements assume candidates resemble the training population; a new genetic group does not.

**Methods:** On seven public plant panels (77 traits; pig and oyster as external checks) we measured the false discovery rate (FDR) of truncation, Bayesian and conformal selection for random candidates and for a new genetic group, in a plan fixed on development data before one locked evaluation. We then derived an information ceiling for score-based rules and proposed rules for a small phenotyped pilot of the new group based on design matching: calibration groups are treated exactly as the new group. We tested them in a pre-specified post hoc run on the locked data, in a known-truth simulation and with biased pilots.

**Results:** For a new group, truncation's FDR was 0.680, close to random selection (0.790). FDR-controlling rules met the 0.2 target mainly by returning no list; lists returned by leave-group-out conformal selection (LGO-CS) had an error of 0.439. The ceiling explains this: at the observed within-group predictive abilities (dataset medians 0.18–0.69), no score-based rule can return lists with error ≤ 0.2, yet marginal control allows substantial power. With a ten-line pilot, pilot-matched cross-conformal selection raised power over LGO-CS by 0.051 (95% CI 0.019 to 0.090) at an FDR of 0.128. Pilot-prevalence adaptive selection had 1.31 times the power of LGO-CS (FDR 0.171; 78% of the ceiling); its pre-specified gain had an interval just including zero (-0.005 to 0.238). In simulation they controlled the FDR in every setting, including non-normal residuals, and their advantage grew to 4.8-fold with the unpredictable group offset. Power rose with pilot size. Pilots of top-predicted lines raised the adaptive rule's FDR to 0.345 unless calibration groups' pilots were chosen likewise (0.198).

**Discussion:** In new genetic groups, within-group predictive ability bounds returned-list error, and FDR control is an average including abstention. A small pilot with design-matched calibration recovers much of the attainable power at a controlled average error; any genotype-based pilot protocol works if also applied to the calibration groups.
