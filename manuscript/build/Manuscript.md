# Controlling the average false discovery rate does not make genomic selection lists reliable: a pre-registered evaluation under genetic shift

Running title: False discoveries in genomic selection

[Author names — to be completed by the authors]¹*

¹ [Affiliation — to be completed by the authors]

\* Correspondence: [Corresponding author name and e-mail — to be completed by the authors]

Word count (Introduction to Discussion): 7240. Figures: 7. Tables: 4.

## Abstract

**Introduction:** Genomic selection decides which untested lines to advance, but the share of advanced lines that are truly superior is rarely measured, and the error statements available assume that candidates resemble the training population.

**Methods:** On seven public plant datasets (77 traits), with two animal datasets as external checks, we measured the false discovery rate (FDR, the expected share of selected lines whose phenotype does not reach the top 20% of the reference population), the share of cycles in which a list was returned, the error of returned lists and power. Candidates were random lines or a whole new genetic group. Rules were truncation selection, plug-in thresholds, Gaussian intervals, a Bayesian FDR rule and conformal selection under three calibration designs. Choices were fixed on development data and pre-registered; locked lines and datasets were evaluated once, with later analyses labelled post hoc.

**Results:** Truncation selection had an FDR of 0.510 for random candidates and 0.680 for a new group, where even the single best-predicted candidate was not superior in about two of three cases. At a target of 0.2 under new-group shift, the pre-registered relationship-matched split did not control the FDR (0.215, 95% CI 0.203–0.227). Leave-group-out cross-conformal selection, added by amendment before the confirmatory run, kept the pooled FDR at 0.120 (0.104–0.135) but did not robustly meet the pre-registered limit on individual units and had less power than the relationship-matched split, so the amendment hypothesis was rejected. It returned a list in 29% of cycles, and returned lists had an error of 0.439 (0.397–0.479), 0.308 even for random candidates, nearly the same as truncation of the same number of lines. Conformal rules also failed the unit-level limit for random candidates; a post hoc breakdown places these failures in datasets whose candidate cohort was fixed, an explanation that remains to be tested. The Bayesian rule's returned lists were near the target (0.188), but it returned one in 5% of cycles.

**Discussion:** FDR-controlling rules achieve average control mainly by abstaining; within a cycle they choose how many top-ranked lines to advance, not which. Their nominal level describes a long-run selection policy, not the error of the list in hand, and under genetic shift the limiting factor is the ranking accuracy of the prediction model.

## Keywords

genomic selection, false discovery rate, conformal selection, population structure, distribution shift, selection decisions, plant breeding, uncertainty quantification

## Introduction

Genomic selection lets breeders choose which untested lines to advance on the strength of predicted genetic merit, and two decades after Meuwissen et al. (2001) it is routine in plant and animal programmes (Crossa et al., 2017). The prediction step has been studied intensively. Comparisons of linear mixed models, Bayesian regressions, kernels, gradient-boosted trees and deep networks fill a large literature, and curated multi-species collections now exist to benchmark them (Azodi et al., 2019; Montesinos-López et al., 2021; Quesada-Traver et al., 2025; Aguate et al., 2026). The decision step has received far less attention, although it has been framed formally, for example with Bayesian loss functions over candidates (Villar-Hernández et al., 2018). A breeder does not use a correlation coefficient; they use a list of lines to advance, and what matters is how many of those lines are genuinely superior.

Most studies evaluate genomic prediction by the Pearson correlation between predicted and observed values under random k-fold cross-validation (Quesada-Traver et al., 2025). Correlation is a poor guide to the selection decision. Wang and Yan (2026) showed that models with nearly identical correlations share only about 70% of their top 5% candidates, and Blondel et al. (2015) and Montesinos-López et al. (2023, 2025) proposed ranking metrics or tuned thresholds for top-line selection. These diagnostics describe how well a model ranks, but none of them tells the breeder what fraction of an advanced list is likely to be wrong, and none comes with a guarantee. Uncertainty for individual predictions is available from prediction error variances (VanRaden, 2008; Rincent et al., 2012; Rio et al., 2022) and from Bayesian credible intervals (Pérez and de los Campos, 2014; Sun et al., 2026), but these are model-based and their calibration under the conditions of a real breeding cycle is rarely checked. A recent review in this journal identified risk-aware selection under uncertainty as an open need (Montesinos-López et al., 2026).

The conditions of a breeding cycle make this harder. Candidates are often new crosses or introduced material that is less related to the training population than the training lines are to each other. Accuracy falls as relatedness between training and candidate lines falls (Habier et al., 2007, 2010; Clark et al., 2012; Pszczola et al., 2012), prediction across families or heterotic pools can fail (Riedelsheimer et al., 2013; Lehermeier et al., 2014; Alagarasan et al., 2026), and random cross-validation overstates accuracy when populations are structured or when cycles change (Guo et al., 2014; Werner et al., 2020; Michel et al., 2016; Auinger et al., 2016). An error statement derived from randomly held-out lines may therefore not hold for the candidates a breeder actually has.

Conformal inference offers error control that does not depend on the prediction model being correct. Conformal selection (Jin and Candès, 2023) converts any predictor into p-values with a labelled calibration set and applies the Benjamini–Hochberg procedure (Benjamini and Hochberg, 1995) to select units whose unobserved outcome exceeds a threshold, with finite-sample control of the false discovery rate (FDR), the expected proportion of selected units that do not exceed it; the procedure is valid because conformal p-values satisfy the positive dependence condition under which the Benjamini–Hochberg procedure controls the FDR (Bates et al., 2023). The FDR is an average over repeated selections in which a selection that returns no unit counts as error-free. The error of a list that is actually returned, the positive FDR (Storey, 2002, 2003), can be much larger when few units are truly above the threshold, a distinction that matters to a breeder who acts on one list per cycle. It has been applied to compound screening, therapeutic discovery and protein mining (Bai et al., 2025; Boger et al., 2025; Jin et al., 2026), and calibrated prediction intervals have been built for human polygenic scores (Hou et al., 2024; Xu et al., 2025). The guarantee, however, requires calibration and candidate units to be exchangeable. Weighted variants correct for covariate shift when the density ratio between candidate and calibration distributions can be estimated (Tibshirani et al., 2019; Jin and Candès, 2026), a task that is ill-posed when candidates come from a genetic group that the calibration set does not contain. Exchangeability can instead be required only at the level of groups. Mondrian conformal prediction calibrates within each category (Vovk et al., 2005), which in breeding requires phenotyped lines of the new group itself; prediction sets for two-layer hierarchical data treat groups as the exchangeable units (Dunn et al., 2023); conformal e-values for hierarchically grouped data extend this to selection (Lee and Ren, 2025); and cross-conformal prediction (Vovk, 2015) and the jackknife+ (Barber et al., 2021) reuse every labelled unit for both fitting and calibration. None of these has been examined with genomic prediction models, whose shrinkage depends on relatedness. We found no application of conformal selection to breeding candidates, and no study measuring the false discovery proportion of the selection rules breeders use.

This study asks how often genomically selected lines are truly superior, and whether conformal selection can bound that error when candidates come from new genetic groups. Using seven public plant datasets, with a pig and an oyster dataset as external checks, we (i) measure the FDR and power of truncation selection, plug-in thresholds, Gaussian prediction intervals and a Bayesian FDR rule (Figures 2 and 3, Table 2); (ii) evaluate conformal selection with three calibration designs that differ in how the calibration lines relate to the training set, a shared random hold-out, a relationship-matched split and a leave-group-out cross-conformal procedure (Figures 1, 2 and 4A, Tables 2 and 3); (iii) separate the average error from the error of the lists that are actually returned, and compare each rule with truncation of the same number of lines (Figure 7); (iv) quantify the error within individual new groups and the effect of phenotyping a few lines of the group (Figures 4B and 5); and (v) relate the error on phenotypes to the error on genetic values (Figure 6). Design choices were made on development data and tested in a pre-registered evaluation on locked lines and locked datasets. The originally proposed rule failed, a rule added by a pre-release amendment controlled the average error but not robustly the error of individual dataset and trait combinations, and analyses added afterwards showed that the average control is obtained mostly by returning no list.

## Materials and methods

### Data

We used nine curated genomic prediction datasets distributed by EasyGeSe (Quesada-Traver et al., 2025) under a CC-BY-4.0 licence: bread wheat, rice, loblolly pine, barley, common bean, lentil, soybean, pig and eastern oyster. The collection also contains a maize hybrid set, which we excluded before analysis to avoid overlap with a related project (deviation log, Supplementary Methods S2). Marker genotypes were coded 0/1/2, imputed by the providers, and filtered here to minor-allele frequency ≥ 0.05 on the analysed lines. Phenotypes were the adjusted means supplied with each dataset. The original studies describe the material and trials: a panel of European elite wheat cultivars (Gogna et al., 2022), a rice diversity panel (Zhao et al., 2011), a loblolly pine population of full-sib families (Resende et al., 2012), barley genebank accessions (Gonzalez et al., 2021), a common bean MAGIC population (Diaz et al., 2020), a lentil diversity panel (Haile et al., 2020), a soybean diversity panel (Kaler et al., 2017), commercial pig populations (Xie et al., 2021) and four F2 families of eastern oyster (McCarty et al., 2022). A trait was analysed when it had at least ten distinct values and at most 20% missing records, a rule fixed before any analysis that removes binary and few-level scores for which a top-quantile threshold is undefined (79 traits in total; Table 1).

Two kinds of genetic groups defined the shift scenarios. For every dataset we formed genetic clusters by k-means (k = 10, 20 random starts) on the first ten principal components of the marker matrix. Where the original studies released group labels we also used them: full-sib families of the loblolly pine CCLONES population, recovered from the published pedigree (Resende et al., 2012), which assigns the 926 trees to 71 maternal × paternal combinations, 63 of them with at least three trees. The original study describes 61 families; the published pedigree contains no reciprocal crosses, and we could not determine from the released files why it lists more parent pairs, so we used every listed pair as a family (pairs with one or two trees can only be drawn as part of a four-family candidate set). The rice subpopulations (indica, aus, temperate japonica, tropical japonica, aromatic and admixed) were those assigned by Zhao et al. (2011). We kept the admixed accessions as a group of their own because they are a recognisable class of breeding material, lines of mixed ancestry, and a selection rule should be judged on them as well. Clusters, principal components and the genomic relationship matrix use genotypes only, so computing them on all analysed lines does not expose phenotypes.

### Test-set lock and development data

Before fitting any model we divided the data into a development part and a locked confirmation part (Supplementary Methods S1). Development used 80% of the lines of wheat, rice and pine. The remaining 20% of those lines, all lines of barley, common bean, lentil and soybean, and the two non-plant datasets were locked. Every design choice in this paper was made on development data, and every access to locked data was logged automatically (87 log entries, including cache construction). Experiments E1–E3 were evaluated on the locked data once; a first attempt was aborted after six units for a technical reason and its outputs were discarded unread. Experiment E5 was evaluated twice, because a coding error overwrote its heritability labels; the first output could not be analysed and was replaced by a re-run with identical seeds (9 log entries). After an internal pre-submission review, one further run on the locked data re-used the same partitions for the post hoc analyses E7 and E8 described below; no method, threshold or setting was chosen on its output. The two kinds of locked data differ in how independent they are. For the locked 20% of wheat, rice and pine, only the candidates are new: training and calibration lines, traits and groups are those on which the rules were developed. Barley, common bean, lentil and soybean were never used for any decision, and we report them separately where the distinction matters. The study plan, including hypotheses, endpoints, seeds, statistical tests and failure criteria, was committed with a timestamp to the project's version-controlled repository before the release run (the repository, including this history, will be deposited with a DOI on submission), and all later changes are listed with dates in a deviation log (Supplementary Methods S2).

### Breeding decision and error rates

Consider a set of candidate lines with genotypes but no phenotypes. A line is called truly superior if its phenotype exceeds a threshold c, set in each partition to the (1 − q) quantile of the phenotypes of the training lines (q = 0.2 in the primary analysis, so that "superior" means belonging to the top fifth of the reference population). In the new-group scenario the training lines are those of the training groups of the relationship-matched split, and the same threshold is used for every rule in a partition; a sensitivity analysis computed c from all non-candidate lines instead. A selection rule returns a set R of candidates to advance. Its false discovery proportion is the share of advanced lines that are not truly superior, FDP = |{j ∈ R : y_j ≤ c}| / max(|R|, 1), and its false discovery rate (FDR) is the expected FDP over repeated breeding cycles. Power is the share of truly superior candidates that are advanced. Because a cycle in which no line is advanced has FDP = 0, the FDR averages over cycles with and without a list. After the release we therefore also recorded the share of partitions in which a rule returned at least one line and the mean FDP over those partitions, which estimates the positive FDR (Storey, 2003), the expected error of a list that is actually returned. We call it the FDR of returned lists.

### Score models

All rules start from predicted values μ̂(x). The main score model was genomic best linear unbiased prediction (GBLUP) with the VanRaden (2008) relationship matrix and variance components estimated by restricted maximum likelihood using the spectral algorithm of Kang et al. (2008). GBLUP also provides the predictive variance of each candidate, which grows as the candidate becomes less related to the training set. In a secondary experiment we replaced GBLUP by a Gaussian-kernel ridge regression (RKHS; bandwidth and ridge chosen from a 4 × 3 grid by inner three-fold cross-validation) and by LightGBM (six configurations of leaves, learning rate and rounds chosen by inner three-fold cross-validation). Each model was tuned only on its training lines.

### Selection rules

We compared rules that breeders use or that the literature proposes.

*Truncation* advances the top q fraction of candidates by predicted value, the usual implementation of genomic selection. *Plug-in* advances every candidate with μ̂ > c. *One-sided interval* advances a candidate when the lower (1 − α) Gaussian bound of its GBLUP predictive distribution exceeds c. *Bayesian FDR* ranks candidates by the GBLUP posterior probability that y ≤ c and advances the largest top set whose mean posterior null probability is at most α (Müller et al., 2004).

*Conformal selection* (Jin and Candès, 2023) turns predictions into p-values with a labelled calibration set that was not used for training. With the clipped score V_i = M·1{y_i > c} + c − μ̂(x_i) for calibration line i (M large) and V̂_j = c − μ̂(x_j) for candidate j, the conformal p-value is

p_j = (1 + |{i : V_i < V̂_j}|) / (n + 1),

that is, one plus the number of calibration lines that are not superior yet are predicted above candidate j, divided by n + 1. The Benjamini–Hochberg procedure at level α applied to {p_j} controls the FDR in finite samples when calibration and candidate lines are exchangeable (Jin and Candès, 2023). This guarantee concerns the observed phenotype; we examine the genetic value separately.

The rules differ in how the calibration set relates to the candidates (Figure 1). With *shared calibration* (CS-shared), calibration lines are a random subset of the training groups, which is what a random split of historical data gives. With a *relationship-matched split* (RM-CS), the groups other than the candidates' group are divided at random into training groups (70%) and calibration groups (30%), so calibration lines are as unrelated to the training set as the new candidates are; when groups are exchangeable, calibration and candidate scores are then exchangeable in distribution over the random assignment of groups. For comparison, a shared calibration set of the same size was drawn from the training groups and removed from training, so that RM-CS and CS-shared use identical numbers of training and calibration lines.

*Leave-group-out cross-conformal selection* (LGO-CS), added by a dated amendment after the development analysis described in Results, uses all non-candidate lines for both training and calibration. The groups are split into K = min(10, number of groups) folds; model k is fitted without fold k, every line in fold k receives its prediction from model k, and candidate j is compared with calibration line i through the same model:

p_j = (1 + |{i : y_i ≤ c, μ̂_{k(i)}(x_i) > μ̂_{k(i)}(x_j)}|) / (N + 1),

followed by Benjamini–Hochberg at level α. With one fold this reduces to split-conformal selection. Like cross-validation-based prediction intervals (Barber et al., 2021), cross-conformal p-values lack the exact finite-sample guarantee of the split version, so we evaluated validity empirically.

We also evaluated two corrections for covariate shift: weighted conformal selection with the pruning algorithm of Jin and Candès (2026) and plain Benjamini–Hochberg on weighted p-values. Weights were density ratios of a one-dimensional relatedness statistic (the mean of each line's five largest genomic relationships with the training set) estimated by logistic regression and capped at 20. Weights estimated from genotype principal components were tried during development and abandoned because they degenerated under group shift (Supplementary Results S1). A variant of conformal selection that divides the GBLUP margin by its predictive standard deviation (CS-z) was carried over from the same exploratory work; it was not part of any hypothesis, and its results are reported only in Supplementary Tables S2 and S3.

### Experiments

Each experiment was replicated over random partitions with seeds fixed in advance (100 partitions per dataset–trait in E1 and E2). In E2, partitions that left fewer than 15 calibration lines, 30 training lines or 5 candidates were skipped, so the effective number per unit was lower on the locked data (mean 89 for genetic clusters, 95 for pine families and 48 for rice subpopulations, minimum 39). On the locked data of the development datasets, candidates were the locked lines of the target group only.

*E1, random split.* Lines were split 50% training, 25% calibration and 25% candidates (near-identical genotype pairs, ≥ 99% identical calls, were kept in the same part).

*E2, new genetic group.* The candidates were all lines of one randomly chosen genetic cluster with at least 20 lines, or one rice subpopulation, or four randomly chosen pine families pooled as a "new set of crosses". The remaining groups provided training and calibration lines as described above.

*E3, group-conditional error.* Eligible groups were genetic clusters and rice subpopulations with at least 30 lines; for pine, ten candidate sets of four randomly drawn families were formed per trait, because single families are too small. On the locked data, a target was evaluated only if at least 15 of its lines were locked. For every eligible group we repeated the E2 partition of the other groups 50 times to estimate the FDR within that specific group. We also evaluated local calibration, in which m ∈ {10, 20} lines of the new group are phenotyped and serve as the only calibration set (they are drawn from, and removed from, the group's candidates, so the remaining candidates differ from those of the other rules), which restores exact exchangeability at the cost of phenotyping.

*E4, score models.* E1 and E2 with GBLUP, RKHS and LightGBM on the development datasets (first six traits, 20 partitions instead of the pre-registered 50 because of the cost of inner cross-validation; Supplementary Methods S2). After the release, LGO-CS was added for every score model (Amendment 2); for RKHS and LightGBM the hyperparameters were tuned once by the model's inner cross-validation on all non-candidate lines and the K fold models were refitted with these values, so the fold models are not fully independent of the labels of their own calibration fold.

*E5, genetic value versus phenotype.* Using the real genotypes, we simulated genetic values from 100 random quantitative trait loci or from all markers, added noise for heritability 0.2, 0.5 or 0.8, applied the rules to the simulated phenotypes, and scored FDR both against phenotypes and against genetic values (superior: genetic value above its own top-20% threshold).

*E6, sensitivity.* Number of clusters (5, 10, 20) and calibration fraction (25% versus 40%) on development data.

*E7 and E8, post hoc analyses on the locked data.* After the release, one further pre-specified run on the locked data (Amendment 3) re-used exactly the partitions and seeds of E1, E2 and E5. E7 added truncation of fixed fractions of the candidates (1, 2, 5, 10 and 20%) to trace the trade-off between FDR and power, and truncation of exactly as many lines as each α-controlled rule had selected in the same partition, which separates the effect of calibration from that of a smaller list. It also repeated RM-CS and LGO-CS with c computed from all non-candidate lines. E8 added LGO-CS to the semi-synthetic experiment E5.

### Statistical analysis

The unit of analysis was a dataset × trait × grouping combination. Within a unit, the FDR was estimated as the mean FDP across partitions, with a percentile bootstrap confidence interval over partitions; across units, pooled estimates were means with bootstrap intervals over units (2,000 resamples). A rule was declared to control the FDR in a scenario when the pooled FDR was at most α, its upper 95% limit was at most α + 0.02 (Monte-Carlo tolerance), and no more than 5% of units had an interval lying entirely above α. Power comparisons were paired on identical partitions: we averaged the paired difference within each unit and tested the unit-level differences with the Wilcoxon signed-rank test, adjusting p-values by Holm's method over the pre-specified family of comparisons. Pooled estimates use the seven plant datasets, as fixed in the test-set lock; pig and oyster are external checks reported by dataset (the original analysis pooled them, which we corrected; Supplementary Methods S2, Deviation 8). Several analyses were added after the release and are labelled as such: estimates for the locked lines of the development datasets and for the independent locked datasets separately; summaries of E3 at the level of distinct target groups, averaging over traits; the Hodges–Lehmann estimate of each paired difference, which is the location estimate that corresponds to the Wilcoxon test; the stability of the number of units with an interval above α across 20 bootstrap seeds; a two-stage bootstrap that resamples datasets and then units within datasets, to allow for correlation among traits of one dataset, applied to pooled estimates and paired differences; and an exploratory analysis on development data only that relates the FDR within each new group to the group's mean genomic relationship with the remaining lines and to its phenotypic mean relative to them (in phenotypic standard deviations), using Spearman correlations and a linear regression with bootstrap intervals over groups. All analyses used Python 3.13.18 with NumPy 2.5.3, pandas 3.0.5, SciPy 1.18.1, scikit-learn 1.9.1 and LightGBM 4.7.0; run times were measured on a 4-core CPU machine without GPU. The analysis code was written with the assistance of a generative AI tool (see the Generative AI statement). It was checked by unit tests of the data partitions (no overlap between training, calibration and candidate lines), of the selection rules and of determinism, by a quick mode that runs every code path, and by an automated leakage audit; every number in this article is read by a script from the result files.

## Results

Numbers in this section come from the locked data and are pooled over the seven plant datasets unless stated otherwise; pig and oyster are reported as external checks (Table 4). Development results and analyses added after the release are labelled as such. Intervals are 95% bootstrap confidence intervals over dataset × trait (× grouping) units; where stated, intervals from a two-stage bootstrap over datasets and then units are given as well. The pre-registered primary endpoint is the FDR of the main rule in the new-group scenario at α = 0.2 and q = 0.2.

### Truncation advances many lines that are not superior, and under shift a smaller list does not help

Truncation selection of the top 20% of candidates had an FDR of 0.510 (0.470–0.553) when candidates were a random subset of the population (E1, 77 units) and 0.680 (0.661–0.701) when they came from a new genetic group (E2, 124 units; Table 2, Figure 2). About half of a truncation list drawn from familiar material, and two thirds of one drawn from a new group, was not in the top fifth of the reference population. The plug-in rule, which advances every candidate predicted above the threshold, had an FDR of 0.295 (0.255–0.337) in E1 and 0.094 (0.081–0.109) in E2, where GBLUP shrinks the predictions of less related candidates towards the mean so that the rule selected little (power 0.133). Both results agree with the pre-registered hypothesis H1.

Advancing fewer lines lowered the error only when candidates resembled the training population (Figures 7A and 7B; post hoc analysis E7; Supplementary Table S8). Under random splits the FDR of truncation fell from 0.510 for the top 20% to 0.363 for the top 5% and 0.294 for the top 1% (a single line in most partitions), at the cost of power (0.510, 0.177 and 0.049). Under new-group shift it stayed between 0.654 and 0.680 at every fraction: the line predicted best within a new group was not superior in about two of three partitions. Part of this is definitional, because a new group with a low mean contains few lines above a threshold set on the reference population, but it means that no fixed list size is reliable for new material.

### Average FDR control under random splits

With random splits, conformal selection kept the pooled FDR below α at every level (Figure 2A). At α = 0.2 the relationship-matched split rule (RM-CS) had an FDR of 0.117 (0.094–0.143) and leave-group-out cross-conformal selection (LGO-CS) 0.099 (0.069–0.132). Every conformal rule nevertheless failed the pre-registered unit-level part of the validity criterion: 11.7% of units for RM-CS and 14.3% for LGO-CS had an interval entirely above α, against an allowance of 5% (Table 2). A breakdown that was not pre-registered places all these units in the three development datasets, where the release design used the same locked 20% of lines as candidates in every partition (14.3% and 17.5% of 63 fixed-cohort units, against 0.0% and 0.0% of 14 units with re-drawn candidates). The conformal guarantee averages over the draw of candidates as well as calibration lines, so a fixed cohort may legitimately exceed α; we offer this as an explanation to be tested, not as a reason to set the pre-registered verdict aside. The Bayesian FDR rule also exceeded α in 12.7% of fixed-cohort units.

### Under new-group shift, average control depends on the calibration design

The pre-registered main rule, RM-CS, did not control the FDR under new-group shift: its FDR was 0.215 (0.203–0.227) at α = 0.2, 0.132 (0.122–0.143) at α = 0.1 and 0.074 (0.066–0.083) at α = 0.05, above the target at every level (Table 2, Figure 2B). Hypothesis H2 is rejected. The excess was largest for rice subpopulations (0.249 at α = 0.2) and smaller for genetic clusters (0.207) and pine families (0.188), and relatedness weights reduced it without removing it (0.185 and 0.206). On development data the failure had already been visible, and it depended on the number of groups available for calibration: the FDR of RM-CS fell from 0.253 with five genetic clusters to 0.191 with ten and 0.152 with twenty, whereas LGO-CS (0.119, 0.125, 0.106) and shared calibration did not (Figure 4A, Supplementary Table S6). This motivated the amendment that added LGO-CS before the release.

On the locked data LGO-CS kept the pooled FDR below α: 0.120 (0.104–0.135; dataset-level interval 0.099–0.137) at α = 0.2 and 0.047 at α = 0.1. The unit-level part of the criterion was borderline at α = 0.2. With the pre-registered bootstrap, 4.8% of units had an interval entirely above α, but across 20 bootstrap seeds the count ranged from 6 to 7 of 124 units (median 7) against an allowance of 6, and with pig and oyster included it was 5.6% (Supplementary Table S9). We therefore do not regard the criterion as met at α = 0.2; at α = 0.1 it was met (3.2%). The shortfall came from genetic clusters (5.2%) and rice subpopulations (6.7%); pine families met the criterion (Supplementary Table S3). Results varied between datasets (Figure 3, Table 4). On the four plant datasets never used for any decision (Supplementary Table S7), LGO-CS had an FDR of 0.094 (dataset-level interval 0.039–0.126, 14 units from four datasets) and RM-CS 0.194 (0.166–0.229). Shared calibration, the design obtained by holding out random historical lines, met all parts of the criterion (FDR 0.125, 0.114–0.136), although it has no guarantee under shift. Defining the threshold c on all non-candidate lines instead of the training lines changed no verdict (post hoc, Supplementary Table S8; LGO-CS 0.115, RM-CS 0.206 at α = 0.2).

The power of LGO-CS (0.312, 0.274–0.353) was much higher than that of the Bayesian FDR rule (0.036; Hodges–Lehmann estimate of the paired difference 0.268, 0.228–0.304, Holm-adjusted p < 0.001; Table 3) and lower than that of RM-CS (-0.037, -0.059–-0.015, Holm-adjusted p = 0.025; with resampling of datasets the interval for the mean difference was -0.083 to 0.001). The amendment hypothesis H2b, which predicted that LGO-CS would meet the criterion at α = 0.1 and 0.2 and have more power than RM-CS, is therefore rejected in both parts at α = 0.2. Part of the power of RM-CS came from its excess false discoveries.

### Lists that are returned carry much more error than the target

The FDR counts a cycle in which nothing is selected as error-free. The conformal rules returned a list in a minority of partitions, and the lists they did return had error rates far above α (Table 2, Figure 7C; analysis added after the release). Under new-group shift at α = 0.2, LGO-CS returned a list in 29% of partitions, and the mean false discovery proportion of those lists was 0.439 (0.397–0.479); for shared calibration the figures were 25% and 0.516, and for RM-CS 37% and 0.586. The same held under random splits, where exchangeability holds: the returned lists of LGO-CS had an error of 0.308 (0.246–0.377) and those of RM-CS 0.409, and on the independent locked datasets 0.409 under shift. The lists were short (median 4.5 lines for LGO-CS under shift). The Bayesian FDR rule returned a list in only 5% of partitions under shift, but those lists had an error of 0.188 (0.130–0.257), close to the target.

Which lines a rule chose mattered little; how many it chose mattered a great deal. With the GBLUP score, the split conformal p-value of a candidate depends on the candidate only through its predicted value, so RM-CS and shared calibration always select the top-ranked candidates and differ from truncation only in the number selected. Truncating exactly as many lines as a rule had selected in the same partition reproduced their error exactly, and nearly reproduced that of the Bayesian FDR rule (0.188 against 0.189 for returned lists) and of LGO-CS, whose fold-specific models can re-rank candidates: the error of its returned lists was lower than that of size-matched truncation by -0.030 under shift (dataset-level interval -0.061 to -0.010) and by -0.015 under random splits (-0.041 to 0.023). The α-controlled rules therefore reach their average error mainly by deciding whether to select at all, and when to select a few top-ranked lines, not by finding lines that truncation would miss (Figures 7A and 7B).

### Error within a particular new group

Average control over groups does not carry over to individual groups (Figure 5, Supplementary Table S4). E3 evaluated 50 distinct target groups, each with several traits (346 group × trait evaluations). Averaged over traits, the FDR of LGO-CS exceeded α = 0.2 in 20% of groups, that of shared calibration in 12% and that of RM-CS in 42%. LGO-CS never selected a line in 58% of evaluations; among the 145 evaluations in which it did, the group-level FDR exceeded α in 48% and the error of returned lists in 70%. An exploratory analysis of the development data indicates which groups are affected (Figure 4B; 698 group × trait evaluations). The group-level FDR of every conformal rule increased with the phenotypic mean of the new group relative to the remaining lines (Spearman ρ = 0.50 for LGO-CS); the mean group-level FDR of LGO-CS was 0.030, 0.081 and 0.197 in the lower, middle and upper thirds of the shift. Relatedness to the remaining lines had almost no marginal association (ρ = -0.02), and in a regression on both quantities its coefficient (0.027 per standard deviation, -0.003–0.055, against 0.067, 0.049–0.087, for the shift) was small and its interval included zero. The intervals come from a bootstrap over the 194 distinct groups, each of which enters once per trait; the Spearman correlations treat the evaluations as independent and are descriptive only. The mean shift is not observable before phenotyping, so the analysis explains failures rather than predicting them.

Calibrating on m phenotyped lines of the new group alone restores exact exchangeability. With m = 10 the group-level FDR exceeded α in 0% of evaluations and with m = 20 in 2%, at mean powers of 0.084 and 0.109, against 0.228 for LGO-CS on the same group × trait evaluations; the comparison is matched on group and trait but not on candidate lines, because local calibration removes m lines from the candidates. Much of this control is again obtained by abstaining. With m calibration lines the smallest conformal p-value is 1/(m + 1), so with m = 10 no candidate can be selected at α = 0.1 unless nearly all candidates are, and lists were returned in only 9% of partitions at α = 0.2.

### Score model

{{e4.text}}

### Phenotype versus genetic value

The conformal guarantee refers to the observed phenotype, whereas a breeder wants lines with superior genetic value. In semi-synthetic data built on the real genotypes (E5, extended with LGO-CS in E8 after the release), the FDR measured against genetic values was lower than that measured against phenotypes in every setting. Under random splits, LGO-CS at α = 0.2 had genetic FDRs of 0.010 to 0.077 and phenotypic FDRs of 0.037 to 0.134 across heritabilities and architectures; under new-group shift the ranges were 0.078 to 0.137 and 0.117 to 0.170 (Supplementary Table S5). RM-CS, as on the real traits, was close to or above α under shift on the phenotype scale (0.199–0.228, above α in five of six settings) and on the genetic scale ranged over 0.170–0.205, exceeding α in one setting (Figure 6B). A phenotype-level bound is therefore conservative for genetic merit when the calibration design controls the phenotypic FDR, but it does not compensate for a design that does not.

### Computation

All rules are inexpensive once the score model is fitted. A full replicate of E1 or E2, comprising model fitting, all rules and all α and q levels, took a median of 0.02 s on a 4-core CPU (maximum 0.4 s). LGO-CS requires K = 10 GBLUP fits instead of one, which is negligible at these population sizes.

## Discussion

Genomic selection lists contain many lines that are not truly superior, and the rules that control the false discovery rate do so mainly by advancing nothing in most cycles. Truncation of the top fifth advanced lists of which about half (0.510) were not superior when candidates resembled the training population and about two thirds (0.680) when they came from a new genetic group. Conformal selection with an appropriate calibration design kept the average error at the target, as theory predicts under exchangeability and as leave-group-out cross-conformal calibration achieved empirically under shift, but the lists it returned had error rates of 0.308 under random splits and 0.439 under shift for a target of 0.2, and they were almost exactly as accurate as truncation of the same number of top-ranked lines. The pre-registered split rule did not control the FDR under shift, and the rule added by amendment met the pooled part of the criterion but not, robustly, its unit-level part.

### Average control and the error of a returned list

The gap between the FDR and the error of a returned list is not a defect of conformal selection; it follows from what the FDR measures. The Benjamini–Hochberg procedure bounds the expected false discovery proportion over repetitions, and a repetition that selects nothing contributes zero. When candidate sets are small and few candidates are truly superior, which is common in breeding, the procedure abstains often and the positive FDR, the expected error given that something was selected, approaches FDR / P(list returned) (Storey, 2003): here 0.120 / 29% for LGO-CS under shift. A breeding programme that uses such a rule every cycle would indeed see about α of its advanced lines fail over many cycles, counting the cycles in which nothing was advanced. A breeder who receives a list in a given cycle cannot use α as the error of that list. Reporting "the FDR level at which the list was produced", as we had intended to recommend, would mislead.

The matched comparison shows where the value of calibration lies. With a GBLUP score, split conformal selection is a data-dependent choice of how many top-ranked candidates to advance, including the choice of none; it does not change which lines are ranked first. Its contribution is therefore a stopping rule for the list, and the stopping rule is calibrated only on average. Cross-conformal calibration re-ranked candidates slightly through its fold-specific models and gave returned lists with a few percentage points less error than size-matched truncation; the Bayesian FDR rule gave the most reliable returned lists (0.188 under shift), but only because it returned a list in 5% of partitions. No rule we examined made a list of new-group candidates both frequent and reliable, and truncation showed that the best-predicted line of a new group was usually not in the top fifth of the reference population. The limiting factor under shift is the ranking ability of the score model on unrelated material, which is consistent with the loss of accuracy with decreasing relatedness reported since Habier et al. (2007) and with the failure of across-family prediction (Riedelsheimer et al., 2013; Lehermeier et al., 2014).

### Why the calibration design matters for average control

Conformal selection is exact when calibration and candidate lines are exchangeable (Jin and Candès, 2023), and under random splits with re-drawn candidates no conformal unit exceeded α. A new genetic group breaks exchangeability: its lines are less related to the training set, so their predictions are shrunk more (Habier et al., 2007; Clark et al., 2012; Pszczola et al., 2012), and the group has its own mean, which the model captures only in part. Holding out whole groups for calibration makes calibration lines as unrelated to the training set as the candidates, but the calibration set then contains too few groups for their group effects to average out; on development data the FDR of this design fell from 0.253 to 0.152 as the number of genetic clusters rose from five to twenty. Cross-conformal calibration uses every non-candidate group once and removes that dependence, which is the same idea as cross-conformal prediction (Vovk, 2015) and the jackknife+ (Barber et al., 2021) applied with groups as the exchangeable units, as in prediction sets for hierarchical data (Dunn et al., 2023). Like those methods it loses the exact finite-sample guarantee, and the borderline unit-level result at α = 0.2 shows that the loss is not negligible here. Calibrating on random lines of the training groups also controlled the average FDR, without any guarantee under shift; we attribute this to GBLUP shrinking weakly related candidates more than related calibration lines, and {{e4.cs_shared_sentence}}

### Marginal versus group-level error

A breeder evaluating one new set of crosses experiences their own group, not the average over groups. Within individual groups LGO-CS exceeded the target in 20% of groups, and in about half of the evaluations in which it selected anything. The exploratory analysis points to groups whose phenotypic mean lies above that of the reference lines, the promising new populations a breeder most wants to exploit. Mondrian and hierarchical conformal methods give group-level guarantees but require labelled lines of the group in question (Vovk et al., 2005; Dunn et al., 2023; Lee and Ren, 2025). Our local-calibration experiment shows the cost in breeding terms: with 10 or 20 phenotyped lines of the new group the per-group FDR was controlled, but lists were rarely returned, partly because the smallest attainable p-value with m calibration lines is 1/(m + 1). Designs that combine a few local phenotypes with the historical calibration lines, for example by estimating the new group's offset from the local lines, may close part of this gap; our early development experiments with such offsets did not restore group-level validity (Supplementary Results S1), so we leave them as an open problem.

### Comparison with model-based uncertainty

The Bayesian FDR rule and the one-sided interval behaved like conformal selection under random splits but became extremely conservative under shift, because the GBLUP predictive variance of a weakly related candidate is large. This difference in conditional behaviour is expected from their construction: the Bayesian rule bounds the posterior expected false discovery proportion of the list actually returned, a statement about the list in hand that holds if the model is correct, whereas conformal selection bounds an expectation over cycles without assuming a model. Their returned lists were the most reliable of all rules, which makes them attractive when advancing an inferior line is costly and advancing nothing is acceptable. Conformal selection is preferable when the average error over cycles is the quantity of interest, as in early-generation screening where many cycles are run and individual mistakes are cheap. A breeder who must advance a fixed number of lines gains nothing from either rule over truncation, because both rank candidates essentially by their predicted value; what they can gain is an honest estimate of the error of that list, which our results suggest is often well above the nominal level.

### Phenotype, genetic value and heritability

The conformal guarantee concerns phenotypes, whereas breeding value is the target. In the semi-synthetic experiment the FDR on genetic values was lower than that on phenotypes in every setting, for LGO-CS as well as for the split rule, so a phenotype-level bound is conservative for genetic merit when the calibration design controls the phenotypic error. It is not a remedy for invalid calibration: under shift the split rule was close to or above the target on the phenotype scale in every setting (0.199–0.228) and exceeded it on the genetic scale in one of six settings.

### Limitations

Several limitations bound these conclusions. First, LGO-CS was added by an amendment after development results showed the failure of the split rule; it was fixed before the release but is not the rule we set out to test, it has no finite-sample guarantee, and at α = 0.2 its unit-level verdict depended on bootstrap noise and on whether the two animal datasets were pooled. Second, the analyses of returned lists, of fixed and matched list sizes, of the threshold definition and of LGO-CS in the semi-synthetic and score-model experiments were added after the release in response to an internal pre-submission review; they used the pre-registered partitions and seeds and changed no pre-registered verdict, but they are post hoc. Third, superiority was defined on observed phenotypes relative to the training lines; relative to the candidates' own distribution the truncation error would be smaller by construction. Fourth, most new-group units came from the locked lines of the development datasets, where only the candidates are new, and the four independent plant datasets contributed 14 units, two of them with only two traits; their results agreed with the pooled ones, with wide intervals. We did not add further public datasets after seeing the results, because any dataset chosen now would be chosen with knowledge of the outcome; an independent test on data from an operating breeding programme, planned before it is opened, is the natural next step. Fifth, groups other than rice subpopulations and pine families were k-means clusters, which approximate rather than record breeding history, and temporal validation across breeding cycles was not possible with these data. Sixth, the score-model comparison was run on development data only and with 20 rather than the pre-registered 50 partitions. Finally, the mechanism analysis of group-level failures is exploratory, used development data only, and its correlations treat group × trait evaluations as independent.

### Conclusion

Truncation selection gives no control over how many advanced lines are truly superior, and under genetic shift no list size does. Conformal selection with a calibration design suited to the shift controls the false discovery rate averaged over breeding cycles, largely by advancing nothing when the evidence is weak, but the lists it does return are about as error-prone as truncation lists of the same size and carry error rates well above the nominal level. Breeders should treat the nominal FDR of such rules as a long-run property of a selection policy, not as the error of the list in hand, and should expect the best-predicted lines of a genuinely new population to be wrong more often than right.

## Data availability statement

All genotype and phenotype data analysed in this study are publicly available from the EasyGeSe collection (Quesada-Traver et al., 2025), Zenodo record 15348871 (https://zenodo.org/records/15348871), under a CC-BY-4.0 licence; the original data sources are cited in Materials and Methods. Rice subpopulation labels were taken from Zhao et al. (2011) and pine family labels from the pedigree of Resende et al. (2012). The code, the pre-registered study plan with its dated deviation log, the split identifiers, the locked-data access log and all result files from which the numbers, tables and figures of this article were generated are available at [REPOSITORY URL AND ARCHIVED DOI — to be completed by the authors before submission].

## Ethics statement

This study used only previously published, publicly available genotype and phenotype data of plants, pigs and oysters. No new data were collected from humans or animals, and no ethics approval was required.

## Author contributions

[To be completed by the authors using the CRediT taxonomy: conceptualization, data curation, formal analysis, investigation, methodology, software, validation, visualization, writing – original draft, writing – review and editing.]

## Funding

[To be completed by the authors. If none: "The author(s) declare that no financial support was received for the research and/or publication of this article."]

## Conflict of interest

The authors declare that the research was conducted in the absence of any commercial or financial relationships that could be construed as a potential conflict of interest.

## Generative AI statement

The author(s) declare that generative AI was used in the creation of this manuscript. Claude Code (Anthropic; model and version: [to be completed by the authors]) was used to search and screen the literature, write and run the analysis code, generate the tables and figures from the result files, draft and revise the text, and carry out internal pre-submission assessments and simulated peer reviews of the draft; several post hoc analyses and two corrections to the analysis code listed in the deviation log (Supplementary Methods S2) were prompted by these assessments. Every number in the article is read by a script from machine-generated result files, and every reference was checked against Crossref or arXiv metadata. The authors reviewed and edited all content, verified the analyses, citations and conclusions, and take full responsibility for the article.

## Acknowledgements

We thank the authors of the original studies and of the EasyGeSe collection for making their data publicly available. Generative AI use is described in the Generative AI statement.

## Supplementary material

The Supplementary Material for this article (Supplementary Methods S1–S2, Supplementary Results S1 and Supplementary Tables S1–S9) is provided as a separate file.

## References

Aguate, F., Watson, M., Neelam, H., Deng, Y., Dekkers, J., Steibel, J. P., Cheng, H., de los Campos, G. (2026). G2P datasets: a hub for genomic datasets for predictive modeling in plants and animals. *G3: Genes, Genomes, Genetics* 16, jkag001. doi: 10.1093/g3journal/jkag001

Alagarasan, G., Jighly, A., Garg, V., Akinlade, O., Dillon, N., Ali, A., Wang, P., Cazzonelli, C. I., Mural, R. V., Jarquin, D., et al. (2026). Evolutionary structure constrains genomic prediction accuracy more than model complexity in mango (Mangifera indica L.). *G3: Genes, Genomes, Genetics* 16, jkag124. doi: 10.1093/g3journal/jkag124

Auinger, H. J., Schönleben, M., Lehermeier, C., Schmidt, M., Korzun, V., Geiger, H. H., Piepho, H. P., Gordillo, A., Wilde, P., Bauer, E., et al. (2016). Model training across multiple breeding cycles significantly improves genomic prediction accuracy in rye (Secale cereale L.). *Theoretical and Applied Genetics* 129, 2043-2053. doi: 10.1007/s00122-016-2756-5

Azodi, C. B., Bolger, E., McCarren, A., Roantree, M., de los Campos, G., Shiu, S. H. (2019). Benchmarking Parametric and Machine Learning Models for Genomic Prediction of Complex Traits. *G3: Genes, Genomes, Genetics* 9, 3691-3702. doi: 10.1534/g3.119.400498

Bai, T., Tang, P., Xu, Y., Svetnik, V., Yang, B., Khalili, A., Yu, X., Yang, A. Y. (2025). Conformal Selection for Efficient and Accurate Compound Screening in Drug Discovery. *Journal of Chemical Information and Modeling* 65, 13070-13085. doi: 10.1021/acs.jcim.5c01633

Barber, R. F., Candès, E. J., Ramdas, A., Tibshirani, R. J. (2021). Predictive inference with the jackknife+. *The Annals of Statistics* 49, 486-507. doi: 10.1214/20-AOS1965

Bates, S., Candès, E. J., Lei, L., Romano, Y., Sesia, M. (2023). Testing for outliers with conformal p-values. *The Annals of Statistics* 51, 149-178. doi: 10.1214/22-AOS2244

Benjamini, Y., Hochberg, Y. (1995). Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. *Journal of the Royal Statistical Society Series B: Statistical Methodology* 57, 289-300. doi: 10.1111/j.2517-6161.1995.tb02031.x

Blondel, M., Onogi, A., Iwata, H., Ueda, N. (2015). A Ranking Approach to Genomic Selection. *PLOS ONE* 10, e0128570. doi: 10.1371/journal.pone.0128570

Boger, R. S., Chithrananda, S., Angelopoulos, A. N., Yoon, P. H., Jordan, M. I., Doudna, J. A. (2025). Functional protein mining with conformal guarantees. *Nature Communications* 16, 85. doi: 10.1038/s41467-024-55676-y

Clark, S. A., Hickey, J. M., Daetwyler, H. D., van der Werf, J. H. (2012). The importance of information on relatives for the prediction of genomic breeding values and the implications for the makeup of reference data sets in livestock breeding schemes. *Genetics Selection Evolution* 44, 4. doi: 10.1186/1297-9686-44-4

Crossa, J., Pérez-Rodríguez, P., Cuevas, J., Montesinos-López, O., Jarquín, D., de los Campos, G., Burgueño, J., González-Camacho, J. M., Pérez-Elizalde, S., Beyene, Y., et al. (2017). Genomic Selection in Plant Breeding: Methods, Models, and Perspectives. *Trends in Plant Science* 22, 961-975. doi: 10.1016/j.tplants.2017.08.011

Diaz, S., Ariza-Suarez, D., Izquierdo, P., Lobaton, J. D., de la Hoz, J. F., Acevedo, F., Duitama, J., Guerrero, A. F., Cajiao, C., Mayor, V., et al. (2020). Genetic mapping for agronomic traits in a MAGIC population of common bean (Phaseolus vulgaris L.) under drought conditions. *BMC Genomics* 21, 799. doi: 10.1186/s12864-020-07213-6

Dunn, R., Wasserman, L., Ramdas, A. (2023). Distribution-Free Prediction Sets for Two-Layer Hierarchical Models. *Journal of the American Statistical Association* 118, 2491-2502. doi: 10.1080/01621459.2022.2060112

Gogna, A., Schulthess, A. W., Röder, M. S., Ganal, M. W., Reif, J. C. (2022). Gabi wheat a panel of European elite lines as central stock for wheat genetic research. *Scientific Data* 9, 538. doi: 10.1038/s41597-022-01651-5

Gonzalez, M. Y., Zhao, Y., Jiang, Y., Stein, N., Habekuss, A., Reif, J. C., Schulthess, A. W. (2021). Genomic prediction models trained with historical records enable populating the German ex situ genebank bio-digital resource center of barley (Hordeum sp.) with information on resistances to soilborne barley mosaic viruses. *Theoretical and Applied Genetics* 134, 2181-2196. doi: 10.1007/s00122-021-03815-0

Guo, Z., Tucker, D. M., Basten, C. J., Gandhi, H., Ersoz, E., Guo, B., Xu, Z., Wang, D., Gay, G. (2014). The impact of population structure on genomic prediction in stratified populations. *Theoretical and Applied Genetics* 127, 749-762. doi: 10.1007/s00122-013-2255-x

Habier, D., Fernando, R. L., Dekkers, J. C. M. (2007). The Impact of Genetic Relationship Information on Genome-Assisted Breeding Values. *Genetics* 177, 2389-2397. doi: 10.1534/genetics.107.081190

Habier, D., Tetens, J., Seefried, F. R., Lichtner, P., Thaller, G. (2010). The impact of genetic relationship information on genomic breeding values in German Holstein cattle. *Genetics Selection Evolution* 42, 5. doi: 10.1186/1297-9686-42-5

Haile, T. A., Heidecker, T., Wright, D., Neupane, S., Ramsay, L., Vandenberg, A., Bett, K. E. (2020). Genomic selection for lentil breeding: Empirical evidence. *The Plant Genome* 13, e20002. doi: 10.1002/tpg2.20002

Hou, K., Xu, Z., Ding, Y., Mandla, R., Shi, Z., Boulier, K., Harpak, A., Pasaniuc, B. (2024). Calibrated prediction intervals for polygenic scores across diverse contexts. *Nature Genetics* 56, 1386-1396. doi: 10.1038/s41588-024-01792-w

Jin, Y., Candès, E. J. (2026). Model-free selective inference under covariate shift via weighted conformal p-values. *Biometrika* 113, asaf066. doi: 10.1093/biomet/asaf066

Jin, Y., Candès, E. J. (2023). Selection by Prediction with Conformal p-values. *Journal of Machine Learning Research* 24, 1-41. arXiv:2210.01408

Jin, Y., Huang, K., Diamant, N., Buchholz, K. R., Rutherford, S. T., Skelton, N., Biancalani, T., Scalia, G., Leskovec, J., Candès, E. J. (2026). TxConformal: Controlling False Discoveries in AI-Driven Therapeutic Discovery. *openRxiv*. doi: 10.64898/2026.04.27.721076 [Preprint]

Kaler, A. S., Ray, J. D., Schapaugh, W. T., King, C. A., Purcell, L. C. (2017). Genome-wide association mapping of canopy wilting in diverse soybean genotypes. *Theoretical and Applied Genetics* 130, 2203-2217. doi: 10.1007/s00122-017-2951-z

Kang, H. M., Zaitlen, N. A., Wade, C. M., Kirby, A., Heckerman, D., Daly, M. J., Eskin, E. (2008). Efficient Control of Population Structure in Model Organism Association Mapping. *Genetics* 178, 1709-1723. doi: 10.1534/genetics.107.080101

Lee, Y., Ren, Z. (2025). Selection from Hierarchical Data with Conformal e-values. *arXiv preprint (stat.ME)*. arXiv:2501.02514 [Preprint]

Lehermeier, C., Krämer, N., Bauer, E., Bauland, C., Camisan, C., Campo, L., Flament, P., Melchinger, A. E., Menz, M., Meyer, N., et al. (2014). Usefulness of Multiparental Populations of Maize (Zea mays L.) for Genome-Based Prediction. *Genetics* 198, 3-16. doi: 10.1534/genetics.114.161943

McCarty, A. J., Allen, S. K., Plough, L. V. (2022). Genome-wide analysis of acute low salinity tolerance in the eastern oyster Crassostrea virginica and potential of genomic selection for trait improvement. *G3: Genes, Genomes, Genetics* 12, jkab368. doi: 10.1093/g3journal/jkab368

Meuwissen, T. H. E., Hayes, B. J., Goddard, M. E. (2001). Prediction of Total Genetic Value Using Genome-Wide Dense Marker Maps. *Genetics* 157, 1819-1829. doi: 10.1093/genetics/157.4.1819

Michel, S., Ametz, C., Gungor, H., Epure, D., Grausgruber, H., Löschenberger, F., Buerstmayr, H. (2016). Genomic selection across multiple breeding cycles in applied bread wheat breeding. *Theoretical and Applied Genetics* 129, 1179-1189. doi: 10.1007/s00122-016-2694-2

Montesinos-López, O. A., Crossa, J., Karaikal, S. K., Ornella, L., Martínez-Regalado, J. A., Murillo-Ávalos, C. L., Montesinos-López, A., Delgado-Enciso, I., de la Rosa Santa-María, R., Gamas-Alpuche, E., et al. (2026). Statistics and data science unlock the predictive power of quantitative genetics. *Frontiers in Plant Science* 17, 1870471. doi: 10.3389/fpls.2026.1870471

Montesinos-López, O. A., Kismiantini, Alemu, A., Montesinos-López, A., Montesinos-López, J. C., Crossa, J. (2025). Balancing Sensitivity and Specificity Enhances Top and Bottom Ranking in Genomic Prediction of Cultivars. *Plants* 14, 308. doi: 10.3390/plants14030308

Montesinos-López, O. A., Kismiantini, Montesinos-López, A. (2023). Two simple methods to improve the accuracy of the genomic selection methodology. *BMC Genomics* 24, 220. doi: 10.1186/s12864-023-09294-5

Montesinos-López, O. A., Montesinos-López, A., Pérez-Rodríguez, P., Barrón-López, J. A., Martini, J. W. R., Fajardo-Flores, S. B., Gaytan-Lugo, L. S., Santana-Mancilla, P. C., Crossa, J. (2021). A review of deep learning applications for genomic selection. *BMC Genomics* 22, 19. doi: 10.1186/s12864-020-07319-x

Müller, P., Parmigiani, G., Robert, C., Rousseau, J. (2004). Optimal Sample Size for Multiple Testing. *Journal of the American Statistical Association* 99, 990-1001. doi: 10.1198/016214504000001646

Pérez, P., de los Campos, G. (2014). Genome-Wide Regression and Prediction with the BGLR Statistical Package. *Genetics* 198, 483-495. doi: 10.1534/genetics.114.164442

Pszczola, M., Strabel, T., Mulder, H. A., Calus, M. P. L. (2012). Reliability of direct genomic values for animals with different relationships within and to the reference population. *Journal of Dairy Science* 95, 389-400. doi: 10.3168/jds.2011-4338

Quesada-Traver, C., Ariza-Suarez, D., Studer, B., Yates, S. (2025). EasyGeSe – a resource for benchmarking genomic prediction methods. *BMC Genomics* 26, 953. doi: 10.1186/s12864-025-12129-0

Resende, M. F. R., Muñoz, P., Resende, M. D. V., Garrick, D. J., Fernando, R. L., Davis, J. M., Jokela, E. J., Martin, T. A., Peter, G. F., Kirst, M. (2012). Accuracy of Genomic Selection Methods in a Standard Data Set of Loblolly Pine (Pinus taeda L.). *Genetics* 190, 1503-1510. doi: 10.1534/genetics.111.137026

Riedelsheimer, C., Endelman, J. B., Stange, M., Sorrells, M. E., Jannink, J. L., Melchinger, A. E. (2013). Genomic Predictability of Interconnected Biparental Maize Populations. *Genetics* 194, 493-503. doi: 10.1534/genetics.113.150227

Rincent, R., Laloë, D., Nicolas, S., Altmann, T., Brunel, D., Revilla, P., Rodríguez, V. M., Moreno-Gonzalez, J., Melchinger, A., Bauer, E., et al. (2012). Maximizing the Reliability of Genomic Selection by Optimizing the Calibration Set of Reference Individuals: Comparison of Methods in Two Diverse Groups of Maize Inbreds (Zea mays L.). *Genetics* 192, 715-728. doi: 10.1534/genetics.112.141473

Rio, S., Akdemir, D., Carvalho, T., Sánchez, J. I. Y. (2022). Assessment of genomic prediction reliability and optimization of experimental designs in multi-environment trials. *Theoretical and Applied Genetics* 135, 405-419. doi: 10.1007/s00122-021-03972-2

Storey, J. D. (2002). A Direct Approach to False Discovery Rates. *Journal of the Royal Statistical Society Series B: Statistical Methodology* 64, 479-498. doi: 10.1111/1467-9868.00346

Storey, J. D. (2003). The positive false discovery rate: a Bayesian interpretation and the q-value. *The Annals of Statistics* 31, 2013-2035. doi: 10.1214/aos/1074290335

Sun, J., Zhang, X., You, X., Montesinos-López, O. A., Montesinos-López, A., Crossa, J., Sorrells, M. E. (2026). Bayesian neural networks for genomic prediction: uncertainty quantification and SNP interpretation with SHAP and GWAS. *Theoretical and Applied Genetics* 139, 29. doi: 10.1007/s00122-025-05127-z

Tibshirani, R. J., Barber, R. F., Candes, E. J., Ramdas, A. (2019). Conformal Prediction Under Covariate Shift. *Advances in Neural Information Processing Systems* 32. arXiv:1904.06019

VanRaden, P. M. (2008). Efficient Methods to Compute Genomic Predictions. *Journal of Dairy Science* 91, 4414-4423. doi: 10.3168/jds.2007-0980

Villar-Hernández, B. D. J., Pérez-Elizalde, S., Crossa, J., Pérez-Rodríguez, P., Toledo, F. H., Burgueño, J. (2018). A Bayesian Decision Theory Approach for Genomic Selection. *G3: Genes, Genomes, Genetics* 8, 3019-3037. doi: 10.1534/g3.118.200430

Vovk, V. (2015). Cross-conformal predictors. *Annals of Mathematics and Artificial Intelligence* 74, 9-28. doi: 10.1007/s10472-013-9368-4

Vovk, V., Gammerman, A., Shafer, G. (2005). Algorithmic Learning in a Random World. *Springer*. doi: 10.1007/b106715

Wang, X., Yan, J. (2026). Selection-aware metrics provide complementary decision-level information in plant genomic prediction. *Frontiers in Plant Science* 17, 1951182. doi: 10.3389/fpls.2026.1951182

Werner, C. R., Gaynor, R. C., Gorjanc, G., Hickey, J. M., Kox, T., Abbadi, A., Leckband, G., Snowdon, R. J., Stahl, A. (2020). How Population Structure Impacts Genomic Selection Accuracy in Cross-Validation: Implications for Practical Breeding. *Frontiers in Plant Science* 11, 592977. doi: 10.3389/fpls.2020.592977

Xie, L., Qin, J., Rao, L., Tang, X., Cui, D., Chen, L., Xu, W., Xiao, S., Zhang, Z., Huang, L. (2021). Accurate prediction and genome‐wide association analysis of digital intramuscular fat content in longissimus muscle of pigs. *Animal Genetics* 52, 633-644. doi: 10.1111/age.13121

Xu, C., Ganesh, S. K., Zhou, X. (2025). Statistical construction of calibrated prediction intervals for polygenic score-based phenotype prediction. *Nature Genetics* 57, 2891-2900. doi: 10.1038/s41588-025-02360-6

Zhao, K., Tung, C. W., Eizenga, G. C., Wright, M. H., Ali, M. L., Price, A. H., Norton, G. J., Islam, M. R., Reynolds, A., Mezey, J., et al. (2011). Genome-wide association mapping reveals a rich genetic architecture of complex traits in Oryza sativa. *Nature Communications* 2, 467. doi: 10.1038/ncomms1467

## Figure captions

**Figure 1.** Calibration designs for conformal selection when candidates come from a new genetic group. Each column is a genetic group (G1–G6) of phenotyped historical lines; "new" is the group whose lines are candidates. **(A)** Shared calibration (CS-shared): calibration lines are a random subset of lines from the training groups; G5 and G6 are left out so that the training set has the same size as in (B). **(B)** Relationship-matched split (RM-CS): whole groups are held out for calibration, so calibration lines are as unrelated to the training set as the candidates are. **(C)** Leave-group-out cross-conformal selection (LGO-CS): groups are divided into K folds; each fold is predicted by a model fitted without it and serves as calibration for that model, so every phenotyped line is used for both training and calibration. The schematic shows one of the K folds.

**Figure 2.** Realised false discovery rate (FDR) against the target level α for random candidates **(A)** and for candidates from a new genetic group **(B)**, locked data of the seven plant datasets, superiority defined as the top 20% of the training lines (q = 0.2). Points are means over dataset × trait × grouping units; error bars are 95% bootstrap confidence intervals over units (2,000 resamples). Panel B pools the three groupings (genetic clusters, rice subpopulations, pine families). The dashed line marks FDR = α; a rule controls the FDR where its points lie on or below the line. Truncation selection of the top 20% of candidates and the plug-in rule do not depend on α; the FDR of truncation is printed because it lies outside the plotted range.

**Figure 3.** FDR **(A)** and power **(B)** by dataset in the new-genetic-group scenario at α = 0.2 and q = 0.2, locked data. Power is the share of truly superior candidates that were selected. Bars are means over the trait × grouping units of a dataset; error bars are 95% bootstrap confidence intervals over those units (absent where a dataset has one unit). The dashed line in (A) marks α. Wheat, rice and loblolly pine contribute their locked 20% of lines; barley, common bean, lentil and soybean are locked plant datasets never used for any decision; pig and oyster (asterisks) are external non-plant checks that are not part of the pooled estimates.

**Figure 4.** Development data. **(A)** Pre-registered sensitivity analysis (E6): FDR of the conformal rules in the new-group scenario against the number of k-means genetic clusters used to define groups (5, 10, 20), α = 0.2; means over units with 95% bootstrap confidence intervals over units. **(B)** Exploratory analysis added after the release (not pre-registered): FDR within a single new group against that group's phenotypic mean relative to the remaining lines (in phenotypic standard deviations). Groups are binned into terciles of this shift; points are the mean group-level FDR within a tercile, plotted at the tercile's median shift, with 95% bootstrap confidence intervals over distinct groups (each group enters once per trait). The dashed lines mark α.

**Figure 5.** Error and power within individual new genetic groups (experiment E3), locked data of the seven plant datasets, α = 0.2, q = 0.2. Each box summarises the group-level FDR **(A)** or power **(B)** over group × trait evaluations; one value is the mean over 50 partitions of the remaining groups, and a partition without a selected line counts as FDP = 0. Boxes show the median and interquartile range, whiskers extend to 1.5 times the interquartile range and dots are individual group × trait evaluations beyond the whiskers; the same group contributes one evaluation per trait. "Local m = 10" and "Local m = 20" calibrate RM-CS on m randomly chosen phenotyped lines of the target group itself, with the remaining lines of that group as candidates; this restores exchangeability between calibration and candidates. The dashed line in (A) marks α.

**Figure 6.** FDR on observed phenotypes and on simulated genetic values (experiment E5, semi-synthetic, locked data). Real marker genotypes were combined with simulated genetic values from 100 random quantitative trait loci (circles) or from all markers (squares) and environmental noise giving heritability h² = 0.2, 0.5 or 0.8. RM-CS was applied at α = 0.2 (seven plant datasets) to random candidates **(A)** and to candidates from a new genetic group **(B)**. "Truth = phenotype" counts a selected line as a false discovery when its phenotype is below the top-20% threshold; "truth = genetic" applies the same rule to its genetic value. Error bars are 95% cluster-bootstrap confidence intervals over datasets (2,000 resamples); markers are offset horizontally for legibility. The dashed line marks α. Results for LGO-CS, added after the release, are in Supplementary Table S5.

**Figure 7.** What the α-controlled rules select (post hoc analysis on the locked data of the seven plant datasets, q = 0.2, the partitions of E1 and E2). **(A, B)** Average FDR against power for truncation of a fixed share of the candidates (top 1, 2, 5, 10 and 20%; pink line) and for the conformal and Bayesian rules at α = 0.1 and 0.2 (points joined by dotted lines), for random candidates **(A)** and candidates from a new genetic group **(B)**. Means over dataset × trait × grouping units. **(C)** For each rule at α = 0.2, the pale part of the bar is the average FDR, which counts partitions without a selected line as error-free, and the full bar is the FDR of returned lists, the mean false discovery proportion over partitions in which at least one line was selected; plain bars are random candidates and hatched bars a new genetic group (shared calibration exists only in the new-group design). Error bars are 95% bootstrap confidence intervals over units for the FDR of returned lists. The dashed line marks α.

## Tables

**Table 1.** Datasets analysed (counts computed from the analysed lines; locked lines included only in the release scope).

| Dataset        | Role               |   Lines |   Markers (MAF ≥ 0.05) |   Traits analysed |   Near-duplicate pairs |
|:---------------|:-------------------|--------:|-----------------------:|------------------:|-----------------------:|
| Wheat          | development        |     371 |                  12484 |                16 |                      3 |
| Rice           | development        |     352 |                  25815 |                30 |                      1 |
| Loblolly pine  | development        |     926 |                   3393 |                17 |                      0 |
| Barley         | locked plant       |    1438 |                 176015 |                 2 |                   1033 |
| Common bean    | locked plant       |     444 |                  16654 |                 5 |                      0 |
| Lentil         | locked plant       |     324 |                  23585 |                 5 |                     20 |
| Soybean        | locked plant       |     346 |                  20449 |                 2 |                     60 |
| Pig            | external non-plant |    1709 |                  37661 |                 1 |                      4 |
| Eastern oyster | external non-plant |     372 |                  20713 |                 1 |                      1 |

**Table 2.** False discovery rate (FDR), share of partitions in which a list was returned, FDR of the returned lists (mean false discovery proportion over partitions with at least one selected line) and power of the selection rules, locked data of the seven plant datasets, top-20% target (q = 0.2), GBLUP scores. Means over dataset × trait × grouping units (77 units with random splits, 124 with a new genetic group); 95% confidence intervals by bootstrap over units (2,000 resamples). Validity criterion (pre-registered): pooled FDR ≤ α, upper confidence limit ≤ α + 0.02, and at most 5% of units whose own interval lies entirely above α. 'Same as FDR': the rule returned a list in every partition, so both columns estimate the same quantity. 'No (borderline)': the number of units above α equals the allowance with the primary bootstrap seed but exceeds it with other seeds (Deviation 8); reported as not met. Truncation selection (top 20% of candidates) and the plug-in rule do not depend on α and are shown once. The FDR of returned lists was added after the release (Amendment 3).

| Scenario          | α   | Rule                                      | FDR [95% CI]         | Lists returned   | FDR of returned lists [95% CI]   | Power [95% CI]       | Meets validity criterion   |
|:------------------|:----|:------------------------------------------|:---------------------|:-----------------|:---------------------------------|:---------------------|:---------------------------|
| Random split      | 0.1 | LGO-CS (cross-conformal, leave-group-out) | 0.047 [0.026, 0.071] | 22%              | 0.230 [0.164, 0.301]             | 0.078 [0.043, 0.118] | no                         |
| Random split      | 0.1 | RM-CS (relationship-matched split)        | 0.030 [0.020, 0.041] | 15%              | 0.372 [0.313, 0.437]             | 0.069 [0.038, 0.106] | no                         |
| Random split      | 0.1 | Relatedness-weighted BH                   | 0.025 [0.017, 0.035] | 13%              | 0.352 [0.290, 0.416]             | 0.064 [0.034, 0.101] | yes                        |
| Random split      | 0.1 | Relatedness-weighted CS (pruned)          | 0.022 [0.014, 0.031] | 12%              | 0.355 [0.289, 0.424]             | 0.057 [0.029, 0.091] | yes                        |
| Random split      | 0.1 | CS, standardised-margin score             | 0.030 [0.020, 0.042] | 15%              | 0.362 [0.305, 0.420]             | 0.070 [0.038, 0.110] | no                         |
| Random split      | 0.1 | Bayesian FDR (GBLUP)                      | 0.038 [0.023, 0.054] | 28%              | 0.131 [0.078, 0.200]             | 0.076 [0.043, 0.116] | no                         |
| Random split      | 0.1 | One-sided interval (GBLUP)                | 0.029 [0.016, 0.044] | 28%              | 0.116 [0.059, 0.186]             | 0.049 [0.028, 0.074] | no                         |
| Random split      | –   | Plug-in (ŷ > c)                           | 0.295 [0.255, 0.337] | 81%              | 0.395 [0.347, 0.448]             | 0.276 [0.223, 0.330] | no                         |
| Random split      | –   | Truncation (top 20%)                      | 0.510 [0.470, 0.553] | 100%             | same as FDR                      | 0.510 [0.476, 0.544] | no                         |
| Random split      | 0.2 | LGO-CS (cross-conformal, leave-group-out) | 0.099 [0.069, 0.132] | 39%              | 0.308 [0.246, 0.377]             | 0.160 [0.113, 0.214] | no                         |
| Random split      | 0.2 | RM-CS (relationship-matched split)        | 0.117 [0.094, 0.143] | 39%              | 0.409 [0.362, 0.458]             | 0.171 [0.127, 0.218] | no                         |
| Random split      | 0.2 | Relatedness-weighted BH                   | 0.106 [0.083, 0.131] | 35%              | 0.407 [0.360, 0.455]             | 0.162 [0.118, 0.211] | no                         |
| Random split      | 0.2 | Relatedness-weighted CS (pruned)          | 0.088 [0.069, 0.107] | 30%              | 0.407 [0.360, 0.455]             | 0.139 [0.100, 0.184] | no                         |
| Random split      | 0.2 | CS, standardised-margin score             | 0.117 [0.095, 0.141] | 38%              | 0.414 [0.363, 0.464]             | 0.171 [0.126, 0.219] | no                         |
| Random split      | 0.2 | Bayesian FDR (GBLUP)                      | 0.087 [0.063, 0.114] | 40%              | 0.270 [0.199, 0.346]             | 0.142 [0.094, 0.196] | no                         |
| Random split      | 0.2 | One-sided interval (GBLUP)                | 0.058 [0.039, 0.080] | 40%              | 0.215 [0.139, 0.297]             | 0.088 [0.058, 0.122] | yes                        |
| New genetic group | 0.1 | LGO-CS (cross-conformal, leave-group-out) | 0.047 [0.039, 0.056] | 17%              | 0.293 [0.247, 0.342]             | 0.173 [0.144, 0.203] | yes                        |
| New genetic group | 0.1 | RM-CS (relationship-matched split)        | 0.132 [0.122, 0.143] | 25%              | 0.551 [0.518, 0.586]             | 0.237 [0.212, 0.262] | no                         |
| New genetic group | 0.1 | CS, shared calibration                    | 0.048 [0.042, 0.054] | 13%              | 0.444 [0.401, 0.490]             | 0.130 [0.110, 0.151] | yes                        |
| New genetic group | 0.1 | Relatedness-weighted BH                   | 0.119 [0.109, 0.129] | 23%              | 0.554 [0.519, 0.588]             | 0.218 [0.193, 0.243] | no                         |
| New genetic group | 0.1 | Relatedness-weighted CS (pruned)          | 0.103 [0.094, 0.113] | 20%              | 0.550 [0.514, 0.586]             | 0.199 [0.176, 0.224] | no                         |
| New genetic group | 0.1 | CS, standardised-margin score             | 0.131 [0.121, 0.141] | 25%              | 0.554 [0.521, 0.589]             | 0.230 [0.207, 0.255] | no                         |
| New genetic group | 0.1 | Bayesian FDR (GBLUP)                      | 0.002 [0.001, 0.003] | 2%               | 0.137 [0.067, 0.228]             | 0.016 [0.009, 0.023] | yes                        |
| New genetic group | 0.1 | One-sided interval (GBLUP)                | 0.002 [0.001, 0.003] | 2%               | 0.144 [0.064, 0.242]             | 0.012 [0.007, 0.018] | yes                        |
| New genetic group | –   | Plug-in (ŷ > c)                           | 0.094 [0.081, 0.109] | 23%              | 0.450 [0.406, 0.497]             | 0.133 [0.111, 0.159] | yes                        |
| New genetic group | –   | Truncation (top 20%)                      | 0.680 [0.661, 0.701] | 100%             | same as FDR                      | 0.326 [0.303, 0.348] | no                         |
| New genetic group | 0.2 | LGO-CS (cross-conformal, leave-group-out) | 0.120 [0.104, 0.135] | 29%              | 0.439 [0.397, 0.479]             | 0.312 [0.274, 0.353] | no (borderline)            |
| New genetic group | 0.2 | RM-CS (relationship-matched split)        | 0.215 [0.203, 0.227] | 37%              | 0.586 [0.559, 0.614]             | 0.352 [0.322, 0.383] | no                         |
| New genetic group | 0.2 | CS, shared calibration                    | 0.125 [0.114, 0.136] | 25%              | 0.516 [0.486, 0.549]             | 0.260 [0.233, 0.289] | yes                        |
| New genetic group | 0.2 | Relatedness-weighted BH                   | 0.206 [0.193, 0.219] | 36%              | 0.586 [0.558, 0.614]             | 0.339 [0.309, 0.370] | no                         |
| New genetic group | 0.2 | Relatedness-weighted CS (pruned)          | 0.185 [0.173, 0.198] | 33%              | 0.581 [0.553, 0.610]             | 0.317 [0.289, 0.347] | no                         |
| New genetic group | 0.2 | CS, standardised-margin score             | 0.213 [0.201, 0.225] | 37%              | 0.586 [0.560, 0.614]             | 0.348 [0.319, 0.379] | no                         |
| New genetic group | 0.2 | Bayesian FDR (GBLUP)                      | 0.008 [0.006, 0.010] | 5%               | 0.188 [0.130, 0.257]             | 0.036 [0.025, 0.050] | yes                        |
| New genetic group | 0.2 | One-sided interval (GBLUP)                | 0.006 [0.004, 0.008] | 5%               | 0.167 [0.108, 0.240]             | 0.028 [0.019, 0.039] | yes                        |

**Table 3.** Paired comparisons of power on identical partitions, locked data of the seven plant datasets, q = 0.2. For each dataset × trait × grouping unit the paired difference in power is averaged over partitions; the Hodges–Lehmann estimate (median of pairwise means of the unit differences) is the location estimate that corresponds to the Wilcoxon signed-rank test, with a 95% bootstrap interval over units. Holm correction over the pre-registered family of comparisons. Units are treated as independent; intervals with resampling of datasets are given in the text for the comparisons involving LGO-CS.

| Scenario          |   α | Comparison (power)              |   Units | Hodges–Lehmann estimate [95% CI]   |   Mean difference |   Wilcoxon p |   Holm-adjusted p |
|:------------------|----:|:--------------------------------|--------:|:-----------------------------------|------------------:|-------------:|------------------:|
| Random split      | 0.1 | RM-CS vs Bayesian FDR           |      77 | 0.001 [-0.001, 0.003]              |            -0.007 |      0.65    |           1       |
| Random split      | 0.1 | RM-CS vs WCS-r                  |      77 | 0.006 [0.003, 0.013]               |             0.012 |      1e-08   |           1.7e-07 |
| Random split      | 0.1 | RM-CS vs WBH-r                  |      77 | 0.002 [0.001, 0.005]               |             0.005 |      2e-06   |           2.6e-05 |
| Random split      | 0.1 | RM-CS vs CS-z                   |      77 | -0.000 [-0.001, 0.000]             |            -0.001 |      0.093   |           0.56    |
| Random split      | 0.1 | LGO-CS vs RM-CS                 |      77 | 0.000 [-0.002, 0.003]              |             0.008 |      0.81    |           1       |
| Random split      | 0.1 | LGO-CS vs Bayesian FDR          |      77 | 0.000 [-0.001, 0.001]              |             0.001 |      0.94    |           1       |
| Random split      | 0.2 | RM-CS vs Bayesian FDR           |      77 | 0.021 [0.007, 0.035]               |             0.029 |      0.0018  |           0.02    |
| Random split      | 0.2 | RM-CS vs WCS-r                  |      77 | 0.027 [0.017, 0.039]               |             0.032 |      8.7e-13 |           1.7e-11 |
| Random split      | 0.2 | RM-CS vs WBH-r                  |      77 | 0.006 [0.004, 0.009]               |             0.009 |      1.6e-08 |           2.4e-07 |
| Random split      | 0.2 | RM-CS vs CS-z                   |      77 | 0.000 [-0.001, 0.001]              |             0     |      0.69    |           1       |
| Random split      | 0.2 | LGO-CS vs RM-CS                 |      77 | -0.011 [-0.019, -0.004]            |            -0.01  |      0.0035  |           0.032   |
| Random split      | 0.2 | LGO-CS vs Bayesian FDR          |      77 | 0.001 [-0.001, 0.013]              |             0.019 |      0.38    |           1       |
| New genetic group | 0.1 | RM-CS vs Bayesian FDR           |     124 | 0.211 [0.186, 0.235]               |             0.221 |      4.3e-22 |           1.1e-20 |
| New genetic group | 0.1 | RM-CS vs CS, shared calibration |     124 | 0.098 [0.084, 0.112]               |             0.107 |      3.6e-20 |           8.7e-19 |
| New genetic group | 0.1 | RM-CS vs WCS-r                  |     124 | 0.033 [0.026, 0.040]               |             0.038 |      1.4e-17 |           3e-16   |
| New genetic group | 0.1 | RM-CS vs WBH-r                  |     124 | 0.013 [0.008, 0.019]               |             0.019 |      6.5e-09 |           1.1e-07 |
| New genetic group | 0.1 | RM-CS vs CS-z                   |     124 | 0.005 [0.003, 0.008]               |             0.006 |      4.6e-05 |           0.00055 |
| New genetic group | 0.1 | LGO-CS vs RM-CS                 |     124 | -0.058 [-0.075, -0.041]            |            -0.063 |      1.9e-08 |           2.6e-07 |
| New genetic group | 0.1 | LGO-CS vs Bayesian FDR          |     124 | 0.148 [0.120, 0.176]               |             0.158 |      4.5e-17 |           8.9e-16 |
| New genetic group | 0.2 | RM-CS vs Bayesian FDR           |     124 | 0.306 [0.278, 0.333]               |             0.316 |      4.3e-22 |           1.1e-20 |
| New genetic group | 0.2 | RM-CS vs CS, shared calibration |     124 | 0.083 [0.069, 0.102]               |             0.093 |      3.9e-18 |           8.5e-17 |
| New genetic group | 0.2 | RM-CS vs WCS-r                  |     124 | 0.029 [0.021, 0.038]               |             0.035 |      2.7e-12 |           4.9e-11 |
| New genetic group | 0.2 | RM-CS vs WBH-r                  |     124 | 0.007 [0.002, 0.013]               |             0.013 |      0.0063  |           0.044   |
| New genetic group | 0.2 | RM-CS vs CS-z                   |     124 | 0.004 [0.002, 0.008]               |             0.004 |      0.0039  |           0.032   |
| New genetic group | 0.2 | LGO-CS vs RM-CS                 |     124 | -0.037 [-0.059, -0.015]            |            -0.04  |      0.0025  |           0.025   |
| New genetic group | 0.2 | LGO-CS vs Bayesian FDR          |     124 | 0.268 [0.228, 0.304]               |             0.276 |      1.1e-19 |           2.5e-18 |

**Table 4.** New-genetic-group scenario by dataset, locked data, α = 0.2, q = 0.2. Units are trait × grouping combinations; confidence intervals (bootstrap over units) are given only for datasets with at least three units. Wheat, rice and pine contribute their locked 20% of lines; barley, common bean, lentil and soybean are locked plant datasets; pig and eastern oyster are external non-plant checks that are not part of the pooled estimates.

| Dataset                   | Rule                                      |   Units | FDR [95% CI]         | Lists returned   | FDR of returned lists   |   Power |
|:--------------------------|:------------------------------------------|--------:|:---------------------|:-----------------|:------------------------|--------:|
| Wheat                     | CS, shared calibration                    |      16 | 0.143 [0.106, 0.186] | 24%              | 0.577                   |   0.25  |
| Wheat                     | LGO-CS (cross-conformal, leave-group-out) |      16 | 0.145 [0.099, 0.198] | 30%              | 0.487                   |   0.318 |
| Wheat                     | RM-CS (relationship-matched split)        |      16 | 0.228 [0.192, 0.271] | 36%              | 0.616                   |   0.338 |
| Wheat                     | Bayesian FDR (GBLUP)                      |      16 | 0.003 [0.000, 0.007] | 2%               | 0.152                   |   0.013 |
| Wheat                     | Truncation (top 20%)                      |      16 | 0.718 [0.676, 0.761] | 100%             | 0.718                   |   0.292 |
| Rice                      | CS, shared calibration                    |      60 | 0.136 [0.121, 0.151] | 24%              | 0.582                   |   0.242 |
| Rice                      | LGO-CS (cross-conformal, leave-group-out) |      60 | 0.118 [0.095, 0.143] | 25%              | 0.506                   |   0.276 |
| Rice                      | RM-CS (relationship-matched split)        |      60 | 0.225 [0.204, 0.245] | 35%              | 0.644                   |   0.337 |
| Rice                      | Bayesian FDR (GBLUP)                      |      60 | 0.001 [0.000, 0.002] | 1%               | 0.169                   |   0.003 |
| Rice                      | Truncation (top 20%)                      |      60 | 0.704 [0.671, 0.736] | 100%             | 0.704                   |   0.262 |
| Loblolly pine             | CS, shared calibration                    |      34 | 0.105 [0.089, 0.121] | 31%              | 0.362                   |   0.326 |
| Loblolly pine             | LGO-CS (cross-conformal, leave-group-out) |      34 | 0.121 [0.102, 0.140] | 38%              | 0.324                   |   0.429 |
| Loblolly pine             | RM-CS (relationship-matched split)        |      34 | 0.199 [0.185, 0.213] | 44%              | 0.466                   |   0.425 |
| Loblolly pine             | Bayesian FDR (GBLUP)                      |      34 | 0.017 [0.012, 0.022] | 12%              | 0.138                   |   0.104 |
| Loblolly pine             | Truncation (top 20%)                      |      34 | 0.616 [0.588, 0.643] | 100%             | 0.616                   |   0.458 |
| Barley                    | CS, shared calibration                    |       2 | 0.098 [n/a]          | 15%              | 0.623                   |   0.099 |
| Barley                    | LGO-CS (cross-conformal, leave-group-out) |       2 | 0.117 [n/a]          | 18%              | 0.657                   |   0.068 |
| Barley                    | RM-CS (relationship-matched split)        |       2 | 0.216 [n/a]          | 31%              | 0.687                   |   0.154 |
| Barley                    | Bayesian FDR (GBLUP)                      |       2 | 0.000 [n/a]          | 0%               | –                       |   0     |
| Barley                    | Truncation (top 20%)                      |       2 | 0.758 [n/a]          | 100%             | 0.758                   |   0.241 |
| Common bean               | CS, shared calibration                    |       5 | 0.101 [0.085, 0.115] | 21%              | 0.514                   |   0.096 |
| Common bean               | LGO-CS (cross-conformal, leave-group-out) |       5 | 0.100 [0.043, 0.148] | 36%              | 0.282                   |   0.135 |
| Common bean               | RM-CS (relationship-matched split)        |       5 | 0.162 [0.145, 0.186] | 32%              | 0.522                   |   0.153 |
| Common bean               | Bayesian FDR (GBLUP)                      |       5 | 0.027 [0.007, 0.048] | 11%              | 0.431                   |   0.019 |
| Common bean               | Truncation (top 20%)                      |       5 | 0.609 [0.546, 0.671] | 100%             | 0.609                   |   0.424 |
| Lentil                    | CS, shared calibration                    |       5 | 0.114 [0.105, 0.126] | 26%              | 0.446                   |   0.338 |
| Lentil                    | LGO-CS (cross-conformal, leave-group-out) |       5 | 0.115 [0.093, 0.141] | 26%              | 0.437                   |   0.331 |
| Lentil                    | RM-CS (relationship-matched split)        |       5 | 0.213 [0.171, 0.272] | 37%              | 0.567                   |   0.434 |
| Lentil                    | Bayesian FDR (GBLUP)                      |       5 | 0.023 [0.019, 0.030] | 16%              | 0.275                   |   0.092 |
| Lentil                    | Truncation (top 20%)                      |       5 | 0.725 [0.697, 0.746] | 100%             | 0.725                   |   0.259 |
| Soybean                   | CS, shared calibration                    |       2 | 0.097 [n/a]          | 13%              | 0.738                   |   0.105 |
| Soybean                   | LGO-CS (cross-conformal, leave-group-out) |       2 | 0.000 [n/a]          | 0%               | –                       |   0     |
| Soybean                   | RM-CS (relationship-matched split)        |       2 | 0.205 [n/a]          | 28%              | 0.743                   |   0.172 |
| Soybean                   | Bayesian FDR (GBLUP)                      |       2 | 0.009 [n/a]          | 1%               | 0.768                   |   0.005 |
| Soybean                   | Truncation (top 20%)                      |       2 | 0.730 [n/a]          | 100%             | 0.730                   |   0.279 |
| Pig (external)            | CS, shared calibration                    |       1 | 0.027 [n/a]          | 4%               | 0.651                   |   0.034 |
| Pig (external)            | LGO-CS (cross-conformal, leave-group-out) |       1 | 0.175 [n/a]          | 20%              | 0.875                   |   0.108 |
| Pig (external)            | RM-CS (relationship-matched split)        |       1 | 0.182 [n/a]          | 25%              | 0.722                   |   0.164 |
| Pig (external)            | Bayesian FDR (GBLUP)                      |       1 | 0.000 [n/a]          | 0%               | –                       |   0     |
| Pig (external)            | Truncation (top 20%)                      |       1 | 0.754 [n/a]          | 100%             | 0.754                   |   0.235 |
| Eastern oyster (external) | CS, shared calibration                    |       1 | 0.156 [n/a]          | 26%              | 0.609                   |   0.213 |
| Eastern oyster (external) | LGO-CS (cross-conformal, leave-group-out) |       1 | 0.269 [n/a]          | 45%              | 0.592                   |   0.437 |
| Eastern oyster (external) | RM-CS (relationship-matched split)        |       1 | 0.230 [n/a]          | 37%              | 0.617                   |   0.307 |
| Eastern oyster (external) | Bayesian FDR (GBLUP)                      |       1 | 0.000 [n/a]          | 0%               | –                       |   0     |
| Eastern oyster (external) | Truncation (top 20%)                      |       1 | 0.675 [n/a]          | 100%             | 0.675                   |   0.231 |

