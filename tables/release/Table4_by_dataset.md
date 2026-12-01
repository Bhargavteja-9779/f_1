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
