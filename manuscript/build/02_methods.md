# Materials and methods

## Data

We used nine curated genomic prediction datasets distributed by EasyGeSe (Quesada-Traver et al., 2025) under a CC-BY-4.0 licence: bread wheat, rice, loblolly pine, barley, common bean, lentil, soybean, pig and eastern oyster. The collection also contains a maize hybrid set, which we excluded before analysis to avoid overlap with a related project (deviation log, Supplementary Methods S2). Marker genotypes were coded 0/1/2, imputed by the providers, and filtered here to minor-allele frequency ≥ 0.05 on the analysed lines. Phenotypes were the adjusted means supplied with each dataset. The original studies describe the material and trials: a panel of European elite wheat cultivars (Gogna et al., 2022), a rice diversity panel (Zhao et al., 2011), a loblolly pine population of full-sib families (Resende et al., 2012), barley genebank accessions (Gonzalez et al., 2021), a common bean MAGIC population (Diaz et al., 2020), a lentil diversity panel (Haile et al., 2020), a soybean diversity panel (Kaler et al., 2017), commercial pig populations (Xie et al., 2021) and four F2 families of eastern oyster (McCarty et al., 2022). A trait was analysed when it had at least ten distinct values and at most 20% missing records, a rule fixed before any analysis that removes binary and few-level scores for which a top-quantile threshold is undefined (79 traits in total; Table 1).

Two kinds of genetic groups defined the shift scenarios. For every dataset we formed genetic clusters by k-means (k = 10, 20 random starts) on the first ten principal components of the marker matrix. Where the original studies released group labels we also used them: full-sib families of the loblolly pine CCLONES population, recovered from the published pedigree (Resende et al., 2012), which assigns the 926 trees to 71 maternal × paternal combinations, 63 of them with at least three trees (the original study describes 61 families), and the rice subpopulations (indica, aus, temperate japonica, tropical japonica, aromatic, admixed) assigned by Zhao et al. (2011). Clusters, principal components and the genomic relationship matrix use genotypes only, so computing them on all analysed lines does not expose phenotypes.

## Test-set lock and development data

Before fitting any model we divided the data into a development part and a locked confirmation part (Supplementary Methods S1). Development used 80% of the lines of wheat, rice and pine. The remaining 20% of those lines, all lines of barley, common bean, lentil and soybean, and the two non-plant datasets were locked. Every design choice in this paper was made on development data, and every access to locked data was logged automatically (58 log entries, including cache construction). Experiments E1–E3 were evaluated on the locked data once; a first attempt was aborted after six units for a technical reason and its outputs were discarded unread. Experiment E5 was evaluated twice, because a coding error overwrote its heritability labels; the first output could not be analysed and was replaced by a re-run with identical seeds (9 log entries). The study plan, including hypotheses, endpoints, seeds, statistical tests and failure criteria, was committed to the public repository before the release run, and all later changes are listed with dates in a deviation log (Supplementary Methods S2).

## Breeding decision and error rates

Consider a set of candidate lines with genotypes but no phenotypes. A line is called truly superior if its phenotype exceeds a threshold c, set to the (1 − q) quantile of the training population (q = 0.2 in the primary analysis, so that "superior" means belonging to the top fifth of the reference population). A selection rule returns a set R of candidates to advance. Its false discovery proportion is the share of advanced lines that are not truly superior, FDP = |{j ∈ R : y_j ≤ c}| / max(|R|, 1), and its false discovery rate (FDR) is the expected FDP over repeated breeding cycles. Power is the share of truly superior candidates that are advanced.

## Score models

All rules start from predicted values μ̂(x). The main score model was genomic best linear unbiased prediction (GBLUP) with the VanRaden (2008) relationship matrix and variance components estimated by restricted maximum likelihood using the spectral algorithm of Kang et al. (2008). GBLUP also provides the predictive variance of each candidate, which grows as the candidate becomes less related to the training set. In a secondary experiment we replaced GBLUP by a Gaussian-kernel ridge regression (RKHS; bandwidth and ridge chosen from a 4 × 3 grid by inner three-fold cross-validation) and by LightGBM (six configurations of leaves, learning rate and rounds chosen by inner three-fold cross-validation). Each model was tuned only on its training lines.

## Selection rules

We compared rules that breeders use or that the literature proposes.

*Truncation* advances the top q fraction of candidates by predicted value, the usual implementation of genomic selection. *Plug-in* advances every candidate with μ̂ > c. *One-sided interval* advances a candidate when the lower (1 − α) Gaussian bound of its GBLUP predictive distribution exceeds c. *Bayesian FDR* ranks candidates by the GBLUP posterior probability that y ≤ c and advances the largest top set whose mean posterior null probability is at most α (Müller et al., 2004).

*Conformal selection* (Jin and Candès, 2023) turns predictions into p-values with a labelled calibration set that was not used for training. With the clipped score V_i = M·1{y_i > c} + c − μ̂(x_i) for calibration line i (M large) and V̂_j = c − μ̂(x_j) for candidate j, the conformal p-value is

p_j = (1 + |{i : V_i < V̂_j}|) / (n + 1),

that is, one plus the number of calibration lines that are not superior yet are predicted above candidate j, divided by n + 1. The Benjamini–Hochberg procedure at level α applied to {p_j} controls the FDR in finite samples when calibration and candidate lines are exchangeable (Jin and Candès, 2023). This guarantee concerns the observed phenotype; we examine the genetic value separately.

The rules differ in how the calibration set relates to the candidates (Figure 1). With *shared calibration* (CS-shared), calibration lines are a random subset of the training groups, which is what a random split of historical data gives. With a *relationship-matched split* (RM-CS), the groups other than the candidates' group are divided at random into training groups (70%) and calibration groups (30%), so calibration lines are as unrelated to the training set as the new candidates are; when groups are exchangeable, calibration and candidate scores are then exchangeable in distribution over the random assignment of groups. For comparison, a shared calibration set of the same size was drawn from the training groups and removed from training, so that RM-CS and CS-shared use identical numbers of training and calibration lines.

*Leave-group-out cross-conformal selection* (LGO-CS), added by a dated amendment after the development analysis described in Results, uses all non-candidate lines for both training and calibration. The groups are split into K = min(10, number of groups) folds; model k is fitted without fold k, every line in fold k receives its prediction from model k, and candidate j is compared with calibration line i through the same model:

p_j = (1 + |{i : y_i ≤ c, μ̂_{k(i)}(x_i) > μ̂_{k(i)}(x_j)}|) / (N + 1),

followed by Benjamini–Hochberg at level α. With one fold this reduces to split-conformal selection. Like cross-validation-based prediction intervals (Barber et al., 2021), cross-conformal p-values lack the exact finite-sample guarantee of the split version, so we evaluated validity empirically.

We also evaluated two corrections for covariate shift: weighted conformal selection with the pruning algorithm of Jin and Candès (2025) and plain Benjamini–Hochberg on weighted p-values. Weights were density ratios of a one-dimensional relatedness statistic (the mean of each line's five largest genomic relationships with the training set) estimated by logistic regression and capped at 20. Weights estimated from genotype principal components were tried during development and abandoned because they degenerated under group shift (Supplementary Results S1). A variant of conformal selection that divides the GBLUP margin by its predictive standard deviation (CS-z) was carried over from the same exploratory work; it was not part of any hypothesis, and its results are reported only in Supplementary Tables S2 and S3.

## Experiments

Each experiment was replicated over random partitions with seeds fixed in advance (100 partitions per dataset–trait in E1 and E2). In E2, partitions that left fewer than 15 calibration lines, 30 training lines or 5 candidates were skipped, so the effective number per unit was lower on the locked data (mean 89 for genetic clusters, 95 for pine families and 48 for rice subpopulations, minimum 39). On the locked data of the development datasets, candidates were the locked lines of the target group only.

*E1, random split.* Lines were split 50% training, 25% calibration and 25% candidates (near-identical genotype pairs, ≥ 99% identical calls, were kept in the same part).

*E2, new genetic group.* The candidates were all lines of one randomly chosen genetic cluster with at least 20 lines, or one rice subpopulation, or four randomly chosen pine families pooled as a "new set of crosses". The remaining groups provided training and calibration lines as described above.

*E3, group-conditional error.* For every eligible group we repeated the E2 partition of the other groups 50 times to estimate the FDR within that specific group. We also evaluated local calibration, in which m ∈ {10, 20} lines of the new group are phenotyped and serve as the only calibration set, which restores exact exchangeability at the cost of phenotyping.

*E4, score models.* E1 and E2 with GBLUP, RKHS and LightGBM on the development datasets (first six traits, 20 partitions instead of the pre-registered 50 because of the cost of inner cross-validation; Supplementary Methods S2).

*E5, genetic value versus phenotype.* Using the real genotypes, we simulated genetic values from 100 random quantitative trait loci or from all markers, added noise for heritability 0.2, 0.5 or 0.8, applied the rules to the simulated phenotypes, and scored FDR both against phenotypes and against genetic values (superior: genetic value above its own top-20% threshold).

*E6, sensitivity.* Number of clusters (5, 10, 20) and calibration fraction (25% versus 40%) on development data.

## Statistical analysis

The unit of analysis was a dataset × trait × grouping combination. Within a unit, the FDR was estimated as the mean FDP across partitions, with a percentile bootstrap confidence interval over partitions; across units, pooled estimates were means with bootstrap intervals over units (2,000 resamples). A rule was declared to control the FDR in a scenario when the pooled FDR was at most α, its upper 95% limit was at most α + 0.02 (Monte-Carlo tolerance), and no more than 5% of units had an interval lying entirely above α. Power comparisons were paired on identical partitions: we averaged the paired difference within each unit and tested the unit-level differences with the Wilcoxon signed-rank test, adjusting p-values by Holm's method over the pre-specified family of comparisons. Two analyses were added after the release and are labelled as such: a two-stage bootstrap that resamples datasets and then units within datasets, to allow for correlation among traits of one dataset, and an exploratory analysis on development data only that relates the FDR within each new group to the group's mean genomic relationship with the remaining lines and to its phenotypic mean relative to them (in phenotypic standard deviations), using Spearman correlations and a linear regression with bootstrap intervals over groups. All analyses used Python (3.13.18), NumPy, SciPy, scikit-learn and LightGBM; run times were measured on a 4-core CPU machine without GPU.
