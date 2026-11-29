# Journal comparison (D.1–D.5)

Generated 2026-11-29 from `scripts/journal_compare.py` (timelines) and `journal_selection/d4_judgments.json` (judgment scores). All numbers are read from files in `journal_selection/`.

## Candidate pool (D.1)

Start: all 144 Frontiers journals in Frontiers' 2026 impact table (`frontiers_impact_table_2026.csv`, JCR 2026 release = JIF 2025). Filter 1 (JCR Q1) leaves 42 journals. Of these, 27 with plausible fit for a computational public-data study were carried forward (excluded a priori: Education, Psychology, Global Women's Health, Human Dynamics, Oral Health, Rehabilitation Sciences, Animal Science, Insect Science, Fungal Biology, Genome Editing, Synaptic/Integrative/Behavioral Neuroscience, Neuroanatomy, Cell and Developmental Biology — either no realistic public-data computational niche, or too small to sample 40 articles). Several journals named in the master prompt (Robotics and AI, Computer Science, Neuroscience, Neurorobotics, Genetics, Oncology, Cardiovascular Medicine, Psychiatry, Environmental Science, Earth Science, Remote Sensing, Energy Research, Ecology and Evolution, Sustainable Food Systems, Materials) are **not Q1** in the 2026 Frontiers impact table and fail filter 1.

## Hard filters and measured timelines (D.2–D.3)

Timeline = submission (Received) → Accepted, Original Research / JATS research-article, published within 183 days before 2026-11-29 (PubMed-indexed journals; dates from PubMed History) or within 12 months (non-PubMed journals; dates from article pages). Seeded random sample, max 150.

| Journal | JIF 2025 | JCR quartile | n | median d | IQR | P10–P90 | ≤50 d | ≤70 d | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Frontiers in Plant Science | 5.9 | Q1 | 150 | 56.0 | 41.0-82.75 | 32.9-122.0 | 0.433 | 0.647 | PASS |
| Frontiers in Drug Discovery | 5.8 | Q1 | 33 | 60 | 41.0-99.0 | 33.2-130.6 | 0.333 | 0.576 | REJECT: sample n=33<40 |
| Frontiers in Medicine | 3.6 | Q1 | 150 | 61.0 | 41.25-91.75 | 34.0-126.0 | 0.387 | 0.613 | PASS |
| Frontiers in Veterinary Science | 3.1 | Q1 | 150 | 62.0 | 44.25-80.0 | 31.9-125.0 | 0.34 | 0.667 | PASS |
| Frontiers in Toxicology | 5.1 | Q1 | 77 | 62 | 46.0-94.0 | 36.6-126.80000000000001 | 0.351 | 0.571 | PASS |
| Frontiers in Microbiology | 5.8 | Q1 | 150 | 62.5 | 44.0-87.0 | 32.0-112.1 | 0.34 | 0.64 | PASS |
| Frontiers in Marine Science | 3.4 | Q1 | 100 | 63.5 | 45.0-91.5 | 27.9-124.1000000000001 | 0.31 | 0.56 | PASS |
| Frontiers in Forests and Global Change | 4.3 | Q1 | 108 | 63.5 | 46.75-107.0 | 35.1-140.7 | 0.296 | 0.593 | PASS |
| Frontiers in Endocrinology | 5.7 | Q1 | 150 | 64.0 | 42.0-88.75 | 32.0-119.29999999999998 | 0.347 | 0.587 | PASS |
| Frontiers in Bioinformatics | 3.6 | Q1 | 150 | 64.5 | 46.0-92.0 | 31.9-126.1 | 0.293 | 0.527 | PASS |
| Frontiers in Bioengineering and Biotechnology | 5.8 | Q1 | 150 | 65.0 | 47.0-91.75 | 33.9-126.29999999999998 | 0.3 | 0.553 | PASS |
| Frontiers in Physiology | 4.3 | Q1 | 150 | 66.5 | 44.5-97.75 | 32.9-131.1 | 0.353 | 0.54 | PASS |
| Frontiers in Immunology | 7.0 | Q1 | 150 | 68.5 | 53.0-95.0 | 39.9-126.09999999999982 | 0.227 | 0.513 | PASS |
| Frontiers in Public Health | 4.1 | Q1 | 150 | 68.5 | 50.25-100.75 | 34.9-148.1 | 0.253 | 0.527 | PASS |
| Frontiers in Big Data | 3.8 | Q1 | 52 | 69.5 | 44.75-106.5 | 34.300000000000004-152.89999999999998 | 0.308 | 0.558 | PASS |
| Frontiers in Pharmacology | 5.4 | Q1 | 150 | 69.5 | 48.25-105.5 | 36.0-131.2 | 0.293 | 0.507 | PASS |
| Frontiers in Sustainable Cities | 3.3 | Q1 | 87 | 71 | 54.5-103.0 | 42.2-140.00000000000003 | 0.207 | 0.494 | REJECT: median 71>70 d |
| Frontiers in Human Neuroscience | 3.6 | Q1 | 150 | 71.5 | 50.5-102.75 | 36.0-151.1 | 0.253 | 0.487 | REJECT: median 71.5>70 d |
| Frontiers in Nutrition | 5.5 | Q1 | 150 | 72.0 | 49.25-99.5 | 34.0-135.29999999999998 | 0.267 | 0.487 | REJECT: median 72.0>70 d |
| Frontiers in Agronomy | 4.2 | Q1 | 98 | 74.5 | 52.25-104.25 | 37.400000000000006-130.6 | 0.235 | 0.429 | REJECT: median 74.5>70 d |
| Frontiers in Cellular and Infection Microbiology | 5.5 | Q1 | 150 | 75.0 | 49.75-98.75 | 35.8-134.19999999999993 | 0.253 | 0.46 | REJECT: median 75.0>70 d |
| Frontiers in Radiology | 4.0 | Q1 | 44 | 75.5 | 54.75-110.5 | 40.2-127.10000000000001 | 0.182 | 0.432 | REJECT: median 75.5>70 d |
| Frontiers in Soil Science | 6.0 | Q1 | 78 | 75.5 | 56.0-102.0 | 42.7-131.3 | 0.167 | 0.436 | REJECT: median 75.5>70 d |
| Frontiers in Artificial Intelligence | 6.7 | Q1 | 150 | 79.0 | 59.75-100.75 | 42.0-141.49999999999997 | 0.187 | 0.393 | REJECT: median 79.0>70 d |
| Frontiers in Aging Neuroscience | 5.2 | Q1 | 150 | 82.0 | 53.25-109.0 | 40.9-142.1 | 0.207 | 0.413 | REJECT: median 82.0>70 d |
| Frontiers in Digital Health | 5.2 | Q1 | 150 | 82.5 | 54.25-116.75 | 42.0-164.2 | 0.207 | 0.413 | REJECT: median 82.5>70 d |
| Frontiers in Computational Neuroscience | 3.3 | Q1 | 61 | 87 | 64.0-118.0 | 47.0-179.0 | 0.164 | 0.361 | REJECT: median 87>70 d |

Filter 2 (not suppressed/on hold): every journal in the table received a 2025 JIF in the June 2026 JCR release (suppressed titles do not receive a JIF), and a web search (2026-11-29) found no Clarivate hold/suppression reports for any Frontiers title in this table. Live 'on hold' status in the Master Journal List could not be checked without a login (listed as UNVERIFIABLE).

## D.4 weighted scoring of survivors

Speed score = 5 − (median − 55)/4, clipped to [1,5]; impact score = 1 + (JIF − 3), clipped to [1,5]; scope, similarity and reviewer-risk are judgment scores with reasons below.

| Journal | scope 30% | speed 25% | impact 20% | similarity 15% | reviewer risk 10% | **total** |
|---|---|---|---|---|---|---|
| Frontiers in Plant Science | 4 | 4.75 | 3.9 | 4 | 4 | **4.168** |
| Frontiers in Bioinformatics | 5 | 2.62 | 1.6 | 5 | 5 | **3.726** |
| Frontiers in Big Data | 5 | 1.38 | 1.8 | 4 | 5 | **3.304** |
| Frontiers in Microbiology | 3 | 3.12 | 3.8 | 3 | 3 | **3.191** |
| Frontiers in Toxicology | 3 | 3.25 | 3.1 | 3 | 3 | **3.082** |
| Frontiers in Bioengineering and Biotechnology | 3 | 2.5 | 3.8 | 3 | 3 | **3.035** |
| Frontiers in Immunology | 3 | 1.62 | 5.0 | 3 | 2 | **2.956** |
| Frontiers in Forests and Global Change | 3 | 2.88 | 2.3 | 3 | 4 | **2.929** |
| Frontiers in Marine Science | 3 | 2.88 | 1.4 | 3 | 4 | **2.749** |
| Frontiers in Medicine | 3 | 3.5 | 1.6 | 3 | 2 | **2.745** |
| Frontiers in Endocrinology | 2 | 2.75 | 3.7 | 3 | 2 | **2.678** |
| Frontiers in Physiology | 3 | 2.12 | 2.3 | 3 | 3 | **2.641** |
| Frontiers in Pharmacology | 3 | 1.38 | 3.4 | 3 | 2 | **2.574** |
| Frontiers in Public Health | 3 | 1.62 | 2.1 | 3 | 3 | **2.476** |
| Frontiers in Veterinary Science | 2 | 3.25 | 1.1 | 2 | 3 | **2.232** |

Judgment rationale:

- **Frontiers in Plant Science**: Sections Plant Bioinformatics, Plant Breeding, Technical Advances in Plant Science; >200 deep-learning and ~47 genomic-prediction papers in 18 months; computational-only papers routinely accepted.
- **Frontiers in Medicine**: Clinical journal; public-data ML papers exist (MIMIC etc.) but reviewers often ask for clinical/external cohort validation.
- **Frontiers in Veterinary Science**: Mostly field/clinical veterinary studies; computational public-data niche small.
- **Frontiers in Toxicology**: Computational toxicology section exists; small journal (n in window lower).
- **Frontiers in Microbiology**: Bioinformatics/microbiome papers common but most papers include wet-lab data.
- **Frontiers in Endocrinology**: Many GEO/Mendelian-randomisation analyses; reviewers increasingly sceptical of purely in-silico papers.
- **Frontiers in Bioinformatics**: Fully computational scope; WoS ESCI only.
- **Frontiers in Bioengineering and Biotechnology**: Has computational sections but broad engineering emphasis.
- **Frontiers in Physiology**: Computational physiology/signal analysis sections exist.
- **Frontiers in Immunology**: Bioinformatic immunology common but often expected to include validation experiments.
- **Frontiers in Public Health**: Digital public health / epidemiology on public data common.
- **Frontiers in Big Data**: ML/data science scope; WoS ESCI only; small volume (n=52).
- **Frontiers in Pharmacology**: Network-pharmacology-only papers face growing editorial restrictions.
- **Frontiers in Marine Science**: Ocean data/remote-sensing ML papers common.
- **Frontiers in Forests and Global Change**: Remote sensing/forest modelling on public data common.
- **Frontiers in Soil Science**: Small journal; digital soil mapping niche.
- **Frontiers in Sustainable Cities**: Urban studies; ML papers less common.

Sensitivity: lowering Plant Science's scope score from 4 to 3 gives 3.87, still first; Bioinformatics (3.73) would need a speed median ≤ 56 d to overtake.

## Decision

**Frontiers in Plant Science** (highest weighted score, fastest measured median among Q1 survivors, SCIE-indexed, JIF 5.9). Runner-up: Frontiers in Bioinformatics (ESCI-indexed, JIF 3.6, median 64.5 d).
