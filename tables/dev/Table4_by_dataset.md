**Table 4.** New-genetic-group scenario by dataset, development data, α = 0.2, q = 0.2. Units are trait × grouping combinations; confidence intervals (bootstrap over units) are given only for datasets with at least three units. Wheat, rice and pine contribute their locked 20% of lines; barley, common bean, lentil and soybean are locked plant datasets; pig and eastern oyster are external non-plant checks that are not part of the pooled estimates. Development (exploratory) results, not part of the confirmatory analysis.

| Dataset       | Rule                                      |   Units | FDR [95% CI]         | Lists returned   | FDR of returned lists   |   Power |
|:--------------|:------------------------------------------|--------:|:---------------------|:-----------------|:------------------------|--------:|
| Wheat         | CS, shared calibration                    |      16 | 0.102 [0.081, 0.124] | 21%              | –                       |   0.167 |
| Wheat         | LGO-CS (cross-conformal, leave-group-out) |      16 | 0.125 [0.104, 0.148] | 29%              | –                       |   0.205 |
| Wheat         | RM-CS (relationship-matched split)        |      16 | 0.183 [0.155, 0.212] | 33%              | –                       |   0.257 |
| Wheat         | Bayesian FDR (GBLUP)                      |      16 | 0.015 [0.006, 0.028] | 6%               | –                       |   0.013 |
| Wheat         | Truncation (top 20%)                      |      16 | 0.673 [0.642, 0.701] | 100%             | –                       |   0.328 |
| Rice          | CS, shared calibration                    |      60 | 0.124 [0.112, 0.137] | 21%              | –                       |   0.189 |
| Rice          | LGO-CS (cross-conformal, leave-group-out) |      60 | 0.139 [0.118, 0.160] | 26%              | –                       |   0.218 |
| Rice          | RM-CS (relationship-matched split)        |      60 | 0.212 [0.201, 0.224] | 33%              | –                       |   0.276 |
| Rice          | Bayesian FDR (GBLUP)                      |      60 | 0.011 [0.007, 0.016] | 2%               | –                       |   0.003 |
| Rice          | Truncation (top 20%)                      |      60 | 0.703 [0.684, 0.721] | 100%             | –                       |   0.281 |
| Loblolly pine | CS, shared calibration                    |      34 | 0.085 [0.070, 0.099] | 28%              | –                       |   0.231 |
| Loblolly pine | LGO-CS (cross-conformal, leave-group-out) |      34 | 0.095 [0.083, 0.107] | 35%              | –                       |   0.311 |
| Loblolly pine | RM-CS (relationship-matched split)        |      34 | 0.177 [0.164, 0.190] | 42%              | –                       |   0.346 |
| Loblolly pine | Bayesian FDR (GBLUP)                      |      34 | 0.035 [0.026, 0.044] | 19%              | –                       |   0.101 |
| Loblolly pine | Truncation (top 20%)                      |      34 | 0.576 [0.557, 0.593] | 100%             | –                       |   0.449 |
