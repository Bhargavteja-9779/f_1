**Table4_by_dataset.** New-genetic-group scenario by dataset, α = 0.2, q = 0.2.

| Dataset   | Rule                                      | FDR [95% CI]         |   Power |   Units |
|:----------|:------------------------------------------|:---------------------|--------:|--------:|
| pine      | CS, shared calibration                    | 0.085 [0.071, 0.099] |   0.231 |      34 |
| pine      | LGO-CS (cross-conformal, leave-group-out) | 0.095 [0.082, 0.107] |   0.311 |      34 |
| pine      | RM-CS (relationship-matched split)        | 0.177 [0.164, 0.190] |   0.346 |      34 |
| pine      | Bayesian FDR (GBLUP)                      | 0.035 [0.026, 0.044] |   0.101 |      34 |
| pine      | Truncation (top 20%)                      | 0.576 [0.557, 0.595] |   0.449 |      34 |
| rice      | CS, shared calibration                    | 0.124 [0.112, 0.137] |   0.189 |      60 |
| rice      | LGO-CS (cross-conformal, leave-group-out) | 0.139 [0.118, 0.160] |   0.218 |      60 |
| rice      | RM-CS (relationship-matched split)        | 0.212 [0.202, 0.224] |   0.276 |      60 |
| rice      | Bayesian FDR (GBLUP)                      | 0.011 [0.007, 0.016] |   0.003 |      60 |
| rice      | Truncation (top 20%)                      | 0.703 [0.686, 0.720] |   0.281 |      60 |
| wheatG    | CS, shared calibration                    | 0.102 [0.081, 0.124] |   0.167 |      16 |
| wheatG    | LGO-CS (cross-conformal, leave-group-out) | 0.125 [0.102, 0.148] |   0.205 |      16 |
| wheatG    | RM-CS (relationship-matched split)        | 0.183 [0.156, 0.214] |   0.257 |      16 |
| wheatG    | Bayesian FDR (GBLUP)                      | 0.015 [0.006, 0.028] |   0.013 |      16 |
| wheatG    | Truncation (top 20%)                      | 0.673 [0.644, 0.702] |   0.328 |      16 |
