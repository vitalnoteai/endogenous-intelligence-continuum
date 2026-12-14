[Series index](../README.md) / The Architecture of Superior Systems / 16 of 30

# The Architecture of Computational Self-Preservation

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

I removed one requirement from a cache installation problem and left the operations, costs and initial resources untouched. The cheaper plans consumed a lease in every case. Restoring the requirement to return it increased minimum cost by exactly three units across seven scales. A future capability that disappeared from the objective had acquired a measurable price. Repricing the lease exposed a scale-dependent ceiling on what preservation was worth.

## Additional test

The replacement operation cost three in the original model. I rebuilt minimum costs by retaining the cheapest path to each inventory at each step. Then I varied the replacement price across one, two, three, four, six and nine units, leaving the other actions unchanged. Both objectives were solved again at every price.

At one, two and three, the preservation premium equaled the replacement price at every scale. Starting at four, the difference alternated between four and two units as the number of cold entries went from two through eight. A higher price changed the best unrestricted plan as well as the protected plan. The value of preservation is a difference between two optimized policies, and both can change when the economics of replacement change.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

At the smallest scale, retaining the lease raised cost from seven to ten. At the largest it raised cost from 31 to 34. Reporting only percentages would make preservation look much cheaper at scale. In the units a planner actually had to budget, the obligation cost exactly three every time.

For engineering purposes I define self-preservation through the capabilities that must survive completion. The machine can then identify the cheapest way to return each one, price that requirement and show the operator exactly what a cheaper plan would surrender.

## Comparison scope

The lease requirement was explicitly supplied. Autonomous discovery of preservation obligations is not demonstrated.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) lets me represent a resource that plays two roles over time. A software lease permits compression during installation and must be available again at completion. Two fast storage slots start full. A temporary store offers a place to move data. Occupancy, permission and the obligation to return the lease each have a separate record. [6, 7]

Universal Bioclinical Systems Reasoning Language (UBSRL) works backward from the installed state with the lease restored. An apparently simple write now requires a free slot. Moving an item to temporary storage can enable compression under the lease. Replaying the sequence checks whether each intermediate move respects capacity and whether the final state restores the resource. [7]

## Table 1. Free permits consumption of the lease. Bound requires its return. Each row contains one pair of complete plans. [8]

| Cold units | Free cost | End lease | Bound cost | End lease |
| --- | --- | --- | --- | --- |
| 2 | 7 | 0 | 10 | 1 |
| 3 | 11 | 0 | 14 | 1 |
| 4 | 15 | 0 | 18 | 1 |
| 5 | 19 | 0 | 22 | 1 |
| 6 | 23 | 0 | 26 | 1 |
| 7 | 27 | 0 | 30 | 1 |
| 8 | 31 | 0 | 34 | 1 |

## Table 2. Cache installation under a ceiling of 50,000 attempted transitions per request, with resource sufficiency varied at each scale. [7, 9]

| Planner | Optimal plans | Correct refusals | Open cases | Attempts |
| --- | --- | --- | --- | --- |
| A* | 2 | 2 | 2 | 115,548 |
| Optimized planner | 3 | 3 | 0 | 386 |

## Table 3. Work completed under essential-first scheduling. Extra cost is the number of operations each essential request needs at the shared stage.

| Shared ceiling | Extra cost per essential | Essential done | Bulk done |
| --- | --- | --- | --- |
| 0 | 0 | 30 | 0 |
| 20 | 0 | 30 | 20 |
| 40 | 0 | 30 | 40 |
| 60 | 0 | 30 | 60 |
| 0 | 1 | 0 | 0 |
| 20 | 1 | 20 | 0 |
| 40 | 1 | 30 | 10 |
| 60 | 1 | 30 | 30 |
| 0 | 2 | 0 | 0 |
| 20 | 2 | 10 | 0 |
| 40 | 2 | 20 | 0 |
| 60 | 2 | 30 | 0 |

## Sources

[1] Kitano (2004). Biological robustness. PMID 15520792. https://pubmed.ncbi.nlm.nih.gov/15520792/

[2] Sterbenz et al. (2010). Resilience and survivability in communication networks: Strategies, principles, and survey of disciplines. https://www.sciencedirect.com/science/article/pii/S1389128610000824

[3] Medzhitov (2007). Recognition of microorganisms and activation of the immune response. PMID 17943118. https://pubmed.ncbi.nlm.nih.gov/17943118/

[4] Barrangou et al. (2007). CRISPR provides acquired resistance against viruses in prokaryotes. PMID 17379808. https://pubmed.ncbi.nlm.nih.gov/17379808/

[5] NIST (2021), SP 800-160 Vol. 2 Rev. 1. Developing Cyber-Resilient Systems: A Systems Security Engineering Approach. https://csrc.nist.gov/pubs/sp/800/160/v2/r1/final

[6] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[7] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[8] The Future State of Computation (2026). Experimental Edition, study 16. Methods, paired observations and analysis in Experiments, records/16* and outputs/16.csv.

[9] The Future State of Computation (2026). Architecture comparison 16. Data and calculations in Series_Data/Research, bench.py and Comparisons/16.csv.

[10] The Future State of Computation (2026). Reproducibility supplement, Study 16. Analysis code in studies.py, Tables/16.csv.

[11] Google, Site Reliability Engineering. Service Level Objectives. https://sre.google/sre-book/service-level-objectives/

[12] Google, Site Reliability Engineering. Handling Overload. https://sre.google/sre-book/handling-overload/

[13] Google, Site Reliability Engineering. Addressing Cascading Failures. https://sre.google/sre-book/addressing-cascading-failures/

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
