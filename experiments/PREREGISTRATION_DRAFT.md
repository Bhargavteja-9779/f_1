# Pre-registration DRAFT (fixed sections; method-specific sections completed after exploratory design check)

## Datasets and roles
As in data/LOCK.md and data/DATASETS.md. Development: wheatG, rice, pine (80% development pool). Locked: 20% lines of those; barley, bean, lentil, maize, soybean; external non-plant pig, oyster.

## Traits
Mechanical rule (gscs.data.trait_list): ≥ 10 distinct values and ≤ 20% missing among analysed lines. All qualifying traits are analysed; none are dropped after results are seen. Lines missing the trait are excluded for that trait only.

## Units, replicates and seeds
- A replicate = one random partition of the eligible lines of one dataset–trait (or one held-out group in group scenarios).
- Seeds: replicate r uses numpy seed = 1000·dataset_index + 100·trait_index + r (fixed formula). Number of replicates per dataset–trait–scenario: R = 100 (development and release).
- Near-duplicate genotype pairs (≥ 99% identical calls; data/leakage_audit_*.json) are always assigned to the same partition.

## Metrics (per replicate)
- FDP = #selected with y ≤ c / max(#selected, 1); FDR = mean FDP over replicates (with 95% CI by nonparametric bootstrap over replicates; for pooled summaries, cluster bootstrap over dataset–trait units).
- Power = #selected with y > c / #(candidates with y > c); mean over replicates with > 0 true positives available.
- Number selected; realised selection differential = mean(y selected) − mean(y candidates) in phenotypic SD units (0 when none selected).
- Violation share = fraction of dataset–trait(–group) units whose replicate-mean FDR exceeds α by more than its Monte-Carlo 95% upper margin.
