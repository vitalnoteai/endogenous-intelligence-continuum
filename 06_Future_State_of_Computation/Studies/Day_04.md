[Series index](../README.md) / The Scientific Inheritance / 04 of 30

# The Science of How Complex Systems Construct Themselves

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

How many distinct workers does a system need when a worker can change function only gradually? I supplied six time-specific requirements per schedule and let the construction engine decide which belonged together. It generated and commissioned a minimum number of roles on all 160 schedules. A first-fit procedure reached the minimum on 145. The difference amounted to fifteen positions across the panel. Across all 115,200 orderings, the minimum agreed with construction in every schedule and 67 schedules were sensitive to order.

## Additional test

Each schedule contains six requirements. That gave me 720 possible orders per schedule, or 115,200 across the 160 schedules. I connected two requirements whenever their allowed intervals were too far apart to traverse in the available time. A set of compatible requirements then forms a color class. A minimum coloring can be realized by presenting one color class at a time to first fit. Searching all orders therefore gives a second way to establish the optimum.

The lowest role count agreed with the constructor on all 160 schedules. First fit exceeded the minimum on 11,419 orders. On 67 schedules, changing the order alone changed the number of workers required. These permutations revisit the same schedules. Their purpose is to identify sensitivity to ordering, a property that disappears if I report only the results for one arrival sequence.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

The 15 schedules on which first fit missed the minimum account for all 15 additional roles. Each miss therefore required exactly one extra role. An engineer looking for the cause could start with those 15 assignments and trace the earlier commitment that used up the flexibility a later demand required.

An organization begins to take computational form when the machine can infer which demands can share a functioning part. Here the generated assignments carry a schedule that an independent procedure can check. Their value is the capacity released by finding a better arrangement of the same capabilities.

## Comparison scope

The advantage is against first fit, not against all exact partition or constraint solvers.

## Mechanism and representation

In Bioclinical Source Ontology (BCSO) a role is defined through its required behavior, its operating conditions and its relations to surrounding functions. This makes it possible to ask whether one component can serve two roles. In development, specialization can place incompatible activities in different locations. My engineering translation asks the corresponding question about a shared state. [5, 6]

For simultaneous requirements on one concentration, Universal Bioclinical Systems Reasoning Language (UBSRL) compares their permitted intervals. A common value lets the roles share a homogeneous compartment. Disjoint intervals expose the missing degree of freedom. The constructor creates separate state variables, assigns stock and volume balances to each and identifies the initial material each one needs. Adding a third incompatible requirement generated a third state. [6]

## Table 1. Both procedures received identical requests in identical order. The reference minimizes roles over all partitions. [8]

| Allocation | Schedules | Minimum roles hit | Total roles |
| --- | --- | --- | --- |
| First fit | 160 | 145 | 419 |
| Generated | 160 | 160 | 404 |

## Table 2. Parallel commissioning in six resource-planning cases. The three minimum-cost plans totaled 22 action units for both planners. [9, 10]

| Planner | Optimal plans | Correct refusals | Open cases | Attempts |
| --- | --- | --- | --- | --- |
| A* | 3 | 3 | 0 | 17,976 |
| Optimized planner | 3 | 3 | 0 | 318 |

## Table 3. Exact enumeration of relay withdrawal policies. Every trace starts with an active relay. A larger threshold consumes more device time.

| Samples k | Relay slots | Disconnected slots | Role changes | Traces with loss |
| --- | --- | --- | --- | --- |
| 1 | 1152 | 448 | 1024 | 247 |
| 2 | 1664 | 192 | 448 | 168 |
| 3 | 1888 | 80 | 192 | 79 |
| 4 | 1984 | 32 | 80 | 32 |
| 9 | 2048 | 0 | 0 | 0 |

## Sources

[1] Briscoe & Small (2015). Morphogen rules: design principles of gradient-mediated embryo patterning. PMID 26628090. https://pubmed.ncbi.nlm.nih.gov/26628090/

[2] Holoch et al. (2021). A cis-acting mechanism mediates transcriptional memory at Polycomb target genes in mammals. PMID 34782763. https://pubmed.ncbi.nlm.nih.gov/34782763/

[3] Turing (1952). The chemical basis of morphogenesis. https://www.damtp.cam.ac.uk/user/gold/pdfs/teaching/old_literature/Turing1952.pdf#page=2

[4] Huang. The molecular and mathematical basis of Waddington's epigenetic landscape: a framework for post-Darwinian biology? PMID 22102361. https://pubmed.ncbi.nlm.nih.gov/22102361/

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[6] C. B. Burgamy (11 December 2026). Goal-Derived Construction and Native Scientific Feedback, Living Scientific Ontology 3.2. Research report.

[7] C. B. Burgamy (11 December 2026). BCSO / UBSRL 3.5. Generating Scientific Construction Procedures from Functional Goals. Research report.

[8] The Future State of Computation (2026). Experimental Edition, study 04. Methods, paired observations and analysis in Experiments, records/04* and outputs/04.csv.

[9] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[10] The Future State of Computation (2026). Architecture comparison 04. Data and calculations in Series_Data/Research, bench.py and Comparisons/04.csv.

[11] Mangan, Zaslaver & Alon (2003). The coherent feedforward loop serves as a sign-sensitive delay element in transcription networks. PMID 14607112. https://pubmed.ncbi.nlm.nih.gov/14607112/

[12] Lamport (1978). Time, Clocks, and the Ordering of Events in a Distributed System. https://apice.unibo.it/bin/view/Publication/LamportAcmcomm21

[13] The Future State of Computation (2026). Reproducibility supplement, Study 04. Analysis code in studies.py, Tables/04.csv.

[14] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
