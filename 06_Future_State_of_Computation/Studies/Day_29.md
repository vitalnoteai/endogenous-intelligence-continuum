[Series index](../README.md) / The Emergence of Superior Intelligence / 29 of 30

# The Scientific Conditions Necessary for Superintelligence

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

I tested whether a general resource planner could preserve the exact solution of assignment problems drawn from an external scientific software project. The acceptance condition was exact agreement on every case. All three implementations met it. Their latency ordering supplies an equally important result. Once the task was recognized as assignment, the dedicated solver was the fastest way to execute it. A rectangular extension produced 3,125 exact plans, 970 planner refusals and one empty input rejected before dispatch.

## Additional test

I extended the matching experiment to three rows and four columns. Each of the twelve possible connections could be present or absent, giving 4,096 patterns. Every row needed one distinct column. I held edge prices positive, used a separate dynamic program and checked each instance against a dedicated assignment solver.

There were 3,125 feasible patterns. Every returned plan used three distinct columns and achieved the minimum. The planner rejected 970 infeasible nonempty inputs. The adapter rejected the empty input before dispatch. This accounts for every pattern without giving the solver credit for a decision made elsewhere. The test measures fidelity of translation and refusal within one formal problem family. Intelligence across unfamiliar domains requires other evidence.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

The twenty checks came from five base inputs. That distinction matters because several transformations of one problem can reveal a translation error while supplying little evidence about a different kind of problem. Here the useful result is that the planner preserved the optimum through the tested transformations and had a faster specialist available for this recognized structure.

The scientific conditions for a larger claim begin with the ability to separate recognizing a problem, constructing its representation and solving the representation. The verified translation gives a machine a reliable execution path. Whether it can derive a new path from unfamiliar evidence is a distinct and increasingly consequential question.

## Comparison scope

The external fixture set is small and the specialist is faster. Superintelligence is a research objective, not an established result.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) can preserve which relationships a task requires, which programs supplied them and which evidence was available during construction. This makes it possible to organize an evaluation around unfamiliar dependencies. A new name for a familiar request tells us little about how a machine will respond to a different resource relationship. [4]

Universal Bioclinical Systems Reasoning Language (UBSRL) resolves a requested function against the available providers. An unmatched dependency identifies a capability to seek. The engine can compose a procedure from earlier operations, calculate the conditions under which it should work and replay it on the new structure. A record of the parent operations lets an evaluator distinguish reuse from additional search. [5, 6]

## Table 1. Twenty checks from five base matrices. The checks include order transformations and different objectives. Latencies include translation for the general methods. [9]

| Method | Base inputs | Checks | Exact | Median ms |
| --- | --- | --- | --- | --- |
| assignment | 5 | 20 | 20 | 0.0112 |
| A* | 5 | 20 | 20 | 0.5201 |
| optimized | 5 | 20 | 20 | 0.789 |

## Table 2. Twenty reserved software planning tasks. All three methods reached every reference decision. Worker time is aggregated across requests. [6, 10]

| Planner | Optimal plans | Correct refusals | Attempts | Worker time (s) |
| --- | --- | --- | --- | --- |
| A* | 15 | 5 | 34,465 | 0.825 |
| Original | 15 | 5 | 31,826 | 0.773 |
| Optimized | 15 | 5 | 12,770 | 0.790 |

## Table 3. Illustrative percentages solved at three observation budgets. Gains are percentage points. Assistance is a difference in experimental conditions.

| Learner | Initial % | At 10 % | At 100 % | Gain 0 to 10 | Gain 10 to 100 |
| --- | --- | --- | --- | --- | --- |
| High prior | 80 | 83 | 87 | 3 | 4 |
| Rapid | 30 | 75 | 87 | 45 | 12 |
| Delayed | 30 | 40 | 90 | 10 | 50 |
| Assisted | 30 | 85 | 95 | 55 | 10 |

## Sources

[1] Chollet (2019), preprint. On the Measure of Intelligence. https://arxiv.org/abs/1911.01547

[2] Lake et al. (2017). Building machines that learn and think like people. PMID 27881212. https://pubmed.ncbi.nlm.nih.gov/27881212/

[3] Sutton & Barto (2018). Reinforcement Learning. An Introduction, 2nd edition. https://mitpress.mit.edu/9780262039246/reinforcement-learning/

[4] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL 3.5. Generating Scientific Construction Procedures from Functional Goals. Research report.

[6] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[7] SciPy. Rectangular linear sum assignment. https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linear_sum_assignment.html

[8] SciPy contributors. Weighted matching test fixtures, version 1.17.0, test_matching.py. https://github.com/scipy/scipy/blob/v1.17.0/scipy/sparse/csgraph/tests/test_matching.py

[9] The Future State of Computation (2026). Experimental Edition, study 29. Methods, paired observations and analysis in Experiments, records/29* and outputs/29.csv.

[10] The Future State of Computation (2026). Architecture comparison 29. Data and calculations in Series_Data/Research, bench.py and Comparisons/29.csv.

[11] Mitchell et al. (2019). Model Cards for Model Reporting. https://research.google/pubs/model-cards-for-model-reporting/

[12] Sambasivan et al. (2021). "Everyone wants to do the model work, not the data work": Data Cascades in High-Stakes AI. https://research.google/pubs/everyone-wants-to-do-the-model-work-not-the-data-work-data-cascades-in-high-stakes-ai/

[13] The Future State of Computation (2026). Reproducibility supplement, Study 29. Analysis code in studies.py, Tables/29.csv.

[14] The Future State of Computation, research supplement. Maintenance and policy-search experiments, trial.py, scenarios.csv, summary.csv and search.csv (2026).

[15] C. B. Burgamy. The Recursive Intelligence Agent, experimental research manuscript.

[16] Moons et al. (2015). Transparent Reporting of a Multivariable Prediction Model for Individual Prognosis or Diagnosis. Explanation and Elaboration. https://pubmed.ncbi.nlm.nih.gov/25560730/

[17] Brier (1950). Verification of forecasts expressed in terms of probability. Monthly Weather Review 78, 1–3. https://journals.ametsoc.org/view/journals/mwre/78/1/1520-0493_1950_078_0001_vofeit_2_0_co_2.xml

[18] NIST. AI Risk Management Framework. https://www.nist.gov/itl/ai-risk-management-framework?hl=en-US

[19] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[20] Wolpert & Macready (1997). No free lunch theorems for optimization. https://research.ibm.com/publications/no-free-lunch-theorems-for-optimization

[21] Lipton & Steinhardt (2018). Troubling Trends in Machine Learning Scholarship. https://arxiv.org/abs/1807.03341

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
