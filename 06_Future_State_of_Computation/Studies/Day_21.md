[Series index](../README.md) / Establishing Computational Superiority / 21 of 30

# What Does It Actually Mean for Computation to Be Superior?

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

Which network is better depends on what its customers must still be able to do during an outage. I fixed a service floor of 95 percent and compared two routing designs on eight hundred new disturbances. The design with higher average delivery reached that floor less often. I used the discrepancy to construct a third allocation that increased the frequency of meeting the promise on a new set of eight thousand trials. Exact evaluation of all 256 link configurations showed why changing the service floor reverses the preferred design.

## Additional test

I enumerated the 256 up or down configurations of the eight links and weighted each by its probability. At 5% independent link failure, the spread design met a 90% floor with probability 0.9501. The design selected for a 95% floor met the lower floor with probability 0.9025. Raising the floor to 95% reversed their ranking. The corresponding probabilities were 0.6634 and 0.9025.

I added a separate 10% chance that a shared upstream service would be unavailable to every route. The selected design’s probability of meeting the 95% promise fell to 0.81225. This particular common failure multiplies every positive-floor probability by the same factor. Diversifying downstream routes cannot recover a service that every route requires.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

At a failure probability of 0.05, spreading the load raised mean delivery by 2.85 percentage points. Yet 56 fewer trials reached the 95 percent service floor. I would preserve the distribution of outcomes alongside the proposed routing policy so the operator can change the service promise without having to trust a ranking calculated for a different promise.

Superiority acquires a useful meaning when the service promise changes the architecture the machine chooses. Define the promise first, derive the failure states that violate it, then measure the replacement against the strongest existing alternative under the same resource allowance.

## Comparison scope

The disturbance generator and service threshold determine the ranking. The result is not a universal network benchmark.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) gives an outcome a function, a context and a measurement protocol. For a communication network I would attach latency to a particular class of delivered traffic, preserve the disturbance and seed, and retain the service level achieved. In physiology the reason for keeping such context is familiar. The same measured value can carry different implications under rest and stress. [4]

A Universal Bioclinical Systems Reasoning Language (UBSRL) comparison can require a matched observation for each design before computing a difference. If the partner is missing, the unresolved request specifies the configuration, disturbance and seed needed to complete it. The analysis here implements that matching rule over my simulation records. It then evaluates service floors and response times on the matched outcomes. [5]

## Table 1. Four hundred paired disturbances per probability. The last three columns count successes at alternative floors. The middle floor was fixed before evaluation. [7]

| Failure p | Design | Mean % | At 90 | At 95 | At 100 |
| --- | --- | --- | --- | --- | --- |
| 0.05 | Concentrated | 92.62 | 332 | 332 | 332 |
| 0.05 | Spread | 95.47 | 381 | 276 | 276 |
| 0.22 | Concentrated | 67.3 | 153 | 153 | 153 |
| 0.22 | Spread | 70.53 | 199 | 52 | 52 |

## Table 2. Mean run-level 95th percentile latency in four of eleven conditions. The final column counts pairs in which the vascular design achieved lower latency. [5, 8]

| Operating condition | Modern p95 (ms) | Vascular p95 (ms) | Lower in 12 pairs |
| --- | --- | --- | --- |
| Congestion | 12.6650 | 11.0192 | 12 |
| Regional storm | 10.6941 | 9.3555 | 10 |
| Repeated shock | 9.3620 | 9.6612 | 2 |
| Solar flare | 10.6628 | 10.9660 | 0 |

## Table 3. Threshold analysis for twelve storm pairs. Only modern and only vascular count pairs where just that design misses the floor. At the floor counts as success.

| Critical floor % | Modern misses | Vascular misses | Only modern | Only vascular |
| --- | --- | --- | --- | --- |
| 85 | 2 | 0 | 2 | 0 |
| 90 | 4 | 2 | 3 | 1 |
| 92 | 4 | 5 | 2 | 3 |
| 95 | 5 | 6 | 2 | 3 |
| 98 | 6 | 6 | 2 | 2 |
| 100 | 7 | 6 | 2 | 1 |

## Sources

[1] Sterbenz et al. (2010). Resilience and survivability in communication networks: Strategies, principles, and survey of disciplines. https://www.sciencedirect.com/science/article/pii/S1389128610000824

[2] Dean & Barroso (2013). The Tail at Scale. https://research.google/pubs/the-tail-at-scale/

[3] Google, Site Reliability Engineering. Service Level Objectives. https://sre.google/sre-book/service-level-objectives/

[4] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[5] C. B. Burgamy. Network design simulation holdout, INDEPENDENT_HOLDOUT(1).csv. 264 observations, reproduced in the research supplement as hold.csv.

[6] SciPy. Maximum flow in directed graphs. https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csgraph.maximum_flow.html

[7] The Future State of Computation (2026). Experimental Edition, study 21. Methods, paired observations and analysis in Experiments, records/21* and outputs/21.csv.

[8] The Future State of Computation (2026). Architecture comparison 21. Data and calculations in Series_Data/Research, bench.py and Comparisons/21.csv.

[9] The Future State of Computation (2026). Reproducibility supplement, Study 21. Analysis code in studies.py, Tables/21.csv.

[10] Saltelli et al. (2020). Five ways to ensure that models serve society. https://www.nature.com/articles/d41586-020-01812-9

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
