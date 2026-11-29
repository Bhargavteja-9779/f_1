# Datasets (F.3)

Source for all: **EasyGeSe** (Quesada-Traver et al., 2025, BMC Genomics 26:953, doi:10.1186/s12864-025-12129-0), Zenodo record 15348871, licence **CC-BY-4.0** (reuse with attribution). Characteristics below are copied from EasyGeSe Table 1 (accessed 2026-11-29); original data publications are listed in `literature/dataset_sources.md` and must be cited alongside EasyGeSe.

| Dataset | Role in this study | Lines | Final markers | Traits | Mating system | Population structure (EasyGeSe) | Missing markers imputed |
|---|---|---|---|---|---|---|---|
| wheatG (wheat) | development | 371 | 12,546 | 16 | inbreeding (hexaploid) | diversity | 0.93% (SVD) |
| rice | development | 352 | 27,232 | 36 | inbreeding | diversity (subpopulations) | 4.87% (Beagle) |
| pine (loblolly) | development | 926 | 4,782 | 17 | outbreeding | 32 parents, 61 families | 3.79% (SVD) |
| barley | locked confirmation | 1,438 | 176,064 | 2 | inbreeding | genebank accessions | 3.49% |
| bean (common bean) | locked confirmation | 444 | 16,708 | 5 | inbreeding | MAGIC | 21.02% |
| lentil | locked confirmation | 324 | 23,590 | 5 | inbreeding | diversity | 0.21% |
| maize | locked confirmation | 4,421 | 201,896 | 6 | hybrid | hybrids from multiparent | 1.67% |
| soybean | locked confirmation | 346 | 20,526 | 2 | inbreeding | diversity | 0.03% |
| pig | external (non-plant) | 1,709 | 39,308 | 2 | outbreeding | landrace and hybrid | 0.35% |
| oyster | external (non-plant) | 372 | 20,745 | 2 | outbreeding | four F2 families | 2.74% |

Marker coding 0/1/2. Phenotypes are as provided by EasyGeSe (adjusted means / BLUEs from the original studies; scale and adjustment differ by dataset — see original publications).

**Collection method / known issues.**
- Genotype imputation was performed by EasyGeSe on all individuals (genotype-only, unsupervised); it uses no phenotypes, so it cannot leak phenotype information, but it means test-line genotypes influenced imputed values of training lines (documented in `LEAKAGE_AUDIT.md`).
- Bean has 21% imputed markers; imputation error may reduce accuracy.
- Family / subpopulation labels are not distributed with EasyGeSe; this study derives *genetic clusters* from genotypes (k-means on top principal components) as a reproducible proxy for families/subpopulations.
- Phenotypes of different traits within a dataset are correlated; traits are not independent replicates.

**Trait inclusion rule (pre-registered, applied mechanically):** a trait is analysed if it has ≥ 10 distinct values and ≤ 20% missing values in the analysed lines (`gscs.data.trait_list`). Binary/ordinal-scored traits with fewer levels are excluded because a top-q threshold is ill-defined for them.

**Prior benchmark protocol:** EasyGeSe reports Pearson r from random 5-fold CV repeated 5 times (Z files). This study does not use those splits; it uses its own seeded split protocol (PREREGISTRATION.md).

**Why these datasets:** they are the only curated multi-species GP collection with a permissive licence and Python loaders, covering inbred diversity panels, a MAGIC population, an outbred family-structured population and hybrids. They were not chosen on the basis of any result.
