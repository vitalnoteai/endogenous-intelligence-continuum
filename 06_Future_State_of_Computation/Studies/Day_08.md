[Series index](../README.md) / From Science to Mathematics / 08 of 30

# Can Scientific Function Survive a Change of Substrate?

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

A controller that can release fractions of a unit has an advantage over a controller restricted to whole units. I separated this advantage from search quality in sixty simulated electrical stores. A four-candidate beam reached the best discrete value in 41 cases. An integer implementation checked against enumeration reached it in all sixty after a solver discrepancy was isolated. Continuous release improved the attainable value in 59 cases. A separate stock-budget solution confirmed every corrected discrete and continuous optimum.

## Additional test

With nonnegative withdrawals and a retention factor below one, stored energy falls monotonically. A feasible final balance therefore guarantees the earlier lower bounds in this model. In units of initial stock, a withdrawal at step j costs 1/(η × rʲ), where η is efficiency and r is retention, with steps numbered from one. I priced the reserve floor in the same units.

For indivisible units I searched the resulting budget by recursion. For divisible units I ranked value per unit of initial stock and filled the highest ranks first. Both calculations agreed with all sixty corrected optima within one millionth. The default solver’s exception was case 49 in one-based order. The alternative formulation explains why a fractional action can improve value even after every discrete solution is exact.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

There are two quite different reasons a proposed design might outperform an installed controller. The search might find a better sequence of legal commands, or the designer might have given it a valve capable of finer movements. The 19 misses by the beam and the 59 improvements with continuous release measure those two effects against the same discrete reference. Only the first can be recovered entirely by improving the discrete search.

Reserve transfers between domains through an obligation to retain usable capacity. The receiving domain supplies its own dynamics, conversion losses and actuator increments. Keeping those three elements explicit made it possible to recover a missed schedule and to distinguish better control hardware from better computation.

## Comparison scope

Continuous control has a larger feasible set. Its improvement is not evidence that the reasoning algorithm alone is superior.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) represents reserve as a stock connected to a delivery process. A biological reserve has a mobilization rate and a destination. In the microgrid I bind these roles to stored energy, discharge power and a load. Energy remaining in the battery and energy available at the load within one hour answer different questions. [4, 5]

Universal Bioclinical Systems Reasoning Language (UBSRL) evaluates the accessible quantity over the decision horizon. My dispatch compiler gives charge and discharge mutually exclusive branches, serves critical demand first and propagates the effect of current consumption into future availability. It constructs a mixed-integer problem from those relations and checks the proposed first action against a conventional controller using the same observations. [5]

## Table 1. Matched integer dispatch and a continuous relaxation. Grid ties count objectives within one millionth of enumeration. The integer row disables presolve. [7]

| Actions | Grid ties | Mean value | Below grid | Above grid |
| --- | --- | --- | --- | --- |
| beam | 41 | 23.217 | 19 | 0 |
| default | 59 | 24.083 | 1 | 0 |
| integer | 60 | 24.133 | 0 | 0 |
| continuous | 1 | 26.224 | 0 | 59 |

## Table 2. Four 36-hour simulations. Unmet service and terminal reserves are means. The study objective is averaged across traces, with lower scores preferred. [5, 8]

| Controller | Unmet routine (MWh) | Final reserve (MWh) | Mean score |
| --- | --- | --- | --- |
| Beam search | 97.2243 | 23.4345 | 36.6956 |
| Compiled dispatch | 96.9322 | 23.4345 | 36.6405 |

## Table 3. Unserved units for a single interruption. Inventory left refers to the combined design at the end of the event.

| Outage slots | Storage gap | Reroute gap | Combined gap | Inventory left |
| --- | --- | --- | --- | --- |
| 1 | 0 | 8 | 0 | 16 |
| 2 | 0 | 16 | 0 | 8 |
| 3 | 0 | 16 | 0 | 8 |
| 4 | 8 | 16 | 0 | 8 |
| 6 | 24 | 16 | 0 | 8 |
| 10 | 56 | 16 | 0 | 8 |

## Sources

[1] Csete & Doyle (2002). Reverse engineering of biological complexity. PMID 11872830. https://pubmed.ncbi.nlm.nih.gov/11872830/

[2] Sterbenz et al. (2010). Resilience and survivability in communication networks: Strategies, principles, and survey of disciplines. https://www.sciencedirect.com/science/article/pii/S1389128610000824

[3] Chaudhry, Miao & Rehman. Physiology, Cardiovascular. StatPearls. PMID 29630249. https://pubmed.ncbi.nlm.nih.gov/29630249/

[4] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL 3.3. Coordinated Construction and Recoverable Function. Research report.

[6] SciPy. Linear programming and integrality in linprog. https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html

[7] The Future State of Computation (2026). Experimental Edition, study 08. Methods, paired observations and analysis in Experiments, records/08* and outputs/08.csv.

[8] The Future State of Computation (2026). Architecture comparison 08. Data and calculations in Series_Data/Research, bench.py and Comparisons/08.csv.

[9] The Future State of Computation (2026). Reproducibility supplement, Study 08. Analysis code in studies.py, Tables/08.csv.

[10] Machamer, Darden & Craver (2000). Thinking about Mechanisms. https://www.cambridge.org/core/journals/philosophy-of-science/article/thinking-about-mechanisms/CF5B6D178B59809DBED15FF80D22A1EF

[11] NASA. Fault Tree Handbook with Aerospace Applications. https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Fault%20Tree%20Handbook_NASA.pdf#page=171

[12] Pearl (1995). Causal diagrams for empirical research. https://academic.oup.com/biomet/article-abstract/82/4/669/251647

[13] Kitano (2004). Biological robustness. PMID 15520792. https://pubmed.ncbi.nlm.nih.gov/15520792/

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
