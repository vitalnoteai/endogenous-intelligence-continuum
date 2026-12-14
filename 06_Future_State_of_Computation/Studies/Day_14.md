[Series index](../README.md) / Reconstructing Computation / 14 of 30

# Engineering Computation That Understands Its Own Condition

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

I examined which diagnostic decisions actually improved when multiple faults shared observations. Across 21 paired episodes the shared strategy cost less in sixteen and took longer in six. A second test introduced a clock error that neither of two familiar repairs could resolve. An independent receipt supplied enough information to recognize every out-of-catalog case in the constructed set. With two units of clock uncertainty, retaining every compatible explanation replaced 46 erroneous decisions with 46 deferrals.

## Additional test

The 98 unresolved episodes offered a controlled test. In the simulated model the true offset was either zero or at least three time units. I perturbed the independent clock in both directions by the specified error bound. Each bound therefore generated 196 decisions. I compared a fixed cutoff of 1.5 with a rule that retained every explanation compatible with the uncertainty interval.

At a bound of two units the cutoff made 46 mistakes. The interval rule withheld 46 decisions and classified the other 150 correctly. At four units it withheld 53. Its protection depends on a credible error bound. A reading can justify fixing a clock only if the instrument used to establish the discrepancy has enough resolving power to distinguish the alternatives.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

Sharing observations saved 32 units of diagnostic charge across the paired episodes while adding one unit of aggregate time. A team judged on time to recovery would read that ledger differently from a team paying for each test. An independent clock becomes particularly valuable when every inexpensive observation carries the same timing error.

A machine demonstrates an important part of self-assessment when it recognizes that a familiar repair no longer explains the record. The practical gain is a specific next action. Verify the shared time source before rebuilding a healthy index or replacing a valid parent.

## Comparison scope

The fault families and extra observation were supplied. Recognition of arbitrary novel faults has not been established.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) gives a lookup, its index and the source behind that index separate identities. Each observation has a cost and a delivery time. A hypothesis predicts what an inspection will return. This arrangement gives the machine a way to find the particular unknown that separates two repairs. [5, 6]

Universal Bioclinical Systems Reasoning Language (UBSRL) evaluates the alternatives against the available evidence. An active parent supports repairing an unavailable index. A retired parent requires a new binding. Inspecting the parent costs one unit and one tick in the model, compared with three units and two ticks for the broader inspection. The engine can request the narrower observation and update the eligible actions when it arrives. [6]

## Table 1. Paired differences versus fixed order on the original 21 episodes. Negative values favor the candidate. Outcome agreement was 21 of 21. [8]

| Measure | Better | Tied | Worse | Min Δ | Max Δ | Net |
| --- | --- | --- | --- | --- | --- | --- |
| charge | 16 | 3 | 2 | -6 | 1 | -32 |
| time | 5 | 10 | 6 | -2 | 2 | 1 |

## Table 2. Six individual faults and their fifteen pairwise combinations. Charges and elapsed ticks are totals across cases. [7, 9]

| Investigation | Cases resolved | Charge units | Ticks |
| --- | --- | --- | --- |
| Fixed order | 21 | 387 | 261 |
| Separate actions | 21 | 371 | 287 |
| Shared actions | 21 | 355 | 262 |

## Table 3. Illustrative measurement choices. Positive mass is the probability of the positive outcome. Price and net gain use the same utility scale.

| Observation | Positive mass | Bits | Accuracy after % | Price | Net gain |
| --- | --- | --- | --- | --- | --- |
| Ambient | 0.4 | 0.971 | 70.0 | 8 | 22.0 |
| Airflow | 0.3 | 0.8813 | 70.0 | 1 | 29.0 |
| Calibration | 0.2 | 0.7219 | 60.0 | 1 | 19.0 |
| Friction | 0.1 | 0.469 | 50.0 | 2 | 8.0 |
| Blend | 0.5 | 1.0 | 70.0 | 15 | 15.0 |

## Sources

[1] Kalman (1960). A New Approach to Linear Filtering and Prediction Problems. DOI 10.1115/1.3662552. https://doi.org/10.1115/1.3662552

[2] Rao & Ballard (1999). Predictive coding in the visual cortex: a functional interpretation of some extra-classical receptive-field effects. PMID 10195184. https://pubmed.ncbi.nlm.nih.gov/10195184/

[3] National Academies (2015). Improving Diagnosis in Health Care, chapter 2, The Diagnostic Process. https://www.ncbi.nlm.nih.gov/books/NBK338593/

[4] Åström & Murray. Feedback Systems. An Introduction for Scientists and Engineers, 2nd edition. https://www.cds.caltech.edu/~murray/FBS/Second_Edition.html

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[6] C. B. Burgamy (11 December 2026). Engineering the Capacity for Invention. BCSO and UBSRL research execution. Research report.

[7] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[8] The Future State of Computation (2026). Experimental Edition, study 14. Methods, paired observations and analysis in Experiments, records/14* and outputs/14.csv.

[9] The Future State of Computation (2026). Architecture comparison 14. Data and calculations in Series_Data/Research, bench.py and Comparisons/14.csv.

[10] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[11] Shannon (1948). A Mathematical Theory of Communication. https://onlinelibrary.wiley.com/doi/10.1002/j.1538-7305.1948.tb01338.x

[12] The Future State of Computation (2026). Reproducibility supplement, Study 14. Analysis code in studies.py, Tables/14.csv.

[13] NIST. AI Risk Management Framework. https://www.nist.gov/itl/ai-risk-management-framework?hl=en-US

[14] Shreffler & Huecker. Diagnostic Testing Accuracy. Sensitivity, Specificity, Predictive Values and Likelihood Ratios. PMID 32491423. https://pubmed.ncbi.nlm.nih.gov/32491423/

[15] Moons et al. (2015). Transparent Reporting of a Multivariable Prediction Model for Individual Prognosis or Diagnosis. Explanation and Elaboration. https://pubmed.ncbi.nlm.nih.gov/25560730/

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
