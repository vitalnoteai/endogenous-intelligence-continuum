---
id: BCSO:0475
label: Measurement reliability
module: M15
parent: Quality
constraints: A03, A44, A45
predicates: none
links:
  - BCSOR:117 BCSO:0244 | quality of: reliability inheres in a measurement procedure applied under declared conditions
  - BCSOR:117 BCSO:0363 | quality of: reliability also inheres in an interpretation procedure (image reading, examination findings)
  - BCSOR:025 BCSO:0250 | contributes to: reliability bounds attainable validity but does not establish it
  - BCSOR:025 BCSO:0245 | contributes to: repeatability and reproducibility estimates feed the measurement uncertainty budget
  - BCSOR:111 BCSO:0107 | inhibited by: random error between observers, instruments or occasions lowers reliability
---
# BCSO:0475 Measurement reliability

## 1. Identity
ID BCSO:0475, label Measurement reliability, module M15 Measurement, Quantity & Data Semantics, release parent Quality (upper level).
Definition: "A quality of a measurement or interpretation procedure describing agreement among repeated results across observers, instruments or occasions for the same feature of interest."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A quality of a procedure in a declared population and setting, estimated from repeated results. Parent Quality fits; reliability is population-dependent, see field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the procedure, the source of variation (inter-observer, inter-instrument, test-retest), the population, the statistic (ICC, kappa, limits of agreement) and its value with confidence interval. Examples: inter-rater ICC for a continuous score; Cohen's kappa for a categorical finding [S1, high] [S2, high].
- Measurement validity BCSO:0250: whether the procedure measures what it claims; a reliable procedure can be consistently wrong.
- Measurement uncertainty BCSO:0245: the dispersion attributed to a single result; reliability is a property of the procedure across repetitions and contributes to uncertainty.
- Noise BCSO:0107: random variation; reliability summarizes how much of the observed variance is not noise.
- Calibration state BCSO:0248: systematic offset of an instrument; a miscalibrated instrument can be highly reliable.

## 4. Necessary conditions
- Repeated results on the same features of interest (by different observers, instruments or occasions).
- A declared population and conditions.
- An agreement statistic appropriate to the scale.

## 5. Required attributes
- `procedure_ref`, `variation_source` (inter-observer, inter-instrument, test-retest), `population`, `scale`, `statistic` (ICC form, kappa type, Bland-Altman limits), `value` with confidence interval, `n_subjects`, `n_raters`.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0244 Measurement procedure.
- quality of (BCSOR:117) BCSO:0363 Interpretation act: reading and examination procedures.
- contributes to (BCSOR:025) BCSO:0250 Measurement validity: the correlation of a measure with any criterion cannot exceed the square root of its reliability [S3, high].
- contributes to (BCSOR:025) BCSO:0245 Measurement uncertainty.
- inhibited by (BCSOR:111) BCSO:0107 Noise.

## 7. Domain profile bindings
Not warranted: reliability statistics are study results attached to procedures, not coded concepts in any named terminology profile.

## 8. Physiological exemplar
In the shock workup, capillary refill time, mottling scores and auscultatory findings depend on the observer; their kappa values, often moderate, limit how much they can add to diagnosis no matter how strongly the underlying sign relates to perfusion [authoring judgment]. Agreement between two methods for a continuous quantity (for example invasive and non-invasive blood pressure) is assessed by Bland-Altman limits of agreement rather than correlation [S4, high].

## 9. Failure and pathophysiology
Low reliability attenuates observed associations and bounds diagnostic accuracy [S3, high]. Kappa depends on prevalence and marginal distributions, so the same raters can show low kappa in a low-prevalence sample with high raw agreement [S7, high]. Correlation is not agreement: two methods can correlate highly yet disagree systematically [S4, high].

## 10. Observables and measurement
Paired or repeated ratings on a sample spanning the clinical range; ICC from variance components, kappa from a contingency table, Bland-Altman mean difference and limits of agreement [S1, high] [S2, high] [S4, high].

## 11. Temporal behaviour
Test-retest reliability depends on the interval: too short and memory inflates agreement, too long and true change lowers it. Reliability can drift with training, fatigue or instrument ageing [authoring judgment].

## 12. Clinical reasoning use
Question: if someone else measured this, or I measured it again, would I get the same answer? Ignoring reliability over-trusts single observer-dependent findings and treats changes within measurement error as real change [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: reliability is improved by training, standardization and instrument choice, not by clinical or pharmacological intervention on the patient.

## 14. Non-biological realization
Inter-annotator agreement for training labels, inter-model agreement, and run-to-run consistency of an agent's judgement on the same input. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
ICC = σ²_subjects / (σ²_subjects + σ²_raters + σ²_error), in forms that depend on model and whether absolute agreement or consistency is wanted [S1, high]. Cohen's kappa κ = (p_o − p_e) / (1 − p_e) [S2, high]. Bland-Altman limits: mean difference ± 1.96 SD of differences [S4, high]. Attenuation: r_observed ≤ sqrt(rel_x · rel_y) [S3, high].

## 16. Parameters and ranges
- ICC above which reliability is called excellent (one common guideline) | ICC_excellent | above 0.9 | dimensionless | [S5, moderate]
- ICC below which reliability is called poor (same guideline) | ICC_poor | below 0.5 | dimensionless | [S5, moderate]
- kappa band labelled substantial agreement | κ_substantial | 0.61 to 0.80 | dimensionless | [S6, moderate]
- Bland-Altman limits of agreement | LoA | mean difference ± 1.96 SD of differences | measurement unit | [S4, high]

## 17. Computational realization
A `Reliability` record attached to a procedure, with variation source, population, statistic, value and interval. RT05 widens the uncertainty of observer-dependent findings by it, refuses to call a change real when it lies within the procedure's smallest detectable change, and requires agreement statistics, not correlation, for method comparison. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It enters P006 EvidenceSufficient through the uncertainty policy: a finding from a procedure with poor reliability may not meet a profile's sufficiency threshold alone. [authoring judgment]

## 19. Executable check
`reliability(procedure, data)` returns a statistic with interval and its context. It refuses kappa for continuous data, refuses a correlation coefficient as an agreement measure, and refuses to report a statistic without the population and variation source.

## 20. Falsifier
If repeated measurements by different observers on the same subjects agreed no better than chance while the record declared high reliability, the record would be wrong for that population.

## 21. Competency questions
- How well do observers or instruments agree on this measure, in this population?
- Is this change larger than the measurement's repeatability?
- Does poor reliability explain the weak accuracy of this sign?

## 22. Axiom bindings
- A03 Observation-state separation: disagreement between observers is about observations, not about the state.
- A44 Procedure dependence: reliability belongs to a procedure, not to a quantity in the abstract.
- A45 Reference contextuality: reliability depends on the population and its spread.

## 23. Source register
- S1: Shrout PE and Fleiss JL, 1979, Intraclass correlations: uses in assessing rater reliability, Psychological Bulletin 86(2):420 to 428, doi:10.1037/0033-2909.86.2.420.
- S2: Cohen J, 1960, A coefficient of agreement for nominal scales, Educational and Psychological Measurement 20(1):37 to 46, doi:10.1177/001316446002000104.
- S3: Nunnally JC and Bernstein IH, 1994, Psychometric Theory, 3rd edition, McGraw-Hill, New York; reliability and attenuation; page to confirm.
- S4: Bland JM and Altman DG, 1986, Statistical methods for assessing agreement between two methods of clinical measurement, Lancet 1(8476):307 to 310, doi:10.1016/S0140-6736(86)90837-8.
- S5: Koo TK and Li MY, 2016, A guideline of selecting and reporting intraclass correlation coefficients for reliability research, Journal of Chiropractic Medicine 15(2):155 to 163, doi:10.1016/j.jcm.2016.02.012.
- S6: Landis JR and Koch GG, 1977, The measurement of observer agreement for categorical data, Biometrics 33(1):159 to 174, doi:10.2307/2529310.
- S7: Feinstein AR and Cicchetti DV, 1990, High agreement but low kappa: I. The problems of two paradoxes, Journal of Clinical Epidemiology 43(6):543 to 549, doi:10.1016/0895-4356(90)90158-L.

## 24. Known gaps and limitations
Release finding: the definition treats reliability as a quality of the procedure, but its value depends on the population's spread (ICC rises with between-subject variance) and, for kappa, on prevalence [S7, high]; a profile must carry the population with every value. Benchmarks (Landis-Koch, Koo-Li) are conventions, not empirical cut-offs. No sourced kappa for a shock sign is given; field 8 keeps the shock case at the level of authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
