[Series index](../README.md) / The Scientific Inheritance / 01 of 30

# The Accumulated Science Behind the Next Evolution of Computation

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

I gave a computer eight observations consistent with three different equations. The Bioclinical Source Ontology (BCSO) identified the roles of the measurements. The Universal Bioclinical Systems Reasoning Language (UBSRL) selected a test that separated the equations. Twelve generated programs recovered 12,000 withheld values in a synthetic transfer experiment. Least squares matched that accuracy with the same evidence. [1] I then introduced an unmodeled loss. With a wider set of candidate equations, a new measurement pair supported 324 correct forecasts and identified 27 cases the procedure had to decline. An exhaustive decision-tree calculation confirmed that the architecture and the conventional adaptive planner both reached the maximum of 1,040 safe completions at the minimum repair charge of 1,272 units.

## Additional test

To test whether the maintenance controller had left useful work undone, I searched the entire decision tree separately. For each of 200 profiles I began with eight possible fault states. A reading divided the states into two groups. Within each group the procedure could stop, make a common repair that kept service intact, or spend the remaining reading. I maximized completions first and minimized repair cost among tied solutions. With two readings available, the upper bound was 1,040 completions at a minimum charge of 1,272 units. Both adaptive controllers reached it. This calculation puts a ceiling on safe completions. It leaves room to improve execution time.

A second measurement can challenge the equation the first measurement identified. I reversed the difference between addition and removal from +3 to −3 and allowed a one-unit error on each reading. Across the three possible slopes and all nine pairs of errors drawn from −1, 0 and 1, the two readings selected the right slope in all 27 cases when there was no loss.

I then introduced a process the candidate family lacked. A constant three-unit loss caused all 27 cases to be rejected because no slope could explain both observations. A one-unit loss was harder to detect. Fifteen cases were rejected and twelve retained the correct slope while overlooking the missing loss. These are deliberately constructed error combinations. They show how a system can infer the right direction of change and still misunderstand where the material went.

I then gave the computer a way to measure the missing loss. In the expanded family, change in stock is m × x − b × t. The signed flow difference x and elapsed time t can be varied separately. I allowed three values of m (−1, 0, 1) and three rates b (0, 1, 3). A test with x = 0 isolates the drain. A second test with unequal flows can then establish which direction the stock moves.

An interval check I supplied reduced 45 single or paired designs to eleven that could separate all nine equations despite a one-unit reading error. UBSRL rule S10 selected a cheapest pair, (x, t) = (−3, 1) and (0, 3), at a combined charge of seven. BCSO supplied the identities of the stock and flow quantities. I specified the time and loss variables. The compiler assembled subtraction, scaling, loss calculation and stock update into one executable procedure.

The procedure identified the equation in all 81 combinations of nine laws and nine error pairs. It made 324 exact forecasts at new flows and durations. When I introduced a rate of two, absent from the menu, all 27 cases were deferred. Least squares projected onto the same candidate set matched identification and, with the same residual check, the deferrals. The result I value is that the machine carried an unanswered question through measurement selection, construction and execution. Its accuracy depended on the information I made available to both methods.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

Of the 200 operating profiles, 66 needed no inspection, 21 needed one and 113 needed two. Those counts explain every one of the 1,224 readings saved against a fixed pair. In 66 profiles the system could already determine a course of action across every remaining possibility. The most useful outcome of tracing a gap in knowledge can be a proof that the gap has no bearing on the decision.

I began thinking about these questions because emergency medicine requires us to understand what is sustaining a function before we disturb it. The engineering result is a computer that can encounter a missing observation and, under the right conditions, construct another way to obtain it. For me, that is one of the most valuable uses of the scientific knowledge we have already accumulated.

## Comparison scope

The engine worked with supplied mechanisms, signal adapters and possible faults. Both software arms used the same test budget. The adaptive conventional planner matched decisions and was faster.

## Mechanism and representation

For this study I used BCSO to distinguish a dependency, the mobilization of reserve and replenishment. Each has a different consequence for the computation. A shared dependency changes how much primary capacity survives an intervention. Mobilization changes when a resource can contribute. Replenishment changes how much can be drawn across successive intervals. [6, 7]

UBSRL rule S10 supplied the link between those calculations and the choice of evidence. I supplied candidate inspection sequences and their predicted observations. The rule grouped the possible conditions according to what a test would reveal. If every condition left in a group called for the same least-cost decision, that test could resolve the choice. S10 selected a least-cost sufficient test from the available alternatives. [7]

[Identification experiment, controls and code](../Discovery/README.md)

A conventional minimum-norm least-squares fit to the original observations answered 430 cases correctly. Given the same additional measurement, least squares also reached 12,000. That comparison locates the decisive step. The improvement came from choosing an observation that separated explanations the original data could never distinguish. BCSO preserved the meaning of the measurements, UBSRL selected the test, and the constructor turned the surviving relationship into reusable operations. I supplied the possible coefficient values, the probe menu and the algebraic procedure. The machine determined the coefficients and assembled the requested calculations within that space.

With no replenishment reading, the calculation recovered inflow as closing stock minus opening stock plus the amount released. The construction search joined the supplied operations using their input and output requirements. Each graph was checked against a separate unit-by-unit simulation.

## Table 1. Scientific relationships and the quantities they supply to the calculation.

| Relationship | BCSO record | Executable contribution |
| --- | --- | --- |
| Dependency | 0008 | Surviving primary capacity |
| Reserve mobilization | 0068 | Delivery limit by interval |
| Replenishment | 0056 | Initial stock and later inflow |
| Demand | 0052 | Required service by interval |
| Resource deficit | 0057 | Unmet service over six intervals |

## Table 2. Results across 1,600 conditions. Completed means maintenance finished with zero service loss. Deferred work earns no completion credit.

| Controller | Completed | Units lost | Readings | Repair cost |
| --- | --- | --- | --- | --- |
| Start without checks | 394 | 13,936 | 0 | 0 |
| Robust, no readings | 776 | 0 | 0 | 1,552 |
| Best fixed pair | 1,040 | 0 | 3,200 | 1,288 |
| Adaptive conventional | 1,040 | 0 | 1,976 | 1,272 |
| BCSO and UBSRL | 1,040 | 0 | 1,976 | 1,272 |
| All three readings | 1,084 | 0 | 4,800 | 1,216 |

## Table 3. Structural construction and reuse over 200 profiles. An expansion is a state examined by the construction search.

| Measure | Result |
| --- | --- |
| Input arrangements | 8 |
| Generated graphs | 8 |
| Profiles accepting original inputs directly | 25 |
| Profiles requiring a changed graph | 175 |
| Verified condition and remedy combinations | 11,200 |
| Search expansions with fresh construction | 1,300 |
| Search expansions with reuse | 52 |

## Sources

[1] The Future State of Computation (2026). Day 01 computational study. Section 10 comparison and reconstruction experiment. Study files include study.py, rebuild.py, profiles.json, dispatch.csv and rewired.json.

[2] Vincent & De Backer (2013). Circulatory shock. PMID 24171518. https://pubmed.ncbi.nlm.nih.gov/24171518/

[3] Modell et al. (2015). A physiologist's view of homeostasis. PMID 26628646. https://pubmed.ncbi.nlm.nih.gov/26628646/

[4] Kitano (2002). Systems biology: a brief overview. PMID 11872829. https://pubmed.ncbi.nlm.nih.gov/11872829/

[5] Csete & Doyle (2002). Reverse engineering of biological complexity. PMID 11872830. https://pubmed.ncbi.nlm.nih.gov/11872830/

[6] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[7] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

Companion experiment on identifying and compiling a missing balance law
https://github.com/vitalnoteai/endogenous-intelligence-continuum/tree/main/06_Future_State_of_Computation/Discovery

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
