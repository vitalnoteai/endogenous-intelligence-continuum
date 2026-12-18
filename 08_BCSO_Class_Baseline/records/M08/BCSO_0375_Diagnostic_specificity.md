---
id: BCSO:0375
label: Diagnostic specificity
module: M08
parent: BCSO:0387
constraints: A31, A45, A51
predicates: none
links:
  - BCSOR:117 BCSO:0119 | quality of: the specificity of a diagnostic test for a named target condition
  - BCSOR:117 BCSO:0376 | quality of: the specificity of a prediction model dichotomized at an alert threshold
  - BCSOR:066 BCSO:0130 | has boundary condition: specificity holds only at the declared positivity threshold
  - BCSOR:027 BCSO:0778 | moderated by: specificity varies with the non-diseased case mix that accompanies prevalence
  - BCSOR:032 BCSO:0104 | has uncertainty: the confidence interval on the estimate
---
# BCSO:0375 Diagnostic specificity

## 1. Identity
ID BCSO:0375, label Diagnostic specificity, module M08 Diagnostic Reasoning, release parent BCSO:0387 Diagnostic accuracy (RC-3.0 draft, Tier 1).
Definition: "A diagnostic accuracy measure equal to the proportion of reference-negative cases that the test classifies as negative."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality of a test-in-a-population, expressed as a proportion of reference-negative cases. Parent Diagnostic accuracy fits; as with sensitivity, the definition says "measure". [authoring judgment]

## 3. Scope and distinctions
An instance is Sp for (test, target, reference standard, cut-off, population): "Epic Sepsis Model at score ≥ 6: Sp 83 percent at hospitalization level".
- Diagnostic sensitivity BCSO:0374: the reference-positive counterpart.
- Predictive value BCSO:0377: per-result probability. A specificity of 0.95 can still yield a PPV under 0.2 at low prevalence.
- False-positive rate = 1 − Sp; false-alarm burden per day is a separate operational quantity that also depends on volume and prevalence.
- Alert BCSO:0373: the message a positive result produces; low specificity shows up as alert burden.

## 4. Necessary conditions
- A defined set of reference-negative cases.
- A binary classification at a declared positivity criterion.
- Without a reference standard that defines negatives (not merely "untested"), Sp is undefined.

## 5. Required attributes
- `estimate` in [0, 1], `tn`, `fp`, `ci95`, `positivity_criterion`, `target_condition`, `reference_standard`, `population` (A45) including which non-diseased conditions were present, `source_ref`.

## 6. Connections
- is_a BCSO:0387 Diagnostic accuracy (release parent).
- quality of (BCSOR:117) BCSO:0119 Diagnostic test.
- quality of (BCSOR:117) BCSO:0376 Prediction model, once thresholded.
- has boundary condition (BCSOR:066) BCSO:0130 Decision threshold.
- moderated by (BCSOR:027) BCSO:0778 Prevalence.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.

## 7. Domain profile bindings
Not warranted: specificity is a study-level performance statistic with no clinical terminology code or record-level binding.

## 8. Physiological exemplar
The ABC score at ≥ 2 had specificity about 86 percent for massive transfusion, so about 14 percent of trauma patients who did not need massive transfusion would still trigger activation [S1, moderate]. A high-specificity finding rules in (SpPin) when LR+ is large [S2, high]. The Epic Sepsis Model at score ≥ 6 had specificity 83 percent, and alerted on 18 percent of all hospitalizations, most of them in patients who never developed sepsis [S3, high].

## 9. Failure and pathophysiology
Low specificity produces overtriage, unnecessary activations and alert fatigue: when most alerts are false, staff learn to ignore them, and true alerts are missed [S4, moderate]. Specificity falls when the non-diseased in deployment include conditions that mimic the target (for example tachycardia from pain or anxiety in trauma, or SIRS from non-infectious inflammation in sepsis screening) that were absent from a healthy control group [S5, high].

## 10. Observables and measurement
Sp = TN/(TN+FP) from a consecutive or random sample with complete verification; Wilson or exact interval; precision depends on the number of reference-negatives [S6, high].

## 11. Temporal behaviour
For a continuously evaluated alert, specificity at the encounter level falls as the number of evaluations per encounter rises, because each repeated score is another chance for a false positive; a profile must state the unit (per evaluation, per day, per hospitalization). [authoring judgment]

## 12. Clinical reasoning use
Question: if the patient does not have the condition, how likely is the test to say so? Used to decide whether a positive result can rule in, and to forecast false-alarm burden. The error from ignoring the class is acting on every positive from a modestly specific screen in a low-prevalence population [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: no drug or procedure acts on specificity as a property; specificity is changed by choosing the threshold, not by an intervention on the patient.

## 14. Non-biological realization
True-negative rate of a monitoring rule; its complement drives pager load and on-call fatigue. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Sp(c) = P(T < c | D = 0, Π) = TN/(TN+FP) [S6, high]. LR+ = Se/(1 − Sp). Expected false alarms per period = N_evaluated × (1 − π) × (1 − Sp), for prevalence π. [authoring judgment]

## 16. Parameters and ranges
- ABC score ≥ 2 specificity, massive transfusion | Sp_ABC | about 0.86 | proportion | [S1, moderate]
- Epic Sepsis Model specificity at score ≥ 6 | Sp_ESM | 0.83 | proportion | [S3, high]
- hospitalizations alerted by the Epic Sepsis Model at score ≥ 6 | AlertRate_ESM | 0.18 | proportion of hospitalizations | [S3, high]
- acceptable overtriage range for trauma systems | OT_range | 0.25 to 0.35 | proportion | [S7, moderate]

## 17. Computational realization
A `Specificity` attribute of a `DiagnosticAccuracy` object with its counts. RT11 (monitor) forecasts alert burden from Sp, prevalence and evaluation volume and tracks realized false-alarm rate; RT05 (semantic validator) refuses a "rule-in" label unless LR+ meets the profile threshold. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0375 in its source basis, and none takes specificity directly as an argument.

## 19. Executable check
`validate_specificity(s)` requires counts, cut-off, target, population and the counting unit (per evaluation or per encounter). It refuses a value not reproduced by TN/(TN+FP), refuses a specificity estimated against healthy volunteers being applied to an undifferentiated population without a spectrum flag, and refuses missing counting unit for repeated-evaluation alerts.

## 20. Falsifier
If the deployed false-positive proportion among reference-negatives in the intended population lay outside the confidence interval of the recorded Sp, the record's value would be wrong for that population.

## 21. Competency questions
- Of patients without the target condition, what fraction does this test correctly leave negative?
- How many false alarms per day will this threshold produce here?
- Can a positive result rule in?

## 22. Axiom bindings
- A31 Boundary-condition obligation: specificity declares its cut-off and spectrum.
- A45 Reference contextuality: the reference standard and the non-diseased population are named.
- A51 Decision objective explicitness: choosing a cut-off trades specificity (false-alarm harm) against sensitivity (missed-case harm), and that trade must be declared.

## 23. Source register
- S1: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC?, Journal of Trauma 66(2):346 to 352; values to confirm against the paper.
- S2: Sackett DL et al., 2000, Evidence-Based Medicine: How to Practice and Teach EBM, 2nd edition, Churchill Livingstone; SpPin; edition and page to confirm.
- S3: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S4: Sendelbach S and Funk M, 2013, Alarm fatigue: a patient safety concern, AACN Advanced Critical Care 24(4):378 to 386.
- S5: Ransohoff DF and Feinstein AR, 1978, Problems of spectrum and bias in evaluating the efficacy of diagnostic tests, New England Journal of Medicine 299(17):926 to 930.
- S6: Altman DG and Bland JM, 1994, Diagnostic tests 1: sensitivity and specificity, BMJ 308(6943):1552.
- S7: American College of Surgeons Committee on Trauma, 2014, Resources for Optimal Care of the Injured Patient, American College of Surgeons; overtriage range; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: "measure" under a quality parent, as for BCSO:0374. Encounter-level and evaluation-level specificity of continuously scored alerts differ greatly; the definition is silent on the counting unit, so the record requires it as an attribute. No relation expresses "drives alert burden" from a quality to an alert stream; stated in text only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
