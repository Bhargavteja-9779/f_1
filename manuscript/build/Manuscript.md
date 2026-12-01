# How many genomically selected lines are truly superior? Controlling false discoveries when candidates come from new genetic groups

Running title: False discoveries in genomic selection

[Author names — to be completed by the authors]¹*

¹ [Affiliation — to be completed by the authors]

\* Correspondence: [Corresponding author name and e-mail — to be completed by the authors]

Word count (Introduction to Discussion): 6248. Figures: 6. Tables: 4.

## Abstract

Genomic selection decides which untested lines to advance, yet the share of advanced lines that are truly superior is rarely measured or controlled. We evaluated selection rules by their false discovery rate (FDR), the expected share of selected lines whose phenotype does not reach the top 20% of the reference population, on nine public datasets (wheat, rice, loblolly pine, barley, common bean, lentil, soybean, pig, oyster; 79 traits). Candidates were either random lines or an entire new genetic group (genetic cluster, rice subpopulation or set of pine families). We compared truncation selection, plug-in thresholds, Gaussian prediction intervals and a Bayesian FDR rule on genomic best linear unbiased predictions with conformal selection, which turns predictions into p-values using phenotyped calibration lines, under three calibration designs. All choices were fixed on development data and pre-registered, and the main comparisons were confirmed on locked lines and datasets. Truncation selection had an FDR of 0.513 (95% CI 0.471–0.551) for random candidates and 0.680 (0.661–0.700) for candidates from a new group. At a target FDR of 0.2 under new-group shift, the pre-registered relationship-matched split did not control the error (0.214, 0.202–0.227). Leave-group-out cross-conformal selection, added before the confirmatory run, did so in the pooled analysis (0.121, 0.107–0.136), with 5.6% of dataset-trait units above the target against a pre-registered allowance of 5%, and selected 0.312 of truly superior candidates, against 0.036 for the Bayesian rule. Control held on average over groups but not within each group: the FDR exceeded the target in 19.7% of individual new groups, in exploratory development analyses mostly groups with a high phenotypic mean, whereas calibrating on 10 phenotyped lines of the new group restored per-group control at a power of 0.079. Conformal selection lets breeders state and choose the error of an advanced list, provided calibration reflects how candidates differ from the training population.

## Keywords

genomic selection, false discovery rate, conformal selection, population structure, distribution shift, selection decisions, plant breeding, uncertainty quantification

## Introduction

Genomic selection lets breeders choose which untested lines to advance on the strength of predicted genetic merit, and two decades after Meuwissen et al. (2001) it is routine in plant and animal programmes (Crossa et al., 2017). The prediction step has been studied intensively. Comparisons of linear mixed models, Bayesian regressions, kernels, gradient-boosted trees and deep networks fill a large literature, and curated multi-species collections now exist to benchmark them (Azodi et al., 2019; Montesinos-López et al., 2021; Quesada-Traver et al., 2025; Aguate et al., 2026). The decision step has received far less attention, although it has been framed formally, for example with Bayesian loss functions over candidates (Villar-Hernández et al., 2018). A breeder does not use a correlation coefficient; they use a list of lines to advance, and what matters is how many of those lines are genuinely superior.

Most studies evaluate genomic prediction by the Pearson correlation between predicted and observed values under random k-fold cross-validation (Quesada-Traver et al., 2025). Correlation is a poor guide to the selection decision. Wang and Yan (2026) showed that models with nearly identical correlations share only about 70% of their top 5% candidates, and Blondel et al. (2015) and Montesinos-López et al. (2023, 2025) proposed ranking metrics or tuned thresholds for top-line selection. These diagnostics describe how well a model ranks, but none of them tells the breeder what fraction of an advanced list is likely to be wrong, and none comes with a guarantee. Uncertainty for individual predictions is available from prediction error variances (VanRaden, 2008; Rincent et al., 2012; Rio et al., 2022) and from Bayesian credible intervals (Pérez and de los Campos, 2014; Sun et al., 2026), but these are model-based and their calibration under the conditions of a real breeding cycle is rarely checked. A recent review in this journal identified risk-aware selection under uncertainty as an open need (Montesinos-López et al., 2026).

The conditions of a breeding cycle make this harder. Candidates are often new crosses or introduced material that is less related to the training population than the training lines are to each other. Accuracy falls as relatedness between training and candidate lines falls (Habier et al., 2007, 2010; Clark et al., 2012; Pszczola et al., 2012), prediction across families or heterotic pools can fail (Riedelsheimer et al., 2013; Lehermeier et al., 2014; Alagarasan et al., 2026), and random cross-validation overstates accuracy when populations are structured or when cycles change (Guo et al., 2014; Werner et al., 2020; Michel et al., 2016; Auinger et al., 2016). An error statement derived from randomly held-out lines may therefore not hold for the candidates a breeder actually has.

Conformal inference offers error control that does not depend on the prediction model being correct. Conformal selection (Jin and Candès, 2023) converts any predictor into p-values with a labelled calibration set and applies the Benjamini–Hochberg procedure (Benjamini and Hochberg, 1995) to select units whose unobserved outcome exceeds a threshold, with finite-sample control of the false discovery rate (FDR), the expected proportion of selected units that do not exceed it. It has been applied to compound screening, therapeutic discovery and protein mining (Bai et al., 2025; Boger et al., 2025; Jin et al., 2026), and calibrated prediction intervals have been built for human polygenic scores (Hou et al., 2024; Xu et al., 2025). The guarantee, however, requires calibration and candidate units to be exchangeable. Weighted variants correct for covariate shift when the density ratio between candidate and calibration distributions can be estimated (Tibshirani et al., 2019; Jin and Candès, 2025), a task that is ill-posed when candidates come from a genetic group that the calibration set does not contain. Conformal e-values for hierarchically grouped data (Lee and Ren, 2025) relax exchangeability to the group level, but they have not been examined with genomic prediction models, whose shrinkage depends on relatedness. We found no application of conformal selection to breeding candidates, and no study measuring the false discovery proportion of the selection rules breeders use.

This study asks how often genomically selected lines are truly superior, and whether conformal selection can bound that error when candidates come from new genetic groups. Using nine public datasets (seven crop or tree species and two animal species), we (i) measure the FDR and power of truncation selection, plug-in thresholds, Gaussian prediction intervals and a Bayesian FDR rule; (ii) evaluate conformal selection with three calibration designs that differ in how the calibration lines relate to the training set, including a relationship-matched split and a leave-group-out cross-conformal procedure; (iii) quantify how the error varies within individual new groups and how many phenotyped lines of a new group restore an exact per-group guarantee; and (iv) relate the error on phenotypes to the error on genetic values as heritability changes. All design choices were made on development data, and the conclusions were tested in a pre-registered evaluation on locked lines and locked datasets, in which the originally proposed rule failed and a rule added by a pre-release amendment met the pooled criterion, with qualifications that we report. Section numbers below refer to these questions: selection error of standard rules (Figures 2 and 3, Table 2), calibration design and the number of calibration groups (Figure 4A, Table 3), group-conditional error, its relation to the new group's mean, and local calibration (Figures 4B and 5), and heritability (Figure 6).

## Materials and methods

### Data

We used nine curated genomic prediction datasets distributed by EasyGeSe (Quesada-Traver et al., 2025) under a CC-BY-4.0 licence: bread wheat, rice, loblolly pine, barley, common bean, lentil, soybean, pig and eastern oyster. The collection also contains a maize hybrid set, which we excluded before analysis to avoid overlap with a related project (deviation log, Supplementary Methods S2). Marker genotypes were coded 0/1/2, imputed by the providers, and filtered here to minor-allele frequency ≥ 0.05 on the analysed lines. Phenotypes were the adjusted means supplied with each dataset. The original studies describe the material and trials: a panel of European elite wheat cultivars (Gogna et al., 2022), a rice diversity panel (Zhao et al., 2011), a loblolly pine population of full-sib families (Resende et al., 2012), barley genebank accessions (Gonzalez et al., 2021), a common bean MAGIC population (Diaz et al., 2020), a lentil diversity panel (Haile et al., 2020), a soybean diversity panel (Kaler et al., 2017), commercial pig populations (Xie et al., 2021) and four F2 families of eastern oyster (McCarty et al., 2022). A trait was analysed when it had at least ten distinct values and at most 20% missing records, a rule fixed before any analysis that removes binary and few-level scores for which a top-quantile threshold is undefined (79 traits in total; Table 1).

Two kinds of genetic groups defined the shift scenarios. For every dataset we formed genetic clusters by k-means (k = 10, 20 random starts) on the first ten principal components of the marker matrix. Where the original studies released group labels we also used them: full-sib families of the loblolly pine CCLONES population, recovered from the published pedigree (Resende et al., 2012), which assigns the 926 trees to 71 maternal × paternal combinations, 63 of them with at least three trees (the original study describes 61 families), and the rice subpopulations (indica, aus, temperate japonica, tropical japonica, aromatic, admixed) assigned by Zhao et al. (2011). Clusters, principal components and the genomic relationship matrix use genotypes only, so computing them on all analysed lines does not expose phenotypes.

### Test-set lock and development data

Before fitting any model we divided the data into a development part and a locked confirmation part (Supplementary Methods S1). Development used 80% of the lines of wheat, rice and pine. The remaining 20% of those lines, all lines of barley, common bean, lentil and soybean, and the two non-plant datasets were locked. Every design choice in this paper was made on development data, and every access to locked data was logged automatically (58 log entries, including cache construction). Experiments E1–E3 were evaluated on the locked data once; a first attempt was aborted after six units for a technical reason and its outputs were discarded unread. Experiment E5 was evaluated twice, because a coding error overwrote its heritability labels; the first output could not be analysed and was replaced by a re-run with identical seeds (9 log entries). The study plan, including hypotheses, endpoints, seeds, statistical tests and failure criteria, was committed to the public repository before the release run, and all later changes are listed with dates in a deviation log (Supplementary Methods S2).

### Breeding decision and error rates

Consider a set of candidate lines with genotypes but no phenotypes. A line is called truly superior if its phenotype exceeds a threshold c, set to the (1 − q) quantile of the training population (q = 0.2 in the primary analysis, so that "superior" means belonging to the top fifth of the reference population). A selection rule returns a set R of candidates to advance. Its false discovery proportion is the share of advanced lines that are not truly superior, FDP = |{j ∈ R : y_j ≤ c}| / max(|R|, 1), and its false discovery rate (FDR) is the expected FDP over repeated breeding cycles. Power is the share of truly superior candidates that are advanced.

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

We also evaluated two corrections for covariate shift: weighted conformal selection with the pruning algorithm of Jin and Candès (2025) and plain Benjamini–Hochberg on weighted p-values. Weights were density ratios of a one-dimensional relatedness statistic (the mean of each line's five largest genomic relationships with the training set) estimated by logistic regression and capped at 20. Weights estimated from genotype principal components were tried during development and abandoned because they degenerated under group shift (Supplementary Results S1). A variant of conformal selection that divides the GBLUP margin by its predictive standard deviation (CS-z) was carried over from the same exploratory work; it was not part of any hypothesis, and its results are reported only in Supplementary Tables S2 and S3.

### Experiments

Each experiment was replicated over random partitions with seeds fixed in advance (100 partitions per dataset–trait in E1 and E2). In E2, partitions that left fewer than 15 calibration lines, 30 training lines or 5 candidates were skipped, so the effective number per unit was lower on the locked data (mean 89 for genetic clusters, 95 for pine families and 48 for rice subpopulations, minimum 39). On the locked data of the development datasets, candidates were the locked lines of the target group only.

*E1, random split.* Lines were split 50% training, 25% calibration and 25% candidates (near-identical genotype pairs, ≥ 99% identical calls, were kept in the same part).

*E2, new genetic group.* The candidates were all lines of one randomly chosen genetic cluster with at least 20 lines, or one rice subpopulation, or four randomly chosen pine families pooled as a "new set of crosses". The remaining groups provided training and calibration lines as described above.

*E3, group-conditional error.* For every eligible group we repeated the E2 partition of the other groups 50 times to estimate the FDR within that specific group. We also evaluated local calibration, in which m ∈ {10, 20} lines of the new group are phenotyped and serve as the only calibration set, which restores exact exchangeability at the cost of phenotyping.

*E4, score models.* E1 and E2 with GBLUP, RKHS and LightGBM on the development datasets (first six traits, 20 partitions instead of the pre-registered 50 because of the cost of inner cross-validation; Supplementary Methods S2).

*E5, genetic value versus phenotype.* Using the real genotypes, we simulated genetic values from 100 random quantitative trait loci or from all markers, added noise for heritability 0.2, 0.5 or 0.8, applied the rules to the simulated phenotypes, and scored FDR both against phenotypes and against genetic values (superior: genetic value above its own top-20% threshold).

*E6, sensitivity.* Number of clusters (5, 10, 20) and calibration fraction (25% versus 40%) on development data.

### Statistical analysis

The unit of analysis was a dataset × trait × grouping combination. Within a unit, the FDR was estimated as the mean FDP across partitions, with a percentile bootstrap confidence interval over partitions; across units, pooled estimates were means with bootstrap intervals over units (2,000 resamples). A rule was declared to control the FDR in a scenario when the pooled FDR was at most α, its upper 95% limit was at most α + 0.02 (Monte-Carlo tolerance), and no more than 5% of units had an interval lying entirely above α. Power comparisons were paired on identical partitions: we averaged the paired difference within each unit and tested the unit-level differences with the Wilcoxon signed-rank test, adjusting p-values by Holm's method over the pre-specified family of comparisons. Two analyses were added after the release and are labelled as such: a two-stage bootstrap that resamples datasets and then units within datasets, to allow for correlation among traits of one dataset, and an exploratory analysis on development data only that relates the FDR within each new group to the group's mean genomic relationship with the remaining lines and to its phenotypic mean relative to them (in phenotypic standard deviations), using Spearman correlations and a linear regression with bootstrap intervals over groups. All analyses used Python (3.13.18), NumPy, SciPy, scikit-learn and LightGBM; run times were measured on a 4-core CPU machine without GPU.

## Results

All numbers in this section come from the confirmatory release evaluation unless stated otherwise; development results are labelled as such. Intervals are 95% bootstrap confidence intervals over dataset × trait (× grouping) units. The primary endpoint is the FDR of the pre-registered main rule in the new-group scenario at α = 0.2 and q = 0.2.

### Standard selection rules advance many lines that are not superior

Truncation selection of the top 20% of candidates, the usual way genomic predictions are acted on, had an FDR of 0.513 (0.471–0.551) when candidates were a random subset of the population (E1, 79 units) and 0.680 (0.661–0.700) when they came from a new genetic group (E2, 126 units; Table 2, Figure 2). In other words, about half of a truncation-selected list drawn from familiar material, and about two thirds of one drawn from a new group, was not in the top fifth of the reference population. Within single new groups, truncation exceeded α = 0.2 in 91.9% of the 360 individual new groups. The plug-in rule, which advances every candidate predicted above the threshold, had an FDR of 0.298 (0.258–0.338) in E1. Its FDR was lower in E2, 0.094, but only because GBLUP shrinks the predictions of less related candidates towards the mean, so the rule selected little (power 0.132); neither rule lets the breeder choose the error level. Both conclusions match the pre-registered hypothesis H1: the lower confidence limit of truncation lay above every α ≤ 0.3 in both scenarios, and that of plug-in above every α ≤ 0.2 in E1 (0.258). Part of the truncation error under shift is definitional, because a fixed share of the candidates is advanced whatever their mean merit, while superiority is judged against the reference population; a new group with a lower mean therefore contains fewer superior lines than are advanced.

The two model-based rules sat at the opposite extreme. Under new-group shift the one-sided GBLUP interval and the Bayesian FDR rule had FDRs of 0.006 and 0.008 at a nominal α of 0.2, and selected 0.028 and 0.036 of the truly superior candidates; 95% of Bayesian FDR selections were empty. The Gaussian predictive distribution of GBLUP therefore overstated the uncertainty about new-group candidates by a wide margin, and a breeder relying on it would rarely advance anything.

### Conformal selection under random splits

With random splits, conformal selection kept the pooled FDR below α at every level (Figure 2A). At α = 0.2, the relationship-matched split rule (RM-CS) had an FDR of 0.117 (0.096–0.141) and power 0.167, and leave-group-out cross-conformal selection (LGO-CS) had 0.097 and 0.157. On the development pool, where training, calibration and candidate lines were re-drawn in every partition, no unit had a confidence interval above α for either rule (0.0% and 0.0% of 63 units).

The release evaluation nevertheless failed the pre-registered unit-level part of the validity criterion in E1 for every conformal rule: the share of units with an interval above α was 11.4% for RM-CS and 13.9% for LGO-CS, against an allowance of 5% (Table 2). An explanatory breakdown, which was not pre-registered, locates all violating conformal units in the three development datasets, where the release design used the same locked 20% of lines as candidates in every partition. Conditional on that fixed cohort, RM-CS exceeded α in 14.3% and LGO-CS in 17.5% of 63 units (largest unit FDR 0.505 and 0.698), whereas on the locked datasets, where candidates were re-drawn in each partition, the shares were 0.0% and 0.0% of 16 units (largest 0.212 and 0.241). The Bayesian FDR rule also exceeded α in 12.7% of fixed-cohort units. This is what conformal theory predicts: the guarantee averages over the draw of candidates as well as calibration lines, and a breeder holds one particular cohort. The same cohort-level variation reappears, in larger form, for new genetic groups below.

### Under new-group shift the calibration design decides validity

Table 2 and Figure 2B show the primary comparison. The pre-registered main rule, RM-CS, did not meet the validity criterion: its FDR was 0.214 (0.202–0.227) at α = 0.2 and 0.132 (0.122–0.143) at α = 0.1. Hypothesis H2 is therefore rejected. The excess was largest for rice subpopulations (0.249 at α = 0.2) and smaller for genetic clusters (0.207) and pine families (0.188). Relatedness weights reduced the excess without removing it (weighted conformal selection with pruning, 0.184; weighted Benjamini–Hochberg, 0.205).

The development data had already shown why RM-CS could fail, and this observation motivated the amendment that added LGO-CS before the release run. A split that sets aside 30% of groups for calibration leaves few calibration groups, and the group-level prediction bias of so few groups does not average out. In the development sensitivity analysis, the FDR of RM-CS at α = 0.2 fell from 0.253 with five genetic clusters to 0.191 with ten and 0.152 with twenty, whereas LGO-CS (0.119, 0.125, 0.106) and shared calibration did not depend on the number of groups (Figure 4A). LGO-CS lets every non-candidate group serve as calibration once, through the model that did not see it.

On the locked data LGO-CS kept the pooled FDR below α in the primary scenario, but at α = 0.2 it narrowly failed the unit-level part of the validity criterion: 5.6% of units had an interval entirely above α, against an allowance of 5%. At α = 0.1 it met all three parts (4.0% of units). The pooled FDR was 0.121 (0.107–0.136) and power 0.312 (0.273–0.351) at α = 0.2, and 0.048 and 0.173 at α = 0.1. Its power exceeded that of the Bayesian FDR rule (median paired difference 0.271, 95% CI 0.218–0.322; mean 0.276; Holm-adjusted p < 0.001; Table 3). Its power was lower than that of the invalid RM-CS (mean paired difference -0.039, Holm-adjusted p = 0.028; median -0.029, 95% CI -0.062–0.004; at α = 0.1, mean -0.062), so the power part of the amendment hypothesis H2b, which predicted the opposite, is rejected; part of the power of RM-CS came from its excess false discoveries. The unit-level shortfall of LGO-CS came from two of the three groupings: at α = 0.2 it met the criterion for pine families but narrowly missed its unit-level part for genetic clusters (6.3% of units with an interval above α) and rice subpopulations (6.7%), although its pooled FDR stayed below α in all three (families 0.141, clusters 0.121, subpopulations 0.110). With a stricter definition of superiority (q = 0.1) it also narrowly missed the unit-level part (5.6%; Supplementary Table S2). Most new-group units came from the locked lines of the development datasets (110 of 126), where the candidates were the locked lines of the target group only, so candidate sets were small (median 9 lines, range 5–35; locked datasets median 45); this contributes to the high share of empty selections (71% for LGO-CS at α = 0.2).

Because traits measured on the same lines are correlated, we repeated the pooled analysis with a two-stage bootstrap that resamples datasets and then units (a sensitivity analysis added after the release; Supplementary Methods S2). The pooled-FDR verdicts did not change: the upper limit for LGO-CS stayed below α = 0.2 (0.142) and the lower limit for RM-CS stayed above it (0.192), while the interval for the power of LGO-CS widened to 0.208–0.394.

Shared calibration, the design a breeder obtains by holding out random historical lines, met all three parts of the validity criterion (FDR 0.124, 0.114–0.135) but had lower power (0.257). Its validity has no theoretical basis under shift. A plausible explanation, which we did not test directly, is that GBLUP shrinks the predictions of weakly related candidates more strongly than those of calibration lines from the training groups, which makes the candidates' p-values conservative; consistent with this, the FDR of shared calibration roughly doubled with a kernel model in the score-model experiment below.

### Error within a particular new group

Marginal control averages over which group happens to be new. Within individual groups the error varied widely (Figure 5). Among 360 group-specific evaluations, the FDR of LGO-CS exceeded α = 0.2 in 19.7% of groups (confidence interval entirely above α in 16.4%), with a 90th percentile of 0.371; the corresponding figures were 18.9% for shared calibration and 45.0% for RM-CS. An exploratory analysis of the development data shows which groups are affected (Figure 4B; 698 group-specific evaluations). The group-level FDR of every conformal rule increased with the phenotypic mean of the new group relative to the remaining lines (Spearman ρ = 0.50 for LGO-CS, 0.53 for shared calibration and 0.43 for RM-CS). For LGO-CS the mean group-level FDR was 0.030, 0.081 and 0.197 in the lower, middle and upper thirds of the mean shift, and the share of groups above α rose from 5% to 14% and 39%. Relatedness to the remaining lines was a much weaker correlate (ρ = -0.02, p = 0.66; in a joint regression, 0.027 per standard deviation of relatedness, 95% CI 0.010–0.043, against 0.067 per standard deviation of mean shift). The mean shift is not observable before phenotyping, so this analysis explains failures rather than predicting them. A likely explanation, consistent with but not proven by this analysis, is that in a group whose mean is high the lines that are not superior lie just below the threshold and receive predictions similar to those of the superior lines, whereas the non-superior calibration lines, drawn from groups of average merit, lie mostly far below it. Calibration then understates how often a non-superior candidate of such a group is predicted above the others. Truncation showed the reverse pattern (ρ = -0.75), because a fixed share of a low-mean group must be advanced regardless of how few of its lines are superior. Bayesian FDR stayed below α in almost all groups because it selected almost nothing.

Phenotyping a few lines of the new group and using only them for calibration restores exchangeability. With m = 10 phenotyped lines the group-level FDR exceeded α in 0.0% of 218 groups and with m = 20 in 1.5% of 136, at a power of 0.079 and 0.098, against 0.217 for LGO-CS without local phenotypes. A per-group guarantee is therefore achievable, but at the cost of most of the power. The comparison is not fully matched: local calibration was evaluated only in groups large enough to spare 10 or 20 lines, and on the remaining lines of each group.

### Score model

On the development data (Supplementary Table S1; 11 of 18 planned dataset × trait units completed at the time of writing, Supplementary Methods S2), the choice of score model barely changed the behaviour of conformal selection under random splits: RM-CS had FDRs of 0.119, 0.114 and 0.127 with GBLUP, RKHS and LightGBM at α = 0.2. Under new-group shift the model mattered. With the Gaussian-kernel RKHS model RM-CS reached an FDR of 0.355, compared with 0.175 for GBLUP and 0.168 for LightGBM, and shared calibration rose from 0.077 with GBLUP to 0.144 with RKHS. Truncation was poor with every model (0.632–0.657). This experiment was run before the amendment and did not include LGO-CS.

### Phenotype versus genetic value

The guarantee of conformal selection refers to the observed phenotype, whereas a breeder wants lines with superior genetic value. In semi-synthetic data built on the real genotypes (E5), FDR measured against genetic values was lower than FDR measured against phenotypes under random splits, by roughly the same absolute margin at every heritability but by the largest relative margin at low heritability (Figure 6A): for RM-CS at α = 0.2 and h² = 0.2 the two were 0.032 and 0.062, and at h² = 0.8 0.102 and 0.142 (means over the two genetic architectures). Under new-group shift both were close to α at every heritability, the phenotypic FDR at or above it and the genetic FDR mostly just below it (genetic 0.171–0.206, phenotypic 0.200–0.229 across settings; Figure 6B), in line with the RM-CS failure on real traits. A phenotype-level FDR bound therefore also bounds, conservatively, the error on genetic merit when calibration is valid, but does not compensate for invalid calibration.

### Computation

All rules are inexpensive once the score model is fitted. A full replicate of E1 or E2, comprising model fitting, all rules and all α and q levels, took a median of 0.02 s on a 4-core CPU (maximum 0.4 s). LGO-CS requires K = 10 GBLUP fits instead of one, which is negligible at these population sizes.

## Discussion

The central finding is that the error of a genomic selection decision can be controlled at a chosen level, but only with a calibration design that matches how candidates differ from the training population, and only on average over new groups. Truncation selection advanced lists of which about half (0.513) were not truly superior when candidates resembled the training population and about two thirds (0.680) when they came from a new genetic group. Pooled over nine species, leave-group-out cross-conformal selection kept the FDR at 0.121 for a target of 0.2 (individual datasets ranged more widely, Figure 3, and 5.6% of dataset × trait × grouping units had an interval above the target, just over the pre-registered 5% allowance) while finding 0.312 of the superior candidates, against 0.036 for the Bayesian FDR rule built on the same GBLUP model. The rule we originally proposed, a split that reserves whole groups for calibration, did not reach the target (0.214), and we report it as a failed pre-registered hypothesis.

### Why the calibration design matters

Conformal selection is exact when calibration and candidate lines are exchangeable (Jin and Candès, 2023). Under random splits with re-drawn candidates this held: no development unit violated the criterion, and on the locked datasets no conformal unit did either. When the candidate cohort was held fixed, as for the locked lines of the development datasets, 14.3% (RM-CS) and 17.5% (LGO-CS) of units exceeded α, a reminder that the guarantee is not conditional on the cohort at hand. A new genetic group breaks exchangeability in two ways. Its lines are less related to the training set, so their predictions are shrunk more and their errors are larger (Habier et al., 2007; Clark et al., 2012; Pszczola et al., 2012), and the group has its own mean, which the model captures only in part. Holding out whole groups for calibration addresses the first problem in principle, because calibration lines are then as unrelated to the training set as the candidates. It fails in practice because the calibration set contains too few groups for their group effects to average out; the FDR of this design fell from 0.253 to 0.152 as the number of genetic clusters rose from five to twenty. Cross-conformal calibration over all groups uses every non-candidate group once and removes that dependence. The price is the finite-sample guarantee: like jackknife+ and CV+ intervals (Barber et al., 2021), cross-conformal p-values are not exactly valid, and we can only report that the empirical FDR met the criterion in the pooled analysis and narrowly missed its unit-level part for genetic clusters and rice subpopulations.

Calibrating on random lines of the training groups was also valid on average, despite having no guarantee under shift, and its power was lower than that of LGO-CS (0.257 against 0.312). Its validity appears to depend on the score model. With GBLUP it was conservative, plausibly because GBLUP shrinks weakly related candidates more than the related calibration lines, but its FDR rose from 0.077 to 0.144 with a Gaussian-kernel model on the development data. We would not rely on it with models whose predictions are not shrunk by relatedness.

### Marginal versus group-level error

A breeder evaluating one new set of crosses does not experience the average over groups; they experience their own group. Within individual groups, LGO-CS exceeded the target in 19.7% of cases, and the exploratory analysis indicates which ones: groups whose phenotypic mean lies above that of the reference lines. This is the situation breeders hope for, a promising new population, and it is where the error is highest (0.197 on average in the upper third of mean shifts on development data). The mechanism is not specific to genomics. Hierarchical conformal methods (Lee and Ren, 2025) target exactly this structure, but they require labelled lines from the groups in question. Our local-calibration experiment shows the cost of that route in breeding terms: phenotyping 10 or 20 lines of the new group gave a per-group guarantee (0.0% and 1.5% of groups above α) at a power of 0.079 to 0.098, less than half of what LGO-CS achieved without them. Between these extremes lie designs that combine a few local phenotypes with the historical calibration lines; they are a natural next step.

### Comparison with model-based uncertainty

The Bayesian FDR rule and the one-sided interval were valid but selected almost nothing under shift (power 0.036 and 0.028). This contrasts with their behaviour under random splits, where they were close to conformal selection in both FDR and power, and indicates that the GBLUP predictive variance of a weakly related candidate overstates the uncertainty about whether it exceeds the threshold. Prediction error variances are routinely used to choose training sets (Rincent et al., 2012) and to report reliabilities, and our results suggest that they should not be used unchecked as a decision criterion for material from new groups. Conformal selection uses the same predictions but calibrates their errors empirically, which is why it kept most of the power.

### Phenotype, genetic value and heritability

The conformal guarantee concerns phenotypes, whereas breeding value is the target. In the semi-synthetic experiment the FDR measured on genetic values was lower than that measured on phenotypes under random splits at every heritability (0.032 against 0.062 at h² = 0.2, 0.102 against 0.142 at h² = 0.8). A phenotype-level bound is therefore conservative for genetic merit when calibration is valid. It is not a remedy for invalid calibration: under new-group shift the phenotypic FDR of the split rule sat at or above the target at every heritability and the genetic FDR just below it (0.171–0.206). This experiment did not include LGO-CS.

### Practical use

The rules studied here require only a fitted score model and phenotyped historical lines, and a replicate including model fitting and all rules took a median of 0.02 s. A programme could report, alongside a list of advanced lines, the FDR level at which the list was produced, and choose that level according to the cost of advancing an inferior line, which differs between early-generation screening and the choice of parents. Where candidates come from material unlike the training population, cross-conformal calibration over groups is the safer choice; where a single new population with a high expected mean is evaluated, a few local phenotypes are needed for a group-level statement. Empty selections were frequent at strict levels (82% of LGO-CS selections at α = 0.1), which is the honest answer when the data do not support any line with the required confidence; breeders who must advance a fixed number can still use the conformal p-values to rank candidates and report the estimated error of the chosen list.

### Limitations

Several limitations bound these conclusions. First, LGO-CS was added by an amendment after development results showed the failure of the split rule; it was fixed before the release, but it is not the rule we set out to test, its validity rests on empirical evidence rather than a proof, at α = 0.2 it narrowly missed the unit-level part of the criterion overall (5.6% of units against an allowance of 5%) and for genetic clusters and rice subpopulations, although it met it at α = 0.1, and its predicted power advantage over the split rule did not materialise. Second, superiority was defined on observed phenotypes relative to a training-population quantile; with a different definition, for example relative to the candidates' own distribution, the truncation error would be smaller by construction. Third, most new-group units (110 of 126) came from the locked lines of the development datasets, with small candidate sets, and among the locked datasets barley and soybean contributed only two traits each and pig and oyster one; the dataset-level bootstrap widened the power intervals accordingly, although it did not change any validity verdict. Fourth, groups other than rice subpopulations and pine families were k-means clusters, which are a proxy for, not a record of, breeding history; temporal validation across breeding cycles was not possible with these data. Fifth, the score-model comparison was run on development data only, without LGO-CS, and with 20 rather than the pre-registered 50 partitions. Finally, the mechanism analysis of group-level failures is exploratory and was done on development data only.

### Conclusion

Selecting genomically predicted lines by truncation gives no control over how many advanced lines are truly superior, and under realistic shift most are not. Conformal selection provides that control when calibration is designed for the shift: cross-conformal calibration over genetic groups kept the pooled FDR below a 20% target across nine public datasets, with far more power than a model-based Bayesian rule, while a simple group split did not, although slightly more dataset and trait combinations than the pre-registered allowance had an error above the target. The guarantee is an average over groups; for an individual high-performing new population, a small number of local phenotypes is required.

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

The author(s) declare that generative AI was used in the creation of this manuscript. Claude Code (Anthropic; model and version: [to be completed by the authors]) was used to search and screen the literature, write and run the analysis code, generate the tables and figures from the result files, and draft and revise the text. Every number in the article is read by a script from machine-generated result files, and every reference was checked against Crossref or arXiv metadata. The authors reviewed and edited all content, verified the analyses, citations and conclusions, and take full responsibility for the article.

## Acknowledgements

We thank the authors of the original studies and of the EasyGeSe collection for making their data publicly available. Generative AI use is described in the Generative AI statement.

## Supplementary material

The Supplementary Material for this article (Supplementary Methods S1–S2, Supplementary Results S1 and Supplementary Tables S1–S6) is provided as a separate file.

## References

Aguate, F., Watson, M., Neelam, H., Deng, Y., Dekkers, J., Steibel, J. (2026). G2P datasets: a hub for genomic datasets for predictive modeling in plants and animals. *G3: Genes, Genomes, Genetics* 16, jkag001. doi: 10.1093/g3journal/jkag001

Alagarasan, G., Jighly, A., Garg, V., Akinlade, O., Dillon, N., Ali, A. (2026). Evolutionary structure constrains genomic prediction accuracy more than model complexity in mango ( Mangifera indica L.). *G3: Genes, Genomes, Genetics* 16, jkag124. doi: 10.1093/g3journal/jkag124

Auinger, H., Schönleben, M., Lehermeier, C., Schmidt, M., Korzun, V., Geiger, H. (2016). Model training across multiple breeding cycles significantly improves genomic prediction accuracy in rye (Secale cereale L.). *Theoretical and Applied Genetics* 129, 2043-2053. doi: 10.1007/s00122-016-2756-5

Azodi, C., Bolger, E., McCarren, A., Roantree, M., de los Campos, G., Shiu, S. (2019). Benchmarking Parametric and Machine Learning Models for Genomic Prediction of Complex Traits. *G3 Genes|Genomes|Genetics* 9, 3691-3702. doi: 10.1534/g3.119.400498

Bai, T., Tang, P., Xu, Y., Svetnik, V., Yang, B., Khalili, A. (2025). Conformal Selection for Efficient and Accurate Compound Screening in Drug Discovery. *Journal of Chemical Information and Modeling* 65, 13070-13085. doi: 10.1021/acs.jcim.5c01633

Bai, T., Zhao, Y., Yu, X., Yang, A. Y. (2025). Multivariate Conformal Selection. *Proceedings of the 42nd International Conference on Machine Learning (PMLR)* 267, 2535-2559. arXiv:2505.00917

Barber, R., Candès, E., Ramdas, A., Tibshirani, R. (2021). Predictive inference with the jackknife+. *The Annals of Statistics* 49, 486-507. doi: 10.1214/20-AOS1965

Benjamini, Y., Hochberg, Y. (1995). Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. *Journal of the Royal Statistical Society Series B: Statistical Methodology* 57, 289-300. doi: 10.1111/j.2517-6161.1995.tb02031.x

Blondel, M., Onogi, A., Iwata, H., Ueda, N. (2015). A Ranking Approach to Genomic Selection. *PLOS ONE* 10, e0128570. doi: 10.1371/journal.pone.0128570

Boger, R., Chithrananda, S., Angelopoulos, A., Yoon, P., Jordan, M., Doudna, J. (2025). Functional protein mining with conformal guarantees. *Nature Communications* 16, 85. doi: 10.1038/s41467-024-55676-y

Clark, S., Hickey, J., Daetwyler, H., van der Werf, J. (2012). The importance of information on relatives for the prediction of genomic breeding values and the implications for the makeup of reference data sets in livestock breeding schemes. *Genetics Selection Evolution* 44, 4. doi: 10.1186/1297-9686-44-4

Crossa, J., Pérez-Rodríguez, P., Cuevas, J., Montesinos-López, O., Jarquín, D., de los Campos, G. (2017). Genomic Selection in Plant Breeding: Methods, Models, and Perspectives. *Trends in Plant Science* 22, 961-975. doi: 10.1016/j.tplants.2017.08.011

Diaz, S., Ariza-Suarez, D., Izquierdo, P., Lobaton, J., de la Hoz, J., Acevedo, F. (2020). Genetic mapping for agronomic traits in a MAGIC population of common bean (Phaseolus vulgaris L.) under drought conditions. *BMC Genomics* 21, 799. doi: 10.1186/s12864-020-07213-6

Gogna, A., Schulthess, A., Röder, M., Ganal, M., Reif, J. (2022). Gabi wheat a panel of European elite lines as central stock for wheat genetic research. *Scientific Data* 9, 538. doi: 10.1038/s41597-022-01651-5

Gonzalez, M., Zhao, Y., Jiang, Y., Stein, N., Habekuss, A., Reif, J. (2021). Genomic prediction models trained with historical records enable populating the German ex situ genebank bio-digital resource center of barley (Hordeum sp.) with information on resistances to soilborne barley mosaic viruses. *Theoretical and Applied Genetics* 134, 2181-2196. doi: 10.1007/s00122-021-03815-0

Guo, Z., Tucker, D., Basten, C., Gandhi, H., Ersoz, E., Guo, B. (2014). The impact of population structure on genomic prediction in stratified populations. *Theoretical and Applied Genetics* 127, 749-762. doi: 10.1007/s00122-013-2255-x

Habier, D., Fernando, R., Dekkers, J. (2007). The Impact of Genetic Relationship Information on Genome-Assisted Breeding Values. *Genetics* 177, 2389-2397. doi: 10.1534/genetics.107.081190

Habier, D., Tetens, J., Seefried, F., Lichtner, P., Thaller, G. (2010). The impact of genetic relationship information on genomic breeding values in German Holstein cattle. *Genetics Selection Evolution* 42, 5. doi: 10.1186/1297-9686-42-5

Haile, T., Heidecker, T., Wright, D., Neupane, S., Ramsay, L., Vandenberg, A. (2020). Genomic selection for lentil breeding: Empirical evidence. *The Plant Genome* 13, e20002. doi: 10.1002/tpg2.20002

Hou, K., Xu, Z., Ding, Y., Mandla, R., Shi, Z., Boulier, K. (2024). Calibrated prediction intervals for polygenic scores across diverse contexts. *Nature Genetics* 56, 1386-1396. doi: 10.1038/s41588-024-01792-w

Jin, Y., Candès, E. J. (2023). Selection by Prediction with Conformal p-values. *Journal of Machine Learning Research* 24, 1-41. arXiv:2210.01408

Jin, Y., Candès, E. (2025). Model-free selective inference under covariate shift via weighted conformal p-values. *Biometrika* 113, asaf066. doi: 10.1093/biomet/asaf066

Jin, Y., Huang, K., Diamant, N., Buchholz, K., Rutherford, S., Skelton, N. (2026). TxConformal: Controlling False Discoveries in AI-Driven Therapeutic Discovery. *openRxiv*. doi: 10.64898/2026.04.27.721076 [Preprint]

Kaler, A., Ray, J., Schapaugh, W., King, C., Purcell, L. (2017). Genome-wide association mapping of canopy wilting in diverse soybean genotypes. *Theoretical and Applied Genetics* 130, 2203-2217. doi: 10.1007/s00122-017-2951-z

Kang, H., Zaitlen, N., Wade, C., Kirby, A., Heckerman, D., Daly, M. (2008). Efficient Control of Population Structure in Model Organism Association Mapping. *Genetics* 178, 1709-1723. doi: 10.1534/genetics.107.080101

Lee, Y., Ren, Z. (2025). Selection from Hierarchical Data with Conformal e-values. *arXiv preprint (stat.ME)*. arXiv:2501.02514 [Preprint]

Lehermeier, C., Krämer, N., Bauer, E., Bauland, C., Camisan, C., Campo, L. (2014). Usefulness of Multiparental Populations of Maize ( Zea mays L.) for Genome-Based Prediction. *Genetics* 198, 3-16. doi: 10.1534/genetics.114.161943

McCarty, A., Allen, S., Plough, L. (2022). Genome-wide analysis of acute low salinity tolerance in the eastern oyster Crassostrea virginica and potential of genomic selection for trait improvement. *G3 Genes|Genomes|Genetics* 12, jkab368. doi: 10.1093/g3journal/jkab368

Meuwissen, T., Hayes, B., Goddard, M. (2001). Prediction of Total Genetic Value Using Genome-Wide Dense Marker Maps. *Genetics* 157, 1819-1829. doi: 10.1093/genetics/157.4.1819

Michel, S., Ametz, C., Gungor, H., Epure, D., Grausgruber, H., Löschenberger, F. (2016). Genomic selection across multiple breeding cycles in applied bread wheat breeding. *Theoretical and Applied Genetics* 129, 1179-1189. doi: 10.1007/s00122-016-2694-2

Montesinos-López, A., Montesinos-López, O., Ramos-Pulido, S., Mosqueda-González, B., Guerrero-Arroyo, E., Crossa, J. (2025). Artificial intelligence meets genomic selection: comparing deep learning and GBLUP across diverse plant datasets. *Frontiers in Genetics* 16, 1568705. doi: 10.3389/fgene.2025.1568705

Montesinos-López, O., Crossa, J., Karaikal, S., Ornella, L., Martínez-Regalado, J., Murillo-Ávalos, C. (2026). Statistics and data science unlock the predictive power of quantitative genetics. *Frontiers in Plant Science* 17, 1870471. doi: 10.3389/fpls.2026.1870471

Montesinos-López, O., Kismiantini, Alemu, A., Montesinos-López, A., Montesinos-López, J., Crossa, J. (2025). Balancing Sensitivity and Specificity Enhances Top and Bottom Ranking in Genomic Prediction of Cultivars. *Plants* 14, 308. doi: 10.3390/plants14030308

Montesinos-López, O., Kismiantini, Montesinos-López, A. (2023). Two simple methods to improve the accuracy of the genomic selection methodology. *BMC Genomics* 24, 220. doi: 10.1186/s12864-023-09294-5

Montesinos-López, O., Montesinos-López, A., Pérez-Rodríguez, P., Barrón-López, J., Martini, J., Fajardo-Flores, S. (2021). A review of deep learning applications for genomic selection. *BMC Genomics* 22, 19. doi: 10.1186/s12864-020-07319-x

Müller, P., Parmigiani, G., Robert, C., Rousseau, J. (2004). Optimal Sample Size for Multiple Testing. *Journal of the American Statistical Association* 99, 990-1001. doi: 10.1198/016214504000001646

Pérez, P., de los Campos, G. (2014). Genome-Wide Regression and Prediction with the BGLR Statistical Package. *Genetics* 198, 483-495. doi: 10.1534/genetics.114.164442

Pszczola, M., Strabel, T., Mulder, H., Calus, M. (2012). Reliability of direct genomic values for animals with different relationships within and to the reference population. *Journal of Dairy Science* 95, 389-400. doi: 10.3168/jds.2011-4338

Quesada-Traver, C., Ariza-Suarez, D., Studer, B., Yates, S. (2025). EasyGeSe – a resource for benchmarking genomic prediction methods. *BMC Genomics* 26, 953. doi: 10.1186/s12864-025-12129-0

Resende, M., Muñoz, P., Resende, M., Garrick, D., Fernando, R., Davis, J. (2012). Accuracy of Genomic Selection Methods in a Standard Data Set of Loblolly Pine (Pinus taedaL.). *Genetics* 190, 1503-1510. doi: 10.1534/genetics.111.137026

Riedelsheimer, C., Endelman, J., Stange, M., Sorrells, M., Jannink, J., Melchinger, A. (2013). Genomic Predictability of Interconnected Biparental Maize Populations. *Genetics* 194, 493-503. doi: 10.1534/genetics.113.150227

Rincent, R., Laloë, D., Nicolas, S., Altmann, T., Brunel, D., Revilla, P. (2012). Maximizing the Reliability of Genomic Selection by Optimizing the Calibration Set of Reference Individuals: Comparison of Methods in Two Diverse Groups of Maize Inbreds (Zea maysL.). *Genetics* 192, 715-728. doi: 10.1534/genetics.112.141473

Rio, S., Akdemir, D., Carvalho, T., Sánchez, J. (2022). Assessment of genomic prediction reliability and optimization of experimental designs in multi-environment trials. *Theoretical and Applied Genetics* 135, 405-419. doi: 10.1007/s00122-021-03972-2

Sun, J., Zhang, X., You, X., Montesinos-López, O., Montesinos-López, A., Crossa, J. (2026). Bayesian neural networks for genomic prediction: uncertainty quantification and SNP interpretation with SHAP and GWAS. *Theoretical and Applied Genetics* 139, 29. doi: 10.1007/s00122-025-05127-z

Tibshirani, R. J., Barber, R. F., Candes, E. J., Ramdas, A. (2019). Conformal Prediction Under Covariate Shift. *Advances in Neural Information Processing Systems* 32. arXiv:1904.06019

VanRaden, P. (2008). Efficient Methods to Compute Genomic Predictions. *Journal of Dairy Science* 91, 4414-4423. doi: 10.3168/jds.2007-0980

Villar-Hernández, B. J., Pérez-Elizalde, S., Crossa, J., Pérez-Rodríguez, P., Toledo, F. H., Burgueño, J. (2018). A Bayesian Decision Theory Approach for Genomic Selection. *G3: Genes|Genomes|Genetics* 8, 3019-3037. doi: 10.1534/g3.118.200430

Wang, X., Yan, J. (2026). Selection-aware metrics provide complementary decision-level information in plant genomic prediction. *Frontiers in Plant Science* 17, 1951182. doi: 10.3389/fpls.2026.1951182

Werner, C., Gaynor, R., Gorjanc, G., Hickey, J., Kox, T., Abbadi, A. (2020). How Population Structure Impacts Genomic Selection Accuracy in Cross-Validation: Implications for Practical Breeding. *Frontiers in Plant Science* 11, 592977. doi: 10.3389/fpls.2020.592977

Xie, L., Qin, J., Rao, L., Tang, X., Cui, D., Chen, L. (2021). Accurate prediction and genome‐wide association analysis of digital intramuscular fat content in longissimus muscle of pigs. *Animal Genetics* 52, 633-644. doi: 10.1111/age.13121

Xu, C., Ganesh, S., Zhou, X. (2025). Statistical construction of calibrated prediction intervals for polygenic score-based phenotype prediction. *Nature Genetics* 57, 2891-2900. doi: 10.1038/s41588-025-02360-6

Zhao, K., Tung, C., Eizenga, G., Wright, M., Ali, M., Price, A. (2011). Genome-wide association mapping reveals a rich genetic architecture of complex traits in Oryza sativa. *Nature Communications* 2, 467. doi: 10.1038/ncomms1467

## Figure captions

**Figure 1.** Calibration designs for conformal selection when candidates come from a new genetic group. Each column is a genetic group (G1–G6) of phenotyped historical lines; "new" is the group whose lines are candidates. **(A)** Shared calibration (CS-shared): calibration lines are a random subset of lines from the training groups; G5 and G6 are left out so that the training set has the same size as in (B). **(B)** Relationship-matched split (RM-CS): whole groups are held out for calibration, so calibration lines are as unrelated to the training set as the candidates are. **(C)** Leave-group-out cross-conformal selection (LGO-CS): groups are divided into K folds; each fold is predicted by a model fitted without it and serves as calibration for that model, so every phenotyped line is used for both training and calibration. The schematic shows one of the K folds.

**Figure 2.** Realised false discovery rate (FDR) against the target level α for random candidates **(A)** and for candidates from a new genetic group **(B)**, locked data, superiority defined as the top 20% of the training population (q = 0.2). Points are means over dataset × trait × grouping units; error bars are 95% bootstrap confidence intervals over units (2,000 resamples). Panel B pools the three groupings (genetic clusters, rice subpopulations, pine families). The dashed line marks FDR = α; a rule controls the FDR where its points lie on or below the line. Truncation selection of the top 20% of candidates and the plug-in rule do not depend on α; the FDR of truncation is printed because it lies outside the plotted range.

**Figure 3.** FDR **(A)** and power **(B)** by dataset in the new-genetic-group scenario at α = 0.2 and q = 0.2, locked data. Power is the share of truly superior candidates that were selected. Bars are means over the trait × grouping units of a dataset; error bars are 95% bootstrap confidence intervals over those units (absent where a dataset has one unit). The dashed line in (A) marks α. wheatG, rice and pine contribute their locked 20% of lines; barley, bean, lentil and soybean are locked plant datasets; pig and oyster are external non-plant datasets.

**Figure 4.** Development data (exploratory). **(A)** FDR of the conformal rules in the new-group scenario against the number of k-means genetic clusters used to define groups (5, 10, 20), α = 0.2; means over units with 95% bootstrap confidence intervals over units. **(B)** FDR within a single new group against that group's phenotypic mean relative to the remaining lines (in phenotypic standard deviations). Groups are binned into terciles of this shift; points are the mean group-level FDR within a tercile, plotted at the tercile's median shift, with normal-approximation 95% confidence intervals over groups. The dashed lines mark α.

**Figure 5.** Error and power within individual new genetic groups (experiment E3), locked data, α = 0.2, q = 0.2. Each box summarises the group-level FDR **(A)** or power **(B)** over target groups; one group-level value is the mean over 50 partitions of the remaining groups. Boxes show the median and interquartile range, whiskers extend to 1.5 times the interquartile range and dots are individual groups. "Local m = 10" and "Local m = 20" calibrate RM-CS on m randomly chosen phenotyped lines of the target group itself, with the remaining lines of that group as candidates; this restores exchangeability between calibration and candidates. The dashed line in (A) marks α.

**Figure 6.** FDR on observed phenotypes and on simulated genetic values (experiment E5, semi-synthetic, locked data). Real marker genotypes were combined with simulated genetic values from 100 random quantitative trait loci (circles) or from all markers (squares) and environmental noise giving heritability h² = 0.2, 0.5 or 0.8. RM-CS was applied at α = 0.2 to random candidates **(A)** and to candidates from a new genetic group **(B)**. "Truth = phenotype" counts a selected line as a false discovery when its phenotype is below the top-20% threshold; "truth = genetic" applies the same rule to its genetic value. Error bars are 95% cluster-bootstrap confidence intervals over datasets (2,000 resamples); markers are offset horizontally for legibility. The dashed line marks α.

## Tables

**Table1_datasets.** Datasets analysed (counts computed from the analysed lines; locked lines included only in the release scope).

| Dataset   | Role               |   Lines |   Markers (MAF ≥ 0.05) |   Traits analysed |   Near-duplicate pairs |
|:----------|:-------------------|--------:|-----------------------:|------------------:|-----------------------:|
| wheatG    | development        |     371 |                  12484 |                16 |                      3 |
| rice      | development        |     352 |                  25815 |                30 |                      1 |
| pine      | development        |     926 |                   3393 |                17 |                      0 |
| barley    | locked plant       |    1438 |                 176015 |                 2 |                   1033 |
| bean      | locked plant       |     444 |                  16654 |                 5 |                      0 |
| lentil    | locked plant       |     324 |                  23585 |                 5 |                     20 |
| soybean   | locked plant       |     346 |                  20449 |                 2 |                     60 |
| pig       | external non-plant |    1709 |                  37661 |                 1 |                      4 |
| oyster    | external non-plant |     372 |                  20713 |                 1 |                      1 |

**Table2_main.** False discovery rate (FDR) and power of selection rules, top-20% target (q = 0.2), GBLUP scores. Means over dataset × trait × grouping units; 95% CIs by bootstrap over units. Validity criterion: pooled FDR ≤ α, upper CI ≤ α + 0.02 and ≤ 5% of units with CI entirely above α. Truncation and plug-in do not depend on α.

| Scenario          |   α | Rule                                      | FDR [95% CI]         | Power [95% CI]       |   Sel. differential (SD) |   Empty selections |   Units | Meets validity criterion   |
|:------------------|----:|:------------------------------------------|:---------------------|:---------------------|-------------------------:|-------------------:|--------:|:---------------------------|
| Random split      | 0.1 | LGO-CS (cross-conformal, leave-group-out) | 0.045 [0.025, 0.070] | 0.076 [0.042, 0.115] |                     0.32 |               0.78 |      79 | no                         |
| Random split      | 0.1 | RM-CS (relationship-matched split)        | 0.030 [0.020, 0.040] | 0.068 [0.038, 0.103] |                     0.21 |               0.85 |      79 | no                         |
| Random split      | 0.1 | Relatedness-weighted BH                   | 0.025 [0.017, 0.035] | 0.063 [0.033, 0.100] |                     0.19 |               0.87 |      79 | yes                        |
| Random split      | 0.1 | Relatedness-weighted CS (pruned)          | 0.022 [0.015, 0.031] | 0.056 [0.029, 0.088] |                     0.17 |               0.88 |      79 | yes                        |
| Random split      | 0.1 | CS, standardised-margin score             | 0.030 [0.021, 0.041] | 0.068 [0.037, 0.105] |                     0.21 |               0.85 |      79 | no                         |
| Random split      | 0.1 | Bayesian FDR (GBLUP)                      | 0.037 [0.023, 0.053] | 0.074 [0.043, 0.113] |                     0.44 |               0.73 |      79 | no                         |
| Random split      | 0.1 | One-sided interval (GBLUP)                | 0.028 [0.015, 0.044] | 0.047 [0.026, 0.073] |                     0.47 |               0.73 |      79 | no                         |
| Random split      | 0.1 | Plug-in (ŷ > c)                           | 0.298 [0.259, 0.340] | 0.271 [0.220, 0.324] |                     0.88 |               0.19 |      79 | no                         |
| Random split      | 0.1 | Truncation (top 20%)                      | 0.513 [0.472, 0.553] | 0.507 [0.472, 0.540] |                     0.84 |               0    |      79 | no                         |
| Random split      | 0.2 | LGO-CS (cross-conformal, leave-group-out) | 0.097 [0.069, 0.128] | 0.157 [0.110, 0.208] |                     0.52 |               0.62 |      79 | no                         |
| Random split      | 0.2 | RM-CS (relationship-matched split)        | 0.117 [0.096, 0.141] | 0.167 [0.123, 0.213] |                     0.47 |               0.62 |      79 | no                         |
| Random split      | 0.2 | Relatedness-weighted BH                   | 0.105 [0.084, 0.129] | 0.158 [0.116, 0.202] |                     0.43 |               0.65 |      79 | no                         |
| Random split      | 0.2 | Relatedness-weighted CS (pruned)          | 0.087 [0.070, 0.106] | 0.136 [0.097, 0.180] |                     0.37 |               0.71 |      79 | no                         |
| Random split      | 0.2 | CS, standardised-margin score             | 0.116 [0.095, 0.141] | 0.167 [0.124, 0.213] |                     0.47 |               0.62 |      79 | no                         |
| Random split      | 0.2 | Bayesian FDR (GBLUP)                      | 0.085 [0.061, 0.111] | 0.138 [0.092, 0.189] |                     0.55 |               0.61 |      79 | no                         |
| Random split      | 0.2 | One-sided interval (GBLUP)                | 0.057 [0.038, 0.077] | 0.086 [0.057, 0.119] |                     0.61 |               0.61 |      79 | yes                        |
| Random split      | 0.2 | Plug-in (ŷ > c)                           | 0.298 [0.258, 0.338] | 0.271 [0.216, 0.324] |                     0.88 |               0.19 |      79 | no                         |
| Random split      | 0.2 | Truncation (top 20%)                      | 0.513 [0.471, 0.551] | 0.507 [0.470, 0.541] |                     0.84 |               0    |      79 | no                         |
| New genetic group | 0.1 | LGO-CS (cross-conformal, leave-group-out) | 0.048 [0.039, 0.057] | 0.173 [0.144, 0.200] |                     0.13 |               0.82 |     126 | yes                        |
| New genetic group | 0.1 | RM-CS (relationship-matched split)        | 0.132 [0.122, 0.143] | 0.235 [0.209, 0.260] |                     0.11 |               0.75 |     126 | no                         |
| New genetic group | 0.1 | CS, shared calibration                    | 0.048 [0.043, 0.054] | 0.129 [0.109, 0.150] |                     0.07 |               0.87 |     126 | yes                        |
| New genetic group | 0.1 | Relatedness-weighted BH                   | 0.118 [0.108, 0.128] | 0.215 [0.190, 0.241] |                     0.1  |               0.77 |     126 | no                         |
| New genetic group | 0.1 | Relatedness-weighted CS (pruned)          | 0.102 [0.093, 0.112] | 0.196 [0.173, 0.220] |                     0.09 |               0.8  |     126 | no                         |
| New genetic group | 0.1 | CS, standardised-margin score             | 0.131 [0.121, 0.141] | 0.229 [0.206, 0.254] |                     0.1  |               0.75 |     126 | no                         |
| New genetic group | 0.1 | Bayesian FDR (GBLUP)                      | 0.002 [0.001, 0.003] | 0.015 [0.009, 0.023] |                     0.02 |               0.98 |     126 | yes                        |
| New genetic group | 0.1 | One-sided interval (GBLUP)                | 0.002 [0.001, 0.003] | 0.012 [0.007, 0.018] |                     0.03 |               0.98 |     126 | yes                        |
| New genetic group | 0.1 | Plug-in (ŷ > c)                           | 0.094 [0.080, 0.107] | 0.132 [0.108, 0.156] |                     0.16 |               0.77 |     126 | no                         |
| New genetic group | 0.1 | Truncation (top 20%)                      | 0.680 [0.660, 0.701] | 0.324 [0.302, 0.346] |                     0.42 |               0    |     126 | no                         |
| New genetic group | 0.2 | LGO-CS (cross-conformal, leave-group-out) | 0.121 [0.107, 0.136] | 0.312 [0.273, 0.351] |                     0.17 |               0.71 |     126 | no                         |
| New genetic group | 0.2 | RM-CS (relationship-matched split)        | 0.214 [0.202, 0.227] | 0.350 [0.321, 0.381] |                     0.15 |               0.63 |     126 | no                         |
| New genetic group | 0.2 | CS, shared calibration                    | 0.124 [0.114, 0.135] | 0.257 [0.230, 0.288] |                     0.1  |               0.75 |     126 | yes                        |
| New genetic group | 0.2 | Relatedness-weighted BH                   | 0.205 [0.193, 0.218] | 0.336 [0.308, 0.366] |                     0.14 |               0.64 |     126 | no                         |
| New genetic group | 0.2 | Relatedness-weighted CS (pruned)          | 0.184 [0.172, 0.196] | 0.314 [0.285, 0.343] |                     0.13 |               0.67 |     126 | no                         |
| New genetic group | 0.2 | CS, standardised-margin score             | 0.213 [0.201, 0.226] | 0.347 [0.319, 0.377] |                     0.14 |               0.63 |     126 | no                         |
| New genetic group | 0.2 | Bayesian FDR (GBLUP)                      | 0.008 [0.005, 0.010] | 0.036 [0.024, 0.049] |                     0.05 |               0.95 |     126 | yes                        |
| New genetic group | 0.2 | One-sided interval (GBLUP)                | 0.006 [0.004, 0.008] | 0.028 [0.018, 0.038] |                     0.05 |               0.95 |     126 | yes                        |
| New genetic group | 0.2 | Plug-in (ŷ > c)                           | 0.094 [0.080, 0.107] | 0.132 [0.108, 0.156] |                     0.16 |               0.77 |     126 | yes                        |
| New genetic group | 0.2 | Truncation (top 20%)                      | 0.680 [0.661, 0.700] | 0.324 [0.301, 0.347] |                     0.42 |               0    |     126 | no                         |

**Table3_paired.** Paired power comparisons (same partitions). Unit = dataset × trait × grouping; per-unit mean paired difference; Wilcoxon signed-rank test across units; Holm correction over the pre-registered family.

| Scenario          |   α | Comparison (power)   |   Units | Median paired difference [95% CI]   |   Wilcoxon p |   Holm-adjusted p |
|:------------------|----:|:---------------------|--------:|:------------------------------------|-------------:|------------------:|
| Random split      | 0.1 | RM-CS vs bayesFDR    |      79 | 0.000 [0.000, 0.002]                |      0.54    |           1       |
| Random split      | 0.1 | RM-CS vs WCS-r       |      79 | 0.002 [0.000, 0.005]                |      8.2e-09 |           1.2e-07 |
| Random split      | 0.1 | RM-CS vs WBH-r       |      79 | 0.000 [0.000, 0.003]                |      1.8e-06 |           2.3e-05 |
| Random split      | 0.1 | RM-CS vs CS-z        |      79 | 0.000 [0.000, 0.000]                |      0.093   |           0.56    |
| Random split      | 0.1 | LGO-CS vs RM-CS      |      79 | 0.000 [-0.002, 0.000]               |      0.93    |           1       |
| Random split      | 0.1 | LGO-CS vs bayesFDR   |      79 | 0.000 [0.000, 0.000]                |      0.94    |           1       |
| Random split      | 0.2 | RM-CS vs bayesFDR    |      79 | 0.015 [0.006, 0.032]                |      0.0012  |           0.013   |
| Random split      | 0.2 | RM-CS vs WCS-r       |      79 | 0.015 [0.009, 0.030]                |      4.1e-13 |           7.7e-12 |
| Random split      | 0.2 | RM-CS vs WBH-r       |      79 | 0.005 [0.002, 0.007]                |      7.3e-09 |           1.2e-07 |
| Random split      | 0.2 | RM-CS vs CS-z        |      79 | 0.000 [0.000, 0.001]                |      0.65    |           1       |
| Random split      | 0.2 | LGO-CS vs RM-CS      |      79 | -0.008 [-0.015, -0.006]             |      0.0022  |           0.022   |
| Random split      | 0.2 | LGO-CS vs bayesFDR   |      79 | 0.000 [0.000, 0.001]                |      0.35    |           1       |
| New genetic group | 0.1 | RM-CS vs bayesFDR    |     126 | 0.194 [0.174, 0.233]                |      2e-22   |           5.3e-21 |
| New genetic group | 0.1 | RM-CS vs CS-shared   |     126 | 0.093 [0.080, 0.109]                |      1.7e-20 |           4.2e-19 |
| New genetic group | 0.1 | RM-CS vs WCS-r       |     126 | 0.029 [0.020, 0.035]                |      6.1e-18 |           1.3e-16 |
| New genetic group | 0.1 | RM-CS vs WBH-r       |     126 | 0.009 [0.003, 0.014]                |      3e-09   |           5e-08   |
| New genetic group | 0.1 | RM-CS vs CS-z        |     126 | 0.003 [0.000, 0.007]                |      4.4e-05 |           0.00053 |
| New genetic group | 0.1 | LGO-CS vs RM-CS      |     126 | -0.060 [-0.080, -0.035]             |      1.7e-08 |           2.4e-07 |
| New genetic group | 0.1 | LGO-CS vs bayesFDR   |     126 | 0.131 [0.090, 0.176]                |      2.1e-17 |           4.2e-16 |
| New genetic group | 0.2 | RM-CS vs bayesFDR    |     126 | 0.296 [0.267, 0.313]                |      2e-22   |           5.3e-21 |
| New genetic group | 0.2 | RM-CS vs CS-shared   |     126 | 0.074 [0.053, 0.094]                |      1.7e-18 |           3.6e-17 |
| New genetic group | 0.2 | RM-CS vs WCS-r       |     126 | 0.024 [0.018, 0.035]                |      1e-12   |           1.9e-11 |
| New genetic group | 0.2 | RM-CS vs WBH-r       |     126 | 0.002 [0.000, 0.008]                |      0.0044  |           0.031   |
| New genetic group | 0.2 | RM-CS vs CS-z        |     126 | 0.003 [0.000, 0.007]                |      0.0037  |           0.03    |
| New genetic group | 0.2 | LGO-CS vs RM-CS      |     126 | -0.029 [-0.062, 0.004]              |      0.0032  |           0.028   |
| New genetic group | 0.2 | LGO-CS vs bayesFDR   |     126 | 0.271 [0.218, 0.322]                |      5.1e-20 |           1.2e-18 |

**Table4_by_dataset.** New-genetic-group scenario by dataset, α = 0.2, q = 0.2.

| Dataset   | Rule                                      | FDR [95% CI]         |   Power |   Units |
|:----------|:------------------------------------------|:---------------------|--------:|--------:|
| barley    | CS, shared calibration                    | 0.098 [0.054, 0.141] |   0.099 |       2 |
| barley    | LGO-CS (cross-conformal, leave-group-out) | 0.117 [0.079, 0.156] |   0.068 |       2 |
| barley    | RM-CS (relationship-matched split)        | 0.216 [0.209, 0.223] |   0.154 |       2 |
| barley    | Bayesian FDR (GBLUP)                      | 0.000 [0.000, 0.000] |   0     |       2 |
| barley    | Truncation (top 20%)                      | 0.758 [0.736, 0.781] |   0.241 |       2 |
| bean      | CS, shared calibration                    | 0.101 [0.087, 0.114] |   0.096 |       5 |
| bean      | LGO-CS (cross-conformal, leave-group-out) | 0.100 [0.043, 0.148] |   0.135 |       5 |
| bean      | RM-CS (relationship-matched split)        | 0.162 [0.145, 0.186] |   0.153 |       5 |
| bean      | Bayesian FDR (GBLUP)                      | 0.027 [0.007, 0.048] |   0.019 |       5 |
| bean      | Truncation (top 20%)                      | 0.609 [0.546, 0.671] |   0.424 |       5 |
| lentil    | CS, shared calibration                    | 0.114 [0.105, 0.126] |   0.338 |       5 |
| lentil    | LGO-CS (cross-conformal, leave-group-out) | 0.115 [0.091, 0.141] |   0.331 |       5 |
| lentil    | RM-CS (relationship-matched split)        | 0.213 [0.171, 0.272] |   0.434 |       5 |
| lentil    | Bayesian FDR (GBLUP)                      | 0.023 [0.019, 0.030] |   0.092 |       5 |
| lentil    | Truncation (top 20%)                      | 0.725 [0.697, 0.746] |   0.259 |       5 |
| oyster    | CS, shared calibration                    | 0.156 [0.156, 0.156] |   0.213 |       1 |
| oyster    | LGO-CS (cross-conformal, leave-group-out) | 0.269 [0.269, 0.269] |   0.437 |       1 |
| oyster    | RM-CS (relationship-matched split)        | 0.230 [0.230, 0.230] |   0.307 |       1 |
| oyster    | Bayesian FDR (GBLUP)                      | 0.000 [0.000, 0.000] |   0     |       1 |
| oyster    | Truncation (top 20%)                      | 0.675 [0.675, 0.675] |   0.231 |       1 |
| pig       | CS, shared calibration                    | 0.027 [0.027, 0.027] |   0.034 |       1 |
| pig       | LGO-CS (cross-conformal, leave-group-out) | 0.175 [0.175, 0.175] |   0.108 |       1 |
| pig       | RM-CS (relationship-matched split)        | 0.182 [0.182, 0.182] |   0.164 |       1 |
| pig       | Bayesian FDR (GBLUP)                      | 0.000 [0.000, 0.000] |   0     |       1 |
| pig       | Truncation (top 20%)                      | 0.754 [0.754, 0.754] |   0.235 |       1 |
| pine      | CS, shared calibration                    | 0.105 [0.089, 0.121] |   0.326 |      34 |
| pine      | LGO-CS (cross-conformal, leave-group-out) | 0.121 [0.102, 0.139] |   0.429 |      34 |
| pine      | RM-CS (relationship-matched split)        | 0.199 [0.185, 0.213] |   0.425 |      34 |
| pine      | Bayesian FDR (GBLUP)                      | 0.017 [0.011, 0.022] |   0.104 |      34 |
| pine      | Truncation (top 20%)                      | 0.616 [0.586, 0.643] |   0.458 |      34 |
| rice      | CS, shared calibration                    | 0.136 [0.121, 0.153] |   0.242 |      60 |
| rice      | LGO-CS (cross-conformal, leave-group-out) | 0.118 [0.095, 0.141] |   0.276 |      60 |
| rice      | RM-CS (relationship-matched split)        | 0.225 [0.205, 0.246] |   0.337 |      60 |
| rice      | Bayesian FDR (GBLUP)                      | 0.001 [0.000, 0.002] |   0.003 |      60 |
| rice      | Truncation (top 20%)                      | 0.704 [0.671, 0.737] |   0.262 |      60 |
| soybean   | CS, shared calibration                    | 0.097 [0.087, 0.107] |   0.105 |       2 |
| soybean   | LGO-CS (cross-conformal, leave-group-out) | 0.000 [0.000, 0.000] |   0     |       2 |
| soybean   | RM-CS (relationship-matched split)        | 0.205 [0.179, 0.231] |   0.172 |       2 |
| soybean   | Bayesian FDR (GBLUP)                      | 0.009 [0.000, 0.017] |   0.005 |       2 |
| soybean   | Truncation (top 20%)                      | 0.730 [0.701, 0.760] |   0.279 |       2 |
| wheatG    | CS, shared calibration                    | 0.143 [0.105, 0.189] |   0.25  |      16 |
| wheatG    | LGO-CS (cross-conformal, leave-group-out) | 0.145 [0.098, 0.201] |   0.318 |      16 |
| wheatG    | RM-CS (relationship-matched split)        | 0.228 [0.191, 0.269] |   0.338 |      16 |
| wheatG    | Bayesian FDR (GBLUP)                      | 0.003 [0.000, 0.007] |   0.013 |      16 |
| wheatG    | Truncation (top 20%)                      | 0.718 [0.674, 0.762] |   0.292 |      16 |

