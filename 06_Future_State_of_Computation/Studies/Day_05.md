[Series index](../README.md) / The Scientific Inheritance / 05 of 30

# Medicine as a Science of Deliberate System Transformation

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

An intervention can be well chosen and still cost more to select than its benefit justifies. I traced adaptive and batch inspection through forty matched disruptions. Both restored the same amount of verified work. Adaptive diagnosis avoided four units of inspection work in four identifiable cases. Repricing those observations gives an explicit rule for when selective investigation is worth implementing. Leaving out one pathway at a time shifted the break-even price from 0.95 to 1.27 units per avoided observation.

## Additional test

The archive contains two traces per disruption. A generic policy field calls both traces adaptive. I identified the arms from the paired execution order in the generator and reconciled each trace against its cost, completed work and requested measurements. In the first pair the batch controller read ports and workers. The sequential controller resolved the choice after reading ports. The paired observations, including that difference, survived a fresh execution.

I removed each pathway in turn with both of its disruptions. Sixteen omissions preserved all four savings. Four left only three. At a maintenance charge of 0.1 per episode, the break-even price per avoided reading ranged from 0.95 to 1.27 over the remaining 38 episodes. A service with a different mix of faults could cross that boundary without any change in the quality of diagnosis.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

Four saved observations across forty disruptions give a particularly clear purchasing rule. With an added coordination charge of 0.1 per episode, the entire saving disappears at a price of one per observation. I would want a diagnostic system to know that threshold before spending more time deciding what to measure.

I learned to ask what a new observation would change about an intervention. The computational version has a second question. How frequently does it change the next action enough to repay the work of asking? In this experiment those two questions turn a small average saving into a precise operating decision.

## Comparison scope

The four saved observations do not establish a general advantage. At low observation prices the extra reasoning can cost more than it saves.

## Mechanism and representation

A treatment order, a delivered amount and a measured response have different causes and different times. I preserve those distinctions in Bioclinical Source Ontology (BCSO) by linking an intended action to its target, its delivery channel, the observation expected to change and the interval in which to look for it. A mismatch can then point to a specific part of the chain. [6]

Universal Bioclinical Systems Reasoning Language (UBSRL) uses the record to compare what competing explanations predict. When two faults produce identical output rates in a service queue, intermediate counters can separate them. The controller chooses a measurement, directs repair to the implicated stage and checks the resulting work. The clinical question that survives the transfer is whether the intended mechanism actually changed. [7, 8]

## Table 1. Net savings across forty episodes. Positive entries favor sequential inspection. The final column subtracts four units of total overhead. [9]

| Extra reading price | Batch minus adaptive | With 0.1 overhead |
| --- | --- | --- |
| 0 | 0 | -4.0 |
| 0.25 | 1.0 | -3.0 |
| 0.5 | 2.0 | -2.0 |
| 1 | 4 | 0.0 |
| 2 | 8 | 4.0 |
| 4 | 16 | 12.0 |

## Table 2. Forty matched software faults per policy. Job-ticks sum the number of jobs waiting over time. Work includes the model’s inspection, repair and support charges. [7, 10]

| Controller | Verified jobs | Backlog in job-ticks | Work units |
| --- | --- | --- | --- |
| Observe | 1,600 | 4,960 | 400 |
| Temporary support | 1,840 | 2,800 | 880 |
| Batch inspection | 2,640 | 80 | 888 |
| Adaptive diagnosis | 2,640 | 80 | 884 |

## Table 3. Outcomes per 100 potential purchases. The first four rows form a two-factor comparison. The admission restriction changes the composition of the observed queue.

| Intervention | Accepted | Completed | Unfinished | Turned away |
| --- | --- | --- | --- | --- |
| Baseline | 100 | 50 | 50 | 0 |
| Add workers | 100 | 50 | 50 | 0 |
| Repair gateway | 100 | 60 | 40 | 0 |
| Both repairs | 100 | 90 | 10 | 0 |
| Limit entry | 50 | 50 | 0 | 50 |

## Sources

[1] Holford & Sheiner (1981). Understanding the dose-effect relationship: clinical application of pharmacokinetic-pharmacodynamic models. PMID 7032803. https://pubmed.ncbi.nlm.nih.gov/7032803/

[2] Dumont & Ansermino (2013). Closed-loop control of anesthesia: a primer for anesthesiologists. PMID 23835456. https://pubmed.ncbi.nlm.nih.gov/23835456/

[3] Haynes et al. (2009). A surgical safety checklist to reduce morbidity and mortality in a global population. PMID 19144931. https://pubmed.ncbi.nlm.nih.gov/19144931/

[4] Vincent & De Backer (2013). Circulatory shock. PMID 24171518. https://pubmed.ncbi.nlm.nih.gov/24171518/

[5] National Academies (2015). Improving Diagnosis in Health Care, chapter 2, The Diagnostic Process. https://www.ncbi.nlm.nih.gov/books/NBK338593/

[6] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[7] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[8] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[9] The Future State of Computation (2026). Experimental Edition, study 05. Methods, paired observations and analysis in Experiments, records/05* and outputs/05.csv.

[10] The Future State of Computation (2026). Architecture comparison 05. Data and calculations in Series_Data/Research, bench.py and Comparisons/05.csv.

[11] Hernán & Robins. Causal Inference: What If. https://miguelhernan.org/whatifbook

[12] Pearl (1995). Causal diagrams for empirical research. https://academic.oup.com/biomet/article-abstract/82/4/669/251647

[13] The Future State of Computation (2026). Reproducibility supplement, Study 05. Analysis code in studies.py, Tables/05.csv.

[14] Google, Site Reliability Engineering. Handling Overload. https://sre.google/sre-book/handling-overload/

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
