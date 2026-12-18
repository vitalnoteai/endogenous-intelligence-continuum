[Series index](../README.md) / From Science to Mathematics / 06 of 30

# The Difference Between Knowing a Mechanism and Being Able to Execute It

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

I asked a scientific construction engine to lower concentration while holding a vessel’s volume constant. Across 108 combinations of state, target and capacity, the engine constructed 76 admissible commands and identified 32 requests requiring more throughput. I then calculated the number of identical parallel channels each shortfall required. The enlarged model met all 32 targets on forward replay. With four asymmetric channels available, the test distinguished 103 attainable commands from five that exceeded the entire catalog.

## Additional test

I replaced interchangeable channels with four pairs of inlet and outlet limits. In multiples of each case’s original limit L, the pairs were (1, ½), (½, 1), (2, 1) and (1, 2). I allowed the two sides to divide flow independently while requiring equal total inflow and outflow. I enumerated all sixteen subsets and checked feasibility separately with a linear program.

The 108 requests divided into 76 needing one channel, 21 needing two and six needing all four. Five exceeded the capacity of the whole catalog. No case needed exactly three. This is a different engineering question from adding unlimited identical channels. A machine that discovers a shortfall must also determine whether it can build a balanced assembly from the parts that exist.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

A control system can say that a command is infeasible and still have enough information to issue a useful engineering specification. At the smallest flow limit, 21 of 36 requests exceeded the hardware. At the largest, three still did. The amount of flow missing from a request turns an inability to act into a quantity a designer can use to size additional channels.

A failed command can contain much of a design specification. The missing quantity, its direction, the capacity of each available provider and the conditions for combining them are enough here to compute a repair. Forward replay closes the engineering argument.

## Comparison scope

The channel mechanism and physical equations were supplied. The result demonstrates composition and sizing, not discovery of an unknown physical law.

## Mechanism and representation

In Bioclinical Source Ontology (BCSO) the solute amount and liquid volume are stocks. Concentration is their quotient. An inlet can change one stock while a mixed outlet changes both. The representation connects each flow to its effects and records the units attached to each change. This gives the machine enough information to reason about what remains fixed. [5, 6]

This gap between understanding and execution is one reason I developed Universal Bioclinical Systems Reasoning Language (UBSRL). Consider the predicate ReserveAdequate. It takes a state, a time horizon and a profile that defines the operating conditions. The profile must account for magnitude, accessibility, mobilization time, replenishment and the interval over which the resource is needed. That choice deliberately leaves room for different mathematics in different industries. [1]

## Table 1. Capacity applies separately to the inlet and outlet. One construction initialized the procedure and 107 requests reused its structure. [8]

| Limit L/h | Requests | Constructed | Beyond capacity |
| --- | --- | --- | --- |
| 0.25 | 36 | 15 | 21 |
| 1 | 36 | 28 | 8 |
| 2 | 36 | 33 | 3 |

## Table 2. Two passes over twelve goal requests, timed as complete processes including loading. The compact procedure used the direct execution path. [6, 7, 9]

| Method | Valid results | Unresolved | Process time (s) |
| --- | --- | --- | --- |
| Learning allocator | 14 | 10 | 1.6796 |
| Compact procedure | 14 | 10 | 1.2396 |

## Table 3. Bounds on workers available for a ten-minute commitment. A worker ready at the deadline counts. The link interval is measured in compatible worker slots.

| Minutes | Link interval | Minimum | Maximum | Meets 30 |
| --- | --- | --- | --- | --- |
| 2 | 5 to 5 | 25 | 25 | No |
| 2 | 0 to 8 | 20 | 28 | No |
| 2 | 0 to 10 | 20 | 30 | Unknown |
| 2 | 10 to 10 | 30 | 30 | Yes |
| 5 | 5 to 5 | 45 | 45 | Yes |
| 5 | 0 to 8 | 40 | 48 | Yes |
| 5 | 0 to 10 | 40 | 50 | Yes |
| 5 | 10 to 10 | 50 | 50 | Yes |

## Sources

[1] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[2] Chaudhry, Miao & Rehman. Physiology, Cardiovascular. StatPearls. PMID 29630249. https://pubmed.ncbi.nlm.nih.gov/29630249/

[3] StatPearls. Physiology, Coronary Circulation. https://www.ncbi.nlm.nih.gov/sites/books/NBK482413/?report=reader

[4] Ford & Fulkerson (1956). Maximal Flow Through a Network. https://www.cs.yale.edu/homes/lans/readings/routing/ford-max_flow-1956.pdf#page=1

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[6] C. B. Burgamy (11 December 2026). BCSO / UBSRL 3.5. Generating Scientific Construction Procedures from Functional Goals. Research report.

[7] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[8] The Future State of Computation (2026). Experimental Edition, study 06. Methods, paired observations and analysis in Experiments, records/06* and outputs/06.csv.

[9] The Future State of Computation (2026). Architecture comparison 06. Data and calculations in Series_Data/Research, bench.py and Comparisons/06.csv.

[10] W3C (2013). PROV-DM: The PROV Data Model. https://www.w3.org/TR/prov-dm/

[11] Stanford Encyclopedia of Philosophy. Many-Valued Logic. https://plato.stanford.edu/entries/logic-manyvalued/

[12] The Future State of Computation (2026). Reproducibility supplement, Study 06. Analysis code in studies.py, Tables/06.csv.

[13] Google, Site Reliability Engineering. Addressing Cascading Failures. https://sre.google/sre-book/addressing-cascading-failures/

Companion experiment on identifying and compiling a missing balance law
https://github.com/vitalnoteai/endogenous-intelligence-continuum/tree/main/06_Future_State_of_Computation/Discovery

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
