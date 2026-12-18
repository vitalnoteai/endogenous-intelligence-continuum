[Series index](../README.md) / The Architecture of Superior Systems / 20 of 30

# How Integrated Mechanisms Generate New Capabilities

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

My planning controller acquired a set of procedures and a strategy for using them. Its combined advantage beyond the two individual contributions came from two of four problem graphs. I recovered the graph-level comparisons and built a second experiment to locate the circumstances under which useful information and an available action create value together. At 25% forecast accuracy, acting on the information in silence reduced modeled cost from 4,439 to 3,645.

## Additional test

The four graph contributions to the interaction were 1, 0, 0 and 1. Removing any one graph left a combined interaction of one or two additional successes. That calculation identifies the dependence of the result on a small number of graphs. The routing experiment offered a different way to examine the same issue.

Under equally likely disruptions and symmetric forecast errors, a warning with reliability p implies a disruption probability p. Silence implies probability 1 − p. I priced both outcomes using the same 500 training examples per setting. In the 25% condition, using both outcomes reduced the cost of the 2,000 later decisions from 4,439 to 3,645. At 90% both policies cost 3,365. A poor predictor can carry useful information when its errors have a predictable direction.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

On G1 and G4, giving the planner either resource alone left the score at two. Giving it both raised the score to three. G2 and G3 accounted for none of that extra interaction. A designer inspecting only the combined total could easily attribute an improvement to a library entry that needed a particular decision strategy before it had any value.

The benefit of integration can be assigned to specific circumstances. I would retain the graph, the available procedure, the observation that recruited it and the alternative the controller would otherwise have used. Those records make it possible to discover where coordination pays for itself.

## Comparison scope

Only two of the four graphs show a positive interaction. A universal synergy claim would exceed the evidence.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) can store the prerequisites, net resource changes, intermediate requirements and provenance of an acquired operation. A search policy has a different job. It determines when that operation is worth considering and which other branches merit expansion. Retaining those roles separately makes it possible to switch each one on and off. [2, 3]

Universal Bioclinical Systems Reasoning Language (UBSRL) checks whether a stored method can apply to the new goal. A missing prerequisite directs search to the provider that would establish it. When the method is applicable, its component actions are replayed to confirm that the predicted effect survives the actual sequence. This turns earlier work into a candidate operation for a new problem. [3]

## Table 1. Optimal solutions out of three scales for each graph. The specialist is the separate A* comparison. Each row uses the same underlying graph. [4]

| Graph | Neither | K | L | Both | Specialist |
| --- | --- | --- | --- | --- | --- |
| G1 | 2 | 2 | 2 | 3 | 2 |
| G2 | 1 | 3 | 1 | 3 | 1 |
| G3 | 1 | 2 | 1 | 2 | 1 |
| G4 | 2 | 2 | 2 | 3 | 2 |

## Table 2. Four problem graphs at three scales, with 50,000 attempts available per task. The last column charges the acquisition work to this test set. [3, 5]

| Planner | Optimal plans of 12 | Online attempts | With acquisition |
| --- | --- | --- | --- |
| A* | 6 | 390,988 | 390,988 |
| Original | 6 | 390,988 | 390,988 |
| Knowledge only | 9 | 224,147 | 231,420 |
| Strategy only | 6 | 385,186 | 473,713 |
| Combined | 11 | 166,121 | 254,704 |

## Table 3. Exact two-factor comparison. One indicates the mechanism is enabled. Each row covers the same six deadlines and travel times.

| Forecast | Route check | Missed | Total lateness | Express uses |
| --- | --- | --- | --- | --- |
| 0 | 0 | 4 | 7 | 0 |
| 0 | 1 | 3 | 4 | 3 |
| 1 | 0 | 2 | 3 | 0 |
| 1 | 1 | 1 | 1 | 2 |

## Sources

[1] C. B. Burgamy. The Recursive Intelligence Agent, experimental research manuscript.

[2] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[3] C. B. Burgamy (11 December 2026). Engineering the Capacity for Invention. BCSO and UBSRL research execution. Research report.

[4] The Future State of Computation (2026). Experimental Edition, study 20. Methods, paired observations and analysis in Experiments, records/20* and outputs/20.csv.

[5] The Future State of Computation (2026). Architecture comparison 20. Data and calculations in Series_Data/Research, bench.py and Comparisons/20.csv.

[6] Alon (2007). Network motifs: theory and experimental approaches. PMID 17510665. https://pubmed.ncbi.nlm.nih.gov/17510665/

[7] Kitano (2002). Systems biology: a brief overview. PMID 11872829. https://pubmed.ncbi.nlm.nih.gov/11872829/

[8] The Future State of Computation (2026). Reproducibility supplement, Study 20. Analysis code in studies.py, Tables/20.csv.

[9] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[10] Lipton & Steinhardt (2018). Troubling Trends in Machine Learning Scholarship. https://arxiv.org/abs/1807.03341

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
