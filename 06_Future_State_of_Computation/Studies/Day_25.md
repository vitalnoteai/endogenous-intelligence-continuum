[Series index](../README.md) / Establishing Computational Superiority / 25 of 30

# Beyond Optimization: Engineering the Capacity for Architectural Advancement

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

Half-step modules gave a six-role architecture more ways to meet demand. A fresh panel of 96 profiles showed 38 strict improvements and one regression when eleven outcomes were protected at three loads. I traced the regression to peak burden and added a multi-scenario acceptance test. In an earlier evaluation of 480 profile and disturbance combinations the guarded method retained 175 strict gains and recorded no losses. A new panel exposed a reserve failure. A stricter rule then forfeited 95 gains on a second panel without preventing an additional loss there.

## Additional test

I froze the ten-disturbance acceptance rule and generated 96 new profiles from 24 new seeds. On five further disturbances per profile, unrestricted replacement produced 155 gains and five regressions. Screening retained 154 gains and one regression. In that failure the original system reached a low point of 5.53% reserve at ordinary load. The replacement exhausted its reserve, even as it improved service under heavier loads.

I tried a stricter design rule that also preserved installed reserve capacity. On a second panel of 24 untouched seeds, the original screen delivered 160 gains in 480 comparisons. The stricter rule delivered 65. Neither registered a loss there. The 95 additional gains declined by the stricter rule are a real design cost in this model. I would keep the original screen for the tested tradeoff and track minimum reserve separately. A requirement to preserve physical capacity would change that decision.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

A single regression changed the design of the acceptance test. Evaluating ordinary service alone could admit a module that became more burdensome under stress. The guarded search therefore had to carry the earlier design into each comparison and test the same obligations under the same disturbances before replacing it.

Architectural advancement requires deciding what an improvement is allowed to consume. Here the system can generate a finer alternative, test its whole obligation against an incumbent and keep the incumbent when evidence is insufficient. The new reserve failure also identifies what to watch after deployment. A screen trained on a finite set of disturbances can still approve a design that runs out of reserve on the next one.

## Comparison scope

Zero observed regressions on the final panel is not a guarantee outside that panel. The guard and outcome definitions were supplied.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) represents the functions supplied by source, link, storage, clearance, repair and containment. A component contributes capacity to a role and consumes part of a common budget. The relationships expose a specific design question. Could a fraction of one module supply enough of a missing function to change the limiting constraint? [6]

Universal Bioclinical Systems Reasoning Language (UBSRL) can trace a service shortfall back through those roles and identify the unresolved capacity requirement. In my experiment I changed the permitted construction rule from whole modules to half steps. At the original budget this expanded the legal combinations from 154 to 2,433. Exhaustive search could then place capacity in combinations the earlier representation excluded. [6]

## Table 1. Each panel has 96 profiles. The last two columns report complete feasibility counts. Intervals use the 2.5th and 97.5th percentiles across resampled seeds. [7]

| Panel | Load | Δ points | 95% interval | Whole OK | Half OK |
| --- | --- | --- | --- | --- | --- |
| Initial | 1.0 | 0.284 | 0.10 to 0.50 | 76 | 79 |
| Initial | 1.25 | 1.3 | 0.95 to 1.65 | 2 | 2 |
| Initial | 1.5 | 1.058 | 0.78 to 1.35 | 0 | 0 |
| Fresh | 1.0 | 0.259 | 0.12 to 0.43 | 72 | 76 |
| Fresh | 1.25 | 1.288 | 0.87 to 1.77 | 0 | 0 |
| Fresh | 1.5 | 1.033 | 0.70 to 1.41 | 0 | 0 |

## Table 2. The original panel of 24 seed clusters across four problem families. Each entry is mean service at the indicated load. [6, 8]

| Module sizes | Ordinary service (%) | At +25% demand | At +50% demand |
| --- | --- | --- | --- |
| Whole | 99.3824 | 84.1138% | 67.1122% |
| Half steps | 99.6663 | 85.4138% | 68.1705% |

## Table 3. Selected rows from the 36-policy enumeration. A pair such as 0/4 gives the earliest starts without and with a warning. The full search table accompanies the study.

| Delays | Early cost | Late cost | Worst cost | Worst regret |
| --- | --- | --- | --- | --- |
| 0/0 | 360 | 0 | 360 | 84 |
| 0/4 | 318 | 312 | 318 | 312 |
| 1/1 | 444 | 60 | 444 | 168 |
| 2/2 | 516 | 240 | 516 | 240 |
| 3/3 | 456 | 540 | 540 | 540 |
| 4/0 | 318 | 312 | 318 | 312 |
| 4/4 | 276 | 624 | 624 | 624 |
| 5/5 | 312 | 696 | 696 | 696 |

## Sources

[1] Wolpert & Macready (1997). No free lunch theorems for optimization. https://research.ibm.com/publications/no-free-lunch-theorems-for-optimization

[2] Bertsimas & Sim (2004). The Price of Robustness. https://www.mit.edu/~dbertsim/papers/Robust%20Optimization/The%20price%20of%20Robustness.pdf#page=1

[3] Ellis et al. (2023). DreamCoder: growing generalizable, interpretable knowledge with wake-sleep Bayesian program learning. PMID 37271169. https://pubmed.ncbi.nlm.nih.gov/37271169/

[4] Real et al. (2019). Regularized Evolution for Image Classifier Architecture Search. https://research.google/pubs/regularized-evolution-for-image-classifier-architecture-search/

[5] Kirkpatrick, Gelatt & Vecchi (1983). Optimization by simulated annealing. PMID 17813860. https://pubmed.ncbi.nlm.nih.gov/17813860/

[6] C. B. Burgamy (11 December 2026). Engineering Systems That Advance the Best Attainable Performance. Research report.

[7] The Future State of Computation (2026). Experimental Edition, study 25. Methods, paired observations and analysis in Experiments, records/25* and outputs/25.csv.

[8] The Future State of Computation (2026). Architecture comparison 25. Data and calculations in Series_Data/Research, bench.py and Comparisons/25.csv.

[9] The Future State of Computation, research supplement. Maintenance and policy-search experiments, trial.py, scenarios.csv, summary.csv and search.csv (2026).

[10] The Future State of Computation (2026). Reproducibility supplement, Study 25. Analysis code in studies.py, Tables/25.csv.

[11] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
