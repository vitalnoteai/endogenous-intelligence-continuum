---
id: BCSO:0387
label: Diagnostic accuracy
module: M08
parent: BCSO:0815
constraints: A31, A41, A44, A45, A60
predicates: none
links:
  - BCSOR:117 BCSO:0119 | quality of: the accuracy of a diagnostic test under a stated positivity criterion and reference standard
  - BCSOR:117 BCSO:0376 | quality of: the accuracy of a prediction model at a declared probability threshold
  - BCSOR:066 BCSO:0213 | has boundary condition: the population, spectrum, setting, positivity criterion and reference standard in which the accuracy was estimated
  - BCSOR:027 BCSO:0778 | moderated by: sensitivity and specificity shift with prevalence and case mix, not only predictive values
  - BCSOR:032 BCSO:0104 | has uncertainty: the sampling uncertainty of each accuracy estimate (confidence interval)
  - BCSOR:068 BCSO:0209 | valid in domain profile: the profile in which the estimate has been validated
---
# BCSO:0387 Diagnostic accuracy

## 1. Identity
ID BCSO:0387, label Diagnostic accuracy, module M08 Diagnostic Reasoning, release parent BCSO:0815 Predictive performance (RC-3.0 draft, Tier 1).
Definition: "A quality of a test or prediction model, under a positivity criterion and reference standard in a stated population, describing agreement of its results with the target condition."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality inhering in a test-in-use or model-in-use, relative to four declared things: positivity criterion, reference standard, target condition and population. It is a family whose members are sensitivity BCSO:0374, specificity BCSO:0375, predictive value BCSO:0377, likelihood ratios, discrimination and calibration. The parent Predictive performance BCSO:0815 fits for prediction models but not cleanly for a laboratory test or a physical sign, which is not a model (see field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is the accuracy of a named test for a named target in a named population: "shock index ≥ 1.0 for massive transfusion in adult trauma admissions, reference standard ≥ 10 units of red cells in 24 h".
- Diagnostic test BCSO:0119: the procedure. Accuracy is a quality of the procedure-in-a-population, not the procedure.
- Likelihood BCSO:0121: an information object holding P(result | hypothesis). Sensitivity and specificity are likelihoods for a binary test; the accuracy class is the quality those numbers describe.
- Measurement validity BCSO:0250: whether a measurement measures the intended property. Accuracy compares a classification with a reference standard for a target condition; a valid lactate assay can still be an inaccurate test for occult shock.
- Calibration state BCSO:0248: instrument calibration. Different thing entirely.
- Predictive performance BCSO:0815: the parent, for models; adds clinical utility (net benefit), which is not an accuracy measure.

## 4. Necessary conditions
- A target condition defined independently of the test result.
- A reference standard that classifies each case for that target.
- A positivity criterion (cut-off or rule) for the index test, or a declared threshold-free summary (ROC).
- A stated population and setting. Remove any of these and the accuracy number has no referent.

## 5. Required attributes
- `index_test_ref`, `target_condition`, `reference_standard`, `positivity_criterion`, `population` and setting (A45), `spectrum` description, `measures` (Se, Sp, PPV, NPV, LR+, LR−, AUROC, calibration) each with `estimate`, `ci95`, `n`, `source_ref` (A41), `profile_ref`, and the study design (cohort or case-control).

## 6. Connections
- is_a BCSO:0815 Predictive performance (release parent).
- quality of (BCSOR:117) BCSO:0119 Diagnostic test: the commonest bearer.
- quality of (BCSOR:117) BCSO:0376 Prediction model: at a declared threshold a risk score becomes a binary test.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: spectrum, setting, criterion and reference standard.
- moderated by (BCSOR:027) BCSO:0778 Prevalence: case mix that travels with prevalence moves sensitivity and specificity, as well as predictive values.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: confidence intervals.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile.
- Incoming: BCSO:0374, BCSO:0375 and BCSO:0377 are is_a children.

## 7. Domain profile bindings
Not warranted: diagnostic accuracy is reported in studies under STARD, not coded in clinical records, so no terminology code applies to the class.

## 8. Physiological exemplar
Screening for massive transfusion in trauma. The ABC score (penetrating mechanism, systolic pressure ≤ 90 mmHg, heart rate ≥ 120 beats/min, positive FAST) at ≥ 2 points was reported with sensitivity about 75 percent and specificity about 86 percent for massive transfusion [S1, moderate]. Shock index (heart rate / systolic pressure) rises across classes with transfusion need; SI ≥ 1.0 marks a group with markedly higher transfusion requirement [S2, moderate]. Both are accuracy statements tied to adult trauma-centre populations and to the definition of massive transfusion used (≥ 10 units in 24 h). [authoring judgment]

## 9. Failure and pathophysiology
Accuracy fails to transport. Spectrum bias: a test studied in severe cases and healthy controls (case-control design) overstates sensitivity and specificity compared with use in the undifferentiated patients it will meet [S3, high] [S4, high]. Sensitivity and specificity also vary with prevalence because case mix changes with it [S5, moderate]. Partial or differential verification (only test-positives get the reference standard) inflates sensitivity [S4, high]. Physiological confounders break accuracy for haemodynamic screens: beta-blockade and older age blunt tachycardia, lowering the sensitivity of heart-rate-based scores. [authoring judgment]

## 10. Observables and measurement
Estimated from a 2×2 table of index test against reference standard in a consecutive or random sample of the intended-use population, reported per STARD 2015 with confidence intervals [S6, high]; risk of bias appraised with QUADAS-2 [S4, high]. Threshold-free accuracy is the ROC curve and its area (c-statistic) [S7, high].

## 11. Temporal behaviour
Accuracy depends on when the test is done relative to disease onset: early haemorrhage has normal haemoglobin and, in young adults, a near-normal shock index, so sensitivity is lower early [authoring judgment]. Accuracy estimates age as practice, case mix and reference standards change, and must be versioned and revalidated. [authoring judgment]

## 12. Clinical reasoning use
Question: how far can this result be trusted to say yes or no for this target in this patient group? The error from ignoring the class is to treat a test as a fact rather than an imperfect classifier, or to import accuracy measured in a different spectrum [S3, high].

## 13. Intervention and pharmacological evidence
Drugs change test accuracy: chronic beta-blockade (for example metoprolol) blunts the heart-rate rise of baroreflex compensation and so lowers the sensitivity of tachycardia and shock index for hypovolaemia [Evidence: mechanistic] [authoring judgment]. No intervention acts on accuracy as such; the evidence base is diagnostic accuracy studies, not trials.

## 14. Non-biological realization
Evaluation metrics of an intrusion detector or a fault classifier on a labelled incident corpus, with the same dependence on positivity threshold, reference labels and traffic mix. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For index result T and reference status D in population Π: the 2×2 table (TP, FP, FN, TN). Se = TP/(TP+FN); Sp = TN/(TN+FP); PPV = TP/(TP+FP); NPV = TN/(TN+FN); LR+ = Se/(1−Sp); LR− = (1−Se)/Sp; DOR = LR+/LR− [S7, high]. Threshold-free: ROC(c) = {(1−Sp(c), Se(c))}, AUROC = P(score of a random case > score of a random non-case) [S7, high]. Each is indexed (test, target, reference, criterion, Π).

## 16. Parameters and ranges
- ABC score ≥ 2 sensitivity for massive transfusion | Se_ABC | about 0.75 | proportion | [S1, moderate]
- ABC score ≥ 2 specificity for massive transfusion | Sp_ABC | about 0.86 | proportion | [S1, moderate]
- ABC score ≥ 2 positive likelihood ratio, derived | LR+_ABC | about 5.4 | dimensionless | [S1, moderate]
- ABC score ≥ 2 negative likelihood ratio, derived | LR-_ABC | about 0.29 | dimensionless | [S1, moderate]
- AUROC of no discrimination | AUC_null | 0.5 | dimensionless | [S7, high]

## 17. Computational realization
A `DiagnosticAccuracy` object keyed by (index test or model version, target, reference standard, positivity criterion, population). RT03 (ontology and profile resolver) stores and versions it; RT05 (semantic validator) refuses use outside the declared population or with a different positivity criterion; RT07 (reasoning engine) reads LR+ and LR− to update belief. The object is the source from which Se, Sp, PPV and LR objects are derived. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0387 in its source basis or takes an accuracy object as an argument; accuracy feeds predicates only through likelihoods.

## 19. Executable check
`validate_accuracy(a)` requires target, reference standard, positivity criterion, population and sample size. It refuses an accuracy object without a reference standard, refuses one whose 2×2 counts do not reproduce the stated Se and Sp within rounding, refuses Se or Sp outside [0, 1], and flags a case-control design as at high risk of spectrum bias.

## 20. Falsifier
If a test's sensitivity and specificity measured in a consecutive sample of the intended-use population matched those from a case-control sample of severe cases and healthy controls across many tests, spectrum dependence would not be a material property of the class and the boundary-condition requirement here would be unnecessary.

## 21. Competency questions
- For this test, target and population, what are Se, Sp, LR+ and LR− with confidence intervals?
- Was the accuracy estimated in a spectrum like the current patient's?
- Which reference standard and positivity criterion does the number assume?

## 22. Axiom bindings
- A31 Boundary-condition obligation: accuracy states its spectrum, setting and criterion.
- A41 Observation act/result separation: the test act, its result and the accuracy of the procedure are distinct objects.
- A44 Procedure dependence: a different cut-off or assay is a different accuracy object.
- A45 Reference contextuality: the population and reference standard are named.
- A60 Executable validation: the 2×2 consistency check is machine-testable.

## 23. Source register
- S1: Nunez TC, Voskresensky IV, Dossett LA, Shinall R, Dutton WD and Cotton BA, 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)?, Journal of Trauma 66(2):346 to 352, doi:10.1097/TA.0b013e3181961c35; values for the ABC score at ≥ 2 to confirm against the paper.
- S2: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S3: Ransohoff DF and Feinstein AR, 1978, Problems of spectrum and bias in evaluating the efficacy of diagnostic tests, New England Journal of Medicine 299(17):926 to 930.
- S4: Whiting PF et al., 2011, QUADAS-2: a revised tool for the quality assessment of diagnostic accuracy studies, Annals of Internal Medicine 155(8):529 to 536.
- S5: Leeflang MMG, Rutjes AWS, Reitsma JB, Hooft L and Bossuyt PMM, 2013, Variation of a test's sensitivity and specificity with disease prevalence, CMAJ 185(11):E537 to E544.
- S6: Bossuyt PM et al., 2015, STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies, BMJ 351:h5527.
- S7: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell, chapters 4 and 5 (Bayes' theorem; measuring the accuracy of diagnostic information); edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0815 Predictive performance is defined as a quality of a model's predictions, but the definition of this class names "a test or prediction model". A laboratory assay or a physical sign is not a model, so the is_a chain makes every test a model. Parent Quality, with BCSO:0815 as a sibling that overlaps for models, would be cleaner. The children BCSO:0374, 0375 and 0377 are defined as "measures" (information) but sit under a quality; the record treats them as the quality the measure describes. Discrimination BCSO:0390 is Tier 2, so threshold-free accuracy has no in-scope class (wanted link: BCSOR:117 BCSO:0390, Tier 2). No "computed from" relation exists, so the derivation of PPV from Se, Sp and prevalence is stated in field 15, not as a graph edge.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
