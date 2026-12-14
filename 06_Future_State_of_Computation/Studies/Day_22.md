[Series index](../README.md) / Establishing Computational Superiority / 22 of 30

# From a Scientific Mechanism to a Working Computational Architecture

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

I built a maintenance controller that distinguishes a fresh warning from one whose useful life has expired. In 6,000 modeled decisions a current warning reduced mean loss from 1.5267 to 0.7890. Shuffling exactly the same number of delays raised mean loss to 1.6957. The information carried by the warning explains a benefit that waiting by itself could not reproduce. None of 9,999 randomly reassigned delay schedules matched the cost of acting on the current signal.

## Additional test

The current signal avoided 561 incidents relative to immediate action while consuming 1,184 waiting slots. If waiting costs one unit per slot, the break-even incident price is 1,184 divided by 561, about 2.11. The original experiment charged ten. The practical value of a warning changes when that price changes.

I drew 9,999 other placements of exactly 1,184 delays, sampling slots without replacement within each placement. None matched the current signal’s cost of 4,734. The mean random-placement cost was 10,362.31. This comparison holds the simulated hazards fixed. It isolates the timing information carried by the signal in those records, without estimating how a particular field sensor will perform.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

The current and shuffled policies each consumed 1,184 waiting slots. The difference was 544 incidents. A delay is an action with a cost, and the timestamp determines whether the action still has a reason. A warning mechanism transferred to a slower network should carry its useful lifetime along with its meaning.

A machine can improve a decision by generating a small additional operation. Here that operation is a fresh measurement whose value can be priced before the controller orders it. The shuffled comparison identifies which part of the gain belongs to the information.

## Comparison scope

The comparison validates the modeled warning relationship. Field warning accuracy and calibration remain untested.

## Mechanism and representation

I represent a route in Bioclinical Source Ontology (BCSO) through its endpoints, the operating mode that enables it, the action that changes that mode and the resource the action consumes. East and west are alternate modes of the same equipment. Treating them as two independent links would overstate what the equipment can do. [3, 4]

Universal Bioclinical Systems Reasoning Language (UBSRL) can work backward from an eastbound delivery to the required switch position. If the position is unknown, the next requirement is an observation. If the position is west, the next requirement is a mode change with a switch pack available. The bypass offers a separate branch with a cost of four. The planner can now price the alternatives against the rest of the route. [1, 4]

## Table 1. Total slots waited, incident counts and mean combined costs. Each policy faced the same 6,000 decision opportunities. [5]

| Observation | Wait slots | Incidents | Mean cost |
| --- | --- | --- | --- |
| None | 0 | 916 | 1.5267 |
| Current | 1184 | 355 | 0.789 |
| Delayed | 1239 | 925 | 1.7482 |
| Shuffled | 1184 | 899 | 1.6957 |

## Table 2. Mode-dependent routing under three demand scales and two resource budgets. Both planners used the same action costs and terminal requirements. [4, 6]

| Planner | Optimal plans | Correct refusals | Open cases | Attempts |
| --- | --- | --- | --- | --- |
| A* | 3 | 3 | 0 | 38,088 |
| Optimized planner | 3 | 3 | 0 | 3,672 |

## Table 3. Maintenance decisions on the complete grid. History and both refer to a three-reading requirement. Fixed always waits until at least slot four.

| Policy | Cases | Loss | Delay | Cases with loss |
| --- | --- | --- | --- | --- |
| both | 30 | 180 | 116 | 6 |
| fixed | 30 | 0 | 138 | 0 |
| history | 30 | 360 | 52 | 12 |
| immediate | 30 | 360 | 0 | 12 |
| reverse | 30 | 180 | 69 | 6 |
| warning | 30 | 180 | 69 | 6 |

## Sources

[1] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[2] Kitano (2004). Biological robustness. PMID 15520792. https://pubmed.ncbi.nlm.nih.gov/15520792/

[3] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[4] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[5] The Future State of Computation (2026). Experimental Edition, study 22. Methods, paired observations and analysis in Experiments, records/22* and outputs/22.csv.

[6] The Future State of Computation (2026). Architecture comparison 22. Data and calculations in Series_Data/Research, bench.py and Comparisons/22.csv.

[7] The Future State of Computation, research supplement. Maintenance and policy-search experiments, trial.py, scenarios.csv, summary.csv and search.csv (2026).

[8] Pearl (1995). Causal diagrams for empirical research. https://academic.oup.com/biomet/article-abstract/82/4/669/251647

[9] Lipton & Steinhardt (2018). Troubling Trends in Machine Learning Scholarship. https://arxiv.org/abs/1807.03341

[10] Jardine et al. (2006). A review on machinery diagnostics and prognostics implementing condition-based maintenance. https://www.sciencedirect.com/science/article/pii/S0888327005001512

[11] Sterbenz et al. (2010). Resilience and survivability in communication networks: Strategies, principles, and survey of disciplines. https://www.sciencedirect.com/science/article/pii/S1389128610000824

[12] The Future State of Computation (2026). Reproducibility supplement, Study 22. Analysis code in studies.py, Tables/22.csv.

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
