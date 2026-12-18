[Series index](../README.md) / Establishing Computational Superiority / 23 of 30

# The Computational Cost of Intelligence

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

My earlier resource-planning comparison showed a large difference in resident request time. I tested how much of that result carried into a different workload. Across six worker processes and 36 new assignment matrices, all four solvers reached all exact costs. The optimized planner beat A* on 127 of 216 paired calls. A dedicated assignment algorithm had the lowest median latency by a wide margin. The planner’s wins against A* ranged from 3 of 72 to 71 of 72 by size. The assignment specialist won all 216 comparisons against the planner.

## Additional test

I recalculated the optimum of each matrix by processing one row at a time, keeping the cheapest way to occupy each set of columns. I then grouped the archived paired timings by matrix size and by process. The 216 pairs came from twelve matrices at each of three sizes, repeated in six worker processes.

The optimized planner beat A* in 3 of 72 three-row calls, 53 of 72 four-row calls and 71 of 72 five-row calls. It beat the assignment specialist in none. Individual workers recorded between twenty and twenty-three wins over A* across the 36 matrices. A mean over a different mixture of problem sizes could give a very different impression of the planner’s advantage.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

All four solvers earned the same accuracy score. The dedicated algorithm needed 4.3 milliseconds in total for the 216 calls, leaving a practical question for a general planner. How much time can it spend recognizing and translating the assignment before it gives away the advantage of dispatching it? The answer depends on the alternative solver and the workload it would actually replace.

The computational cost of intelligence includes recognizing when a problem has already been solved efficiently. The useful system retains a general construction procedure and enough knowledge of its own requests to choose a smaller, faster algorithm when the two formulations agree.

## Comparison scope

The dedicated assignment algorithm is the strongest measured latency comparator. No claim of general planner speed superiority is warranted.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) records which relationships define a method and which quantities are supplied when it runs. A delivery quantity might change on every request. The identity of the operation that consumes a resource may remain fixed. A computing service can keep the operation loaded and supply a new quantity each time. [4]

Universal Bioclinical Systems Reasoning Language (UBSRL) can use that distinction to check whether a previously constructed operation still applies. An absent value calls for a new binding. A changed dependency calls for checking the construction again. The resulting capability is selective recomputation. A new request can reuse the part of the calculation whose requirements are still satisfied. [5]

## Table 1. Six repeated processes, 36 matrices and 216 calls per method. Times are milliseconds. The HiGHS arm uses the mixed-integer planning formulation. [9]

| Solver | Exact of 216 | Median ms | p95 ms | Total ms |
| --- | --- | --- | --- | --- |
| Assignment | 216 | 0.0146 | 0.0212 | 4.3 |
| Optimized | 216 | 1.2945 | 3.1384 | 345.7 |
| A* | 216 | 1.6375 | 12.2603 | 870.3 |
| HiGHS | 216 | 5.6697 | 11.812 | 1551.0 |

## Table 2. Warm-worker replay of 48 resource-planning requests on one pinned CPU. Total time includes setup. The comparator uses SciPy’s interface to HiGHS. [6, 10]

| Method | Exact decisions | Plan cost | Median request (ms) | Total (s) |
| --- | --- | --- | --- | --- |
| HiGHS MILP | 48 | 301 | 34.451 | 5.870 |
| Optimized planner | 48 | 301 | 0.844 | 0.086 |

## Table 3. Total cost across thirty maintenance cases for each pricing convention. Price refers to delay. The last column also charges ten points for each affected case.

| Policy | Delay price 1 | Price 2 | Price 3 | Price 3 plus 10 per miss |
| --- | --- | --- | --- | --- |
| both | 296 | 412 | 528 | 588 |
| fixed | 138 | 276 | 414 | 414 |
| history | 412 | 464 | 516 | 636 |
| immediate | 360 | 360 | 360 | 480 |
| reverse | 249 | 318 | 387 | 447 |
| warning | 249 | 318 | 387 | 447 |

## Sources

[1] The Future State of Computation, research supplement. Maintenance and policy-search experiments, trial.py, scenarios.csv, summary.csv and search.csv (2026).

[2] Henderson et al. (2020). Towards the Systematic Reporting of the Energy and Carbon Footprints of Machine Learning. https://www.jmlr.org/papers/volume21/20-312/20-312.pdf#page=1

[3] Sculley et al. (2015). Hidden Technical Debt in Machine Learning Systems. https://papers.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf#page=1

[4] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL 3.5. Generating Scientific Construction Procedures from Functional Goals. Research report.

[6] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[7] SciPy. Rectangular linear sum assignment. https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linear_sum_assignment.html

[8] SciPy. Mixed integer linear programming in milp. https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html

[9] The Future State of Computation (2026). Experimental Edition, study 23. Methods, paired observations and analysis in Experiments, records/23* and outputs/23.csv.

[10] The Future State of Computation (2026). Architecture comparison 23. Data and calculations in Series_Data/Research, bench.py and Comparisons/23.csv.

[11] The Future State of Computation (2026). Reproducibility supplement, Study 23. Analysis code in studies.py, Tables/23.csv.

[12] C. B. Burgamy. Network design simulation holdout, INDEPENDENT_HOLDOUT(1).csv. 264 observations, reproduced in the research supplement as hold.csv.

[13] Landauer (1961). Irreversibility and Heat Generation in the Computing Process. https://ieeexplore.ieee.org/abstract/document/5392446/authors

[14] Dean & Barroso (2013). The Tail at Scale. https://research.google/pubs/the-tail-at-scale/

[15] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
