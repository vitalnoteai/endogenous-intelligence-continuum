[Series index](../README.md) / The Architecture of Superior Systems / 17 of 30

# When Performance Conceals the Progressive Loss of Capability

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

The clinically familiar distinction between a maintained output and the capacity to recover becomes measurable when every recovery must fit within several budgets. I reconstructed 3,840 paired decisions from their individual resource costs. A fixed redesign gained 1,256 completions and lost 20. A selector that evaluated the obligations before choosing a path gained 1,248 and retained every previously feasible recovery. With both budgets reduced by one fifth and actions frozen, the selector retained all 498 recoveries still feasible under the old design.

## Additional test

I recomputed feasibility directly from the paired resource charges. To isolate sensitivity to the budget I kept each recorded action fixed and scaled both limits together to 95%, 90% and 80% of their original values. This measures an existing policy after a funding cut. It gives the selector no opportunity to revise its choice.

At 80%, the old design completed 498 modeled recoveries, the fixed redesign completed 1,644 and the retained choices completed 1,680. Every case feasible under the old design at the lower budget remained feasible under the selector. The 3,840 observations came from 48 underlying cases, each evaluated repeatedly. The stronger result is the absence of a lost recovery in any of those 48 groups under this particular contraction.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

The selector gave up eight of the gains available from the fixed redesign and kept twenty recoveries that the redesign would have lost. The net difference of twelve understates what changed for the twenty workloads that already had a working recovery path. Those workloads are the reason I want an upgrade evaluated against each existing obligation.

I measure reserve against a particular recovery path because the resource that becomes limiting can change with the intervention. The value of the selector was its ability to retain a working path when the replacement would exhaust something the original still had enough of.

## Comparison scope

The paired cases are modeled feasibility outcomes, not clinical recoveries or independent field deployments.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) distinguishes the measured function from the support sustaining it. I record consumption against each finite resource separately. A recovery path may draw on one resource at startup and another throughout maintenance. Even an interval with no visible progress can consume part of the budget. [4, 8]

I wanted that distinction available to a computational system in a form precise enough to challenge. Universal Bioclinical Systems Reasoning Language (UBSRL) separates compensated function from strained compensation. The first requires output within target, a persistent deficit and active support. The second also requires elevated control effort and evidence of inadequate reserve, excessive burden or an adverse sustainability trend. [1, 2, 3, 4]

## Table 1. Counts relative to the old design. Intervals are percentile ranges for the percentage-point change in feasibility under clustered resampling. [9]

| Policy | Feasible | Gain | Loss | 95% Δ points |
| --- | --- | --- | --- | --- |
| Old | 976 | 0 | 0 | 0.00 to 0.00 |
| Fixed new | 2212 | 1256 | 20 | 31.72 to 32.60 |
| Selector | 2224 | 1248 | 0 | 32.11 to 32.84 |

## Table 2. Two distinct study cohorts with modeled resource charges. Gains and losses are paired with the original design within each cohort. [8, 10]

| Design comparison | Scenarios | New completions | Lost completions |
| --- | --- | --- | --- |
| Paired redesign | 4,608 | 1,602 | 8 |
| Prospective choice | 3,840 | 1,248 | 0 |

## Table 3. Service trajectory by slot. The first three columns after time describe the allocation. Reserve measures remaining immediate headroom at the current demand.

| Slot | Primary | Backup use | External output | Reserve | Unserved |
| --- | --- | --- | --- | --- | --- |
| 0 | 95 | 0 | 80 | 40 | 0 |
| 1 | 90 | 0 | 80 | 35 | 0 |
| 2 | 85 | 0 | 80 | 30 | 0 |
| 3 | 80 | 0 | 80 | 25 | 0 |
| 4 | 75 | 5 | 80 | 20 | 0 |
| 5 | 70 | 10 | 80 | 15 | 0 |
| 6 | 65 | 15 | 80 | 10 | 0 |
| 7 | 60 | 20 | 80 | 5 | 0 |
| 8 | 55 | 25 | 80 | 0 | 0 |
| 9 | 50 | 25 | 75 | 0 | 5 |
| 10 | 45 | 25 | 70 | 0 | 10 |

## Sources

[1] Vincent & De Backer (2013). Circulatory shock. PMID 24171518. https://pubmed.ncbi.nlm.nih.gov/24171518/

[2] Standl et al. (2018). The Nomenclature, Definition and Distinction of Types of Shock. PMID 30573009. https://pubmed.ncbi.nlm.nih.gov/30573009/

[3] Kregel et al. (2022). Shock-Induced Endothelial Dysfunction is Present in Patients With Occult Hypoperfusion After Trauma. PMID 34905531. https://pubmed.ncbi.nlm.nih.gov/34905531/

[4] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[5] Chaudhry, Miao & Rehman. Physiology, Cardiovascular. StatPearls. PMID 29630249. https://pubmed.ncbi.nlm.nih.gov/29630249/

[6] Modell et al. (2015). A physiologist's view of homeostasis. PMID 26628646. https://pubmed.ncbi.nlm.nih.gov/26628646/

[7] Sterling (2012). Allostasis: a model of predictive regulation. PMID 21684297. https://pubmed.ncbi.nlm.nih.gov/21684297/

[8] C. B. Burgamy (11 November 2026). Resource-Specific Recovery Obligations and Prospective Architecture Selection. RC-2026-01, computational study.

[9] The Future State of Computation (2026). Experimental Edition, study 17. Methods, paired observations and analysis in Experiments, records/17* and outputs/17.csv.

[10] The Future State of Computation (2026). Architecture comparison 17. Data and calculations in Series_Data/Research, bench.py and Comparisons/17.csv.

[11] The Future State of Computation (2026). Reproducibility supplement, Study 17. Analysis code in studies.py, Tables/17.csv.

[12] Jardine et al. (2006). A review on machinery diagnostics and prognostics implementing condition-based maintenance. https://www.sciencedirect.com/science/article/pii/S0888327005001512

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
