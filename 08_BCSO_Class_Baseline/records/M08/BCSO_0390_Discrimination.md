---
id: BCSO:0390
label: Discrimination
module: M08
parent: BCSO:0815
constraints: A31, A45, A60
predicates: none
links:
  - BCSOR:117 BCSO:0376 | quality of: a prediction model's ranking of cases above non-cases
  - BCSOR:117 BCSO:0119 | quality of: a continuous or multilevel diagnostic test across all cut-offs
  - BCSOR:118 BCSO:0387 | member of: the family of diagnostic accuracy properties, as its threshold-free member
  - BCSOR:066 BCSO:0213 | has boundary condition: the spectrum and case mix in which the ROC curve was estimated
  - BCSOR:032 BCSO:0104 | has uncertainty: the sampling uncertainty of the AUROC (confidence interval)
---
# BCSO:0390 Discrimination

## 1. Identity
ID BCSO:0390, label Discrimination, module M08 Diagnostic Reasoning, release parent BCSO:0815 Predictive performance (RC-3.0 draft, Tier 2).
Definition: "A diagnostic accuracy property describing how well results separate cases with and without the target condition across all positivity criteria, summarized by the ROC curve and its area."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality of a test-in-use or model-in-use, threshold-free, relative to a target condition, reference standard and population. Parent Predictive performance fits for models; the definition calls it "a diagnostic accuracy property", which would make Diagnostic accuracy BCSO:0387 the natural parent (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: qSOFA's discrimination for in-hospital mortality among encounters with suspected infection outside the ICU; lactate's discrimination for occult hypoperfusion; an ML deterioration score's AUROC.
- Diagnostic accuracy BCSO:0387: the family; discrimination is its threshold-free member.
- Diagnostic sensitivity BCSO:0374 and specificity BCSO:0375: at one cut-off; the ROC curve is the set of all their pairs.
- Probabilistic calibration BCSO:0378: whether predicted probabilities match observed frequencies. A model can discriminate well and be badly calibrated (all risks doubled keeps AUROC unchanged).
- Clinical utility (net benefit): depends on a threshold and consequences; AUROC does not.

## 4. Necessary conditions
- A continuous or ordinal result (or score).
- A target condition with a reference standard.
- Evaluation across all positivity criteria. A single cut-off gives sensitivity and specificity, not discrimination.

## 5. Required attributes
- `index_ref` (test or model and version), `target_condition`, `reference_standard`, `population` and setting (A45), `n_cases`, `n_noncases`, `auroc` with `ci95` and method (DeLong or bootstrap), optional `roc_points[]`, `partial_auc` region if used, `comparison` (to another index on the same cases).

## 6. Connections
- is_a BCSO:0815 Predictive performance (release parent).
- quality of (BCSOR:117) BCSO:0376 Prediction model.
- quality of (BCSOR:117) BCSO:0119 Diagnostic test.
- member of (BCSOR:118) BCSO:0387 Diagnostic accuracy.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.

## 7. Domain profile bindings
Not warranted: discrimination is a statistical property reported in studies (TRIPOD, STARD), not a coded clinical concept.

## 8. Physiological exemplar
In the Sepsis-3 validation cohorts, among encounters with suspected infection outside the ICU, qSOFA discriminated in-hospital mortality with AUROC 0.81, SOFA 0.79 and SIRS criteria 0.76; inside the ICU, SOFA (0.74) outperformed qSOFA (0.66) [S1, moderate]. The same score discriminates differently in a different spectrum, which is why the ICU and ward numbers differ. [authoring judgment]

## 9. Failure and pathophysiology
AUROC is insensitive to calibration and to how a model performs at the thresholds that matter clinically, and it changes little when a useful new predictor is added to a strong model [S2, moderate]. It depends on case mix: a sample spanning very sick and very well patients inflates AUROC compared with the undifferentiated patients in whom the test is used [S3, high]. Optimism: AUROC measured on development data overstates performance in new data. [authoring judgment]

## 10. Observables and measurement
Estimated as the Mann-Whitney statistic (the proportion of case-non-case pairs ranked correctly), with confidence intervals by DeLong's method or bootstrap; two correlated AUROCs compared on the same cases by DeLong's test [S4, high] [S5, high]. Reported with calibration and, for models, net benefit [S3, high].

## 11. Temporal behaviour
Discrimination depends on when the score is measured relative to the outcome: early in haemorrhage, heart rate and lactate discriminate poorly; later, well. Model AUROC decays with dataset shift and must be monitored after deployment. [authoring judgment]

## 12. Clinical reasoning use
Question: does this test or score rank patients by their likelihood of the target condition at all, regardless of cut-off? Useful to compare candidate tests on the same patients and to screen out tests with no signal (AUROC near 0.5). The error from relying on it alone is to deploy a well-ranking but miscalibrated model or one that performs poorly at the operating threshold [S2, moderate].

## 13. Intervention and pharmacological evidence
Treatment changes discrimination: in a cohort where some patients were treated early because of a high score, the outcome is altered and the measured AUROC is biased (treatment paradox). Beta-blockade lowers the discrimination of heart-rate-based shock scores [Evidence: mechanistic] [authoring judgment].

## 14. Non-biological realization
AUROC of an anomaly detector or an intrusion classifier on labelled data; ranking quality of a risk scorer, with the same independence from threshold and the same blindness to calibration. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
For score S, cases D=1 and non-cases D=0: ROC(c) = {(1 − Sp(c), Se(c)) : c ∈ ℝ}; AUROC = ∫_0^1 Se(Sp^(−1)(1 − u)) du = P(S_1 > S_0) + ½P(S_1 = S_0), estimated by the Mann-Whitney U / (n_1 n_0) [S4, high]. AUROC = 0.5 means no discrimination; 1.0 perfect.

## 16. Parameters and ranges
- AUROC of no discrimination | AUC_null | 0.5 | dimensionless | [S4, high]
- qSOFA AUROC for in-hospital mortality, suspected infection outside ICU | AUC_qSOFA_ward | about 0.81 | dimensionless | [S1, moderate]
- qSOFA AUROC for in-hospital mortality, suspected infection in ICU | AUC_qSOFA_ICU | about 0.66 | dimensionless | [S1, moderate]

## 17. Computational realization
A `Discrimination` object (AUROC, CI, ROC points) attached to each model or test version in RT03 (ontology and profile resolver). RT11 (monitor) recomputes AUROC on recent labelled cases to detect decay; RT05 (semantic validator) refuses a model for deployment with discrimination alone and no calibration record. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0390 in its source basis; discrimination is a property of models, which predicates use only through their outputs.

## 19. Executable check
`validate_discrimination(d)` requires index version, target, reference standard, population and counts. It refuses an AUROC outside [0, 1], refuses one without a confidence interval or counts, refuses comparison of AUROCs from different populations as if paired, and refuses an AUROC computed on the development data labelled as validation.

## 20. Falsifier
If a test's AUROC measured in consecutive intended-use patients regularly matched that from case-control samples, spectrum would not bound discrimination and the boundary-condition link would be unnecessary; more basically, if AUROC did not equal the probability of correct ranking of case-non-case pairs, the representation would be wrong.

## 21. Competency questions
- What is this model's AUROC for this target in this population, with CI?
- Is the difference in AUROC between two tests on the same patients significant?
- Has discrimination decayed since deployment?

## 22. Axiom bindings
- A31 Boundary-condition obligation: AUROC holds for a stated spectrum.
- A45 Reference contextuality: population and reference standard are named.
- A60 Executable validation: AUROC is recomputable from scores and labels.

## 23. Source register
- S1: Seymour CW et al., 2016, Assessment of clinical criteria for sepsis: for the Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):762 to 774.
- S2: Cook NR, 2007, Use and misuse of the receiver operating characteristic curve in risk prediction, Circulation 115(7):928 to 935.
- S3: Steyerberg EW et al., 2010, Assessing the performance of prediction models: a framework for traditional and novel measures, Epidemiology 21(1):128 to 138.
- S4: Hanley JA and McNeil BJ, 1982, The meaning and use of the area under a receiver operating characteristic (ROC) curve, Radiology 143(1):29 to 36.
- S5: DeLong ER, DeLong DM and Clarke-Pearson DL, 1988, Comparing the areas under two or more correlated receiver operating characteristic curves: a nonparametric approach, Biometrics 44(3):837 to 845.

## 24. Known gaps and limitations
Release finding: the definition says "a diagnostic accuracy property", so its parent should be Diagnostic accuracy BCSO:0387, but the release parent is Predictive performance BCSO:0815, which the Tier 1 record already flagged as a poor fit for tests that are not models. The member of BCSOR:118 link to BCSO:0387 stands in for the missing is_a; it is a stretch of BCSOR:118, whose domain is a collection. Diagnostic accuracy BCSO:0387 (Tier 1) wanted a has quality link to this class. The qSOFA AUROC values are recalled from the paper and should be checked against its tables.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
