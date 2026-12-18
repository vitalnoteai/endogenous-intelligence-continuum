[Series index](../README.md) / The Emergence of Superior Intelligence / 28 of 30

# What Happens When an Intelligent System Can Engineer Other Systems?

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

I gave a planner 120 new component catalogs and functional requirements. Each catalog permitted 256 subsets. A fixed menu supplied a minimum-cost design fourteen times and a cost-aware greedy constructor did so 85 times. The planning engine reached the independently enumerated minimum on every brief. Total component cost fell from 977 for greedy construction to 870. Without the universal fallback, the planner found all 116 attainable minima and rejected the four impossible requests.

## Additional test

The eighth component in each catalog could provide every function for 22 units. I removed it from all 120 briefs and ran the planner again without changing the required functions. I checked the answer by enumerating all 128 remaining subsets and separately by branching on the first unsatisfied function.

The minimum stayed unchanged in 115 briefs and rose in one. Four briefs became impossible. The planner returned 116 feasible bills at the independently computed minima and rejected the four unsatisfied requests. This test identifies where the system would have to acquire a genuinely new component. No rearrangement of the remaining parts could supply those four briefs.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

The greedy constructor missed the minimum on 35 briefs and spent 107 extra units across the collection. The average excess on a missed brief was just over three units, with a worst case of fifteen. Recording those component bills makes it possible to inspect which early purchase forced an expensive addition later.

A functional brief gives the machine a reason to build something. A costed catalog gives it materials. Independent verification tells us whether the resulting design meets the brief and whether another available combination would have served it better. That is a concrete part of engineering systems that can engineer other systems.

## Comparison scope

The 256-subset space is finite and known. The result does not establish unconstrained invention or superiority over all exact solvers.

## Mechanism and representation

I envision a design process that starts with required functions, their users, operating conditions, unacceptable outcomes and available evidence. Bioclinical Source Ontology (BCSO) gives me a way to describe functions and dependencies. Universal Bioclinical Systems Reasoning Language (UBSRL) contributes checks on the proposed use of a mapping, the admissibility of actions and the ability to reconstruct a decision. Specialized engineering tools would still have to supply the actual domain physics. [1]

## Table 1. The five-choice menu includes a universal option. Greedy construction buys the greatest number of still-missing functions per unit cost. Worst excess is the largest premium over the exact minimum. [9]

| Constructor | Briefs | Minima | Total parts cost | Worst excess |
| --- | --- | --- | --- | --- |
| menu | 120 | 14 | 1543 | 17 |
| greedy | 120 | 85 | 977 | 15 |
| engine | 120 | 120 | 870 | 0 |

## Table 2. Compact direct procedures and a conventional learning allocator on the same two passes through twelve construction requests. [7, 10]

| Method | Valid results | Bytes retained | Process time (s) |
| --- | --- | --- | --- |
| Learning allocator | 14 | 17,755 | 1.6796 |
| Compact procedure | 14 | 9,353 | 1.2396 |

## Table 3. A one denotes a delivered function. The A-only failure column tests a read. A conduit outage disables both A and B. Construction costs are assigned units.

| Design | Cost | A lost | Conduit lost, read | Conduit lost, write | C lost, write |
| --- | --- | --- | --- | --- | --- |
| A | 1 | 0 | 0 | 0 | 1 |
| A+B | 2 | 1 | 0 | 0 | 1 |
| A+C | 4 | 1 | 1 | 1 | 1 |
| A+cache | 1.5 | 1 | 1 | 0 | 1 |
| A+B+cache | 2.5 | 1 | 1 | 0 | 1 |

## Sources

[1] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[2] Ellis et al. (2023). DreamCoder: growing generalizable, interpretable knowledge with wake-sleep Bayesian program learning. PMID 37271169. https://pubmed.ncbi.nlm.nih.gov/37271169/

[3] Romera-Paredes et al. (2024). Mathematical discoveries from program search with large language models. PMID 38096900. https://pubmed.ncbi.nlm.nih.gov/38096900/

[4] Real et al. (2019). Regularized Evolution for Image Classifier Architecture Search. https://research.google/pubs/regularized-evolution-for-image-classifier-architecture-search/

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[6] C. B. Burgamy (11 December 2026). Goal-Derived Construction and Native Scientific Feedback, Living Scientific Ontology 3.2. Research report.

[7] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[8] C. B. Burgamy (11 December 2026). BCSO / UBSRL 3.5. Generating Scientific Construction Procedures from Functional Goals. Research report.

[9] The Future State of Computation (2026). Experimental Edition, study 28. Methods, paired observations and analysis in Experiments, records/28* and outputs/28.csv.

[10] The Future State of Computation (2026). Architecture comparison 28. Data and calculations in Series_Data/Research, bench.py and Comparisons/28.csv.

[11] The Future State of Computation (2026). Reproducibility supplement, Study 28. Analysis code in studies.py, Tables/28.csv.

[12] NASA. Fault Tree Handbook with Aerospace Applications. https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Fault%20Tree%20Handbook_NASA.pdf#page=171

[13] Sterbenz et al. (2010). Resilience and survivability in communication networks: Strategies, principles, and survey of disciplines. https://www.sciencedirect.com/science/article/pii/S1389128610000824

[14] Helland. Life Beyond Distributed Transactions. An Apostate’s Opinion. DOI 10.1145/3012426.3025012. https://doi.org/10.1145/3012426.3025012

[15] C. B. Burgamy. The Recursive Intelligence Agent, experimental research manuscript.

[16] Mitchell et al. (2019). Model Cards for Model Reporting. https://research.google/pubs/model-cards-for-model-reporting/

[17] NIST. AI Risk Management Framework. https://www.nist.gov/itl/ai-risk-management-framework?hl=en-US

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
