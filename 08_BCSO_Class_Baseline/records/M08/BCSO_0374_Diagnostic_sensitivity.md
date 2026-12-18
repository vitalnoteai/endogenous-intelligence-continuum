---
id: BCSO:0374
label: Diagnostic sensitivity
module: M08
parent: BCSO:0387
constraints: A12, A31, A45
predicates: none
links:
  - BCSOR:117 BCSO:0119 | quality of: the sensitivity of a diagnostic test for a named target condition
  - BCSOR:117 BCSO:0380 | quality of: triage sensitivity, the complement of the undertriage rate
  - BCSOR:117 BCSO:0379 | quality of: the sensitivity of a red-flag finding for the serious condition it screens for
  - BCSOR:066 BCSO:0130 | has boundary condition: sensitivity holds only at the declared positivity threshold
  - BCSOR:027 BCSO:0778 | moderated by: sensitivity varies with prevalence and the severity mix that comes with it
  - BCSOR:032 BCSO:0104 | has uncertainty: the binomial confidence interval, wide when few reference-positive cases were studied
---
# BCSO:0374 Diagnostic sensitivity

## 1. Identity
ID BCSO:0374, label Diagnostic sensitivity, module M08 Diagnostic Reasoning, release parent BCSO:0387 Diagnostic accuracy (RC-3.0 draft, Tier 1).
Definition: "A diagnostic accuracy measure equal to the proportion of reference-positive cases that the test classifies as positive."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality of a test-in-a-population, expressed as a proportion; the definition calls it a measure, which is the number describing the quality. Parent Diagnostic accuracy fits. [authoring judgment]

## 3. Scope and distinctions
An instance is Se for (test, target, reference standard, cut-off, population): "Epic Sepsis Model at score ≥ 6, sepsis by a composite clinical definition, adult inpatients at one academic centre: Se 33 percent".
- Diagnostic specificity BCSO:0375: conditioned on reference-negatives. Trading one against the other is what moving the threshold does.
- Predictive value BCSO:0377: conditioned on the test result, not the true state, and depends on prevalence. Reading Se as P(disease | positive) is the inverse-probability error.
- Likelihood BCSO:0121: Se is P(T+ | D+), a likelihood; this class names the quality, BCSO:0121 the information object used in inference.
- Recall in machine learning is the same quantity under another name.

## 4. Necessary conditions
- A defined set of reference-positive cases (true condition present by the reference standard).
- A binary classification by the test at a declared positivity criterion.
- Remove the reference standard or the criterion and there is no denominator or numerator.

## 5. Required attributes
- `estimate` in [0, 1], `tp`, `fn`, `ci95`, `positivity_criterion`, `target_condition`, `reference_standard`, `population` (A45), `time_from_onset` where it matters, `source_ref`.

## 6. Connections
- is_a BCSO:0387 Diagnostic accuracy (release parent).
- quality of (BCSOR:117) BCSO:0119 Diagnostic test.
- quality of (BCSOR:117) BCSO:0380 Triage: undertriage rate = 1 − triage sensitivity for the high-acuity class.
- quality of (BCSOR:117) BCSO:0379 Red flag: how many serious cases show the flag.
- has boundary condition (BCSOR:066) BCSO:0130 Decision threshold: Se is a function of the cut-off.
- moderated by (BCSOR:027) BCSO:0778 Prevalence: spectrum effects travel with prevalence.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.

## 7. Domain profile bindings
Not warranted: sensitivity is a study-level performance statistic and has no clinical terminology code or record-level binding.

## 8. Physiological exemplar
Massive-transfusion screening in trauma: the ABC score at ≥ 2 had sensitivity about 75 percent, so about one in four patients who went on to massive transfusion scored below 2 [S1, moderate]. A high-sensitivity screen is used to rule out: with Se high, a negative result lowers probability substantially (SnNout), provided the negative likelihood ratio is small [S2, high]. In the Epic Sepsis Model external validation, sensitivity at the vendor-recommended threshold of 6 was 33 percent: the alert did not fire before onset for two thirds of patients with sepsis [S3, high].

## 9. Failure and pathophysiology
Low sensitivity produces missed and late diagnoses (undertriage). Sensitivity falls when the deployed population has milder or earlier disease than the development sample (spectrum effect) [S4, moderate]. Heart-rate-based screens lose sensitivity in older and beta-blocked patients, in whom tachycardia does not appear, and at phase II of haemorrhage, where heart rate falls [authoring judgment]. Reasoning failure: treating a negative result from a moderately sensitive test as exclusion. [authoring judgment]

## 10. Observables and measurement
Se = TP/(TP+FN) from a consecutive or random sample with complete verification; report a binomial (Wilson or exact) confidence interval; the precision depends on the number of reference-positive cases, not the total sample [S5, high].

## 11. Temporal behaviour
Sensitivity of physiological screens depends on time since onset: early haemorrhage in a young adult may show normal heart rate and pressure, so Se rises with time from injury. For predictive alerts, sensitivity must be stated for a lead time (alert at least h hours before onset); the ESM's sensitivity falls when only alerts before clinician recognition are counted [S3, high].

## 12. Clinical reasoning use
Question: if the patient has the condition, how likely is this test to say so? Used to decide whether a negative result can rule out. The error from ignoring the class is false reassurance from a negative screen of modest sensitivity [S2, high].

## 13. Intervention and pharmacological evidence
Beta-blockers (chronic metoprolol, or esmolol) blunt the baroreflex heart-rate rise and so reduce the sensitivity of tachycardia and shock index for hypovolaemia; a profile should flag the result as lower sensitivity in such patients [Evidence: mechanistic] [authoring judgment].

## 14. Non-biological realization
Recall or true-positive rate of an anomaly detector or a fraud classifier; missed incidents are its false negatives. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Se(c) = P(T ≥ c | D = 1, Π) = TP/(TP+FN), for cut-off c and population Π [S5, high]. LR− = (1 − Se)/Sp. Monotone non-increasing in c when larger scores indicate disease. Wilson interval for Se with n₁ = TP+FN reference-positives.

## 16. Parameters and ranges
- ABC score ≥ 2 sensitivity, massive transfusion | Se_ABC | about 0.75 | proportion | [S1, moderate]
- Epic Sepsis Model sensitivity at score ≥ 6, hospitalization level | Se_ESM | 0.33 | proportion | [S3, high]
- triage undertriage target for trauma systems | UT_max | below 0.05 | proportion | [S6, moderate]

## 17. Computational realization
A `Sensitivity` attribute of a `DiagnosticAccuracy` object, with its 2×2 counts. RT07 (reasoning engine) uses it through LR− when a result is negative; RT05 (semantic validator) refuses to treat a negative result as exclusion unless LR− is below the profile's rule-out threshold; RT11 (monitor) tracks deployed sensitivity (missed cases discovered later) against the declared value. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0374 in its source basis, and none takes sensitivity directly as an argument.

## 19. Executable check
`validate_sensitivity(s)` requires the counts, cut-off, target and population. It refuses a value not reproduced by TP/(TP+FN), refuses a sensitivity with no stated positivity criterion, and refuses a "rule-out" label on a negative result when LR− computed from Se and Sp is above the profile threshold.

## 20. Falsifier
If, in a consecutive sample of the intended-use population, the proportion of reference-positive cases classified positive differed materially from the recorded Se beyond its confidence interval, the record's value would be wrong for that population.

## 21. Competency questions
- Of patients who truly have the target condition, what fraction does this test flag, at this cut-off?
- Can a negative result rule out the condition here?
- Has sensitivity been measured in a spectrum like this patient's?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a negative result from an imperfect test is not "normal".
- A31 Boundary-condition obligation: sensitivity declares its cut-off and spectrum.
- A45 Reference contextuality: the reference standard and population are named.

## 23. Source register
- S1: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC?, Journal of Trauma 66(2):346 to 352; values to confirm against the paper.
- S2: Sackett DL, Straus SE, Richardson WS, Rosenberg W and Haynes RB, 2000, Evidence-Based Medicine: How to Practice and Teach EBM, 2nd edition, Churchill Livingstone; SnNout and SpPin; edition and page to confirm.
- S3: Wong A, Otles E, Donnelly JP et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070, doi:10.1001/jamainternmed.2021.2626.
- S4: Leeflang MMG et al., 2013, Variation of a test's sensitivity and specificity with disease prevalence, CMAJ 185(11):E537 to E544.
- S5: Altman DG and Bland JM, 1994, Diagnostic tests 1: sensitivity and specificity, BMJ 308(6943):1552.
- S6: American College of Surgeons Committee on Trauma, 2014, Resources for Optimal Care of the Injured Patient, American College of Surgeons, Chicago; field triage undertriage target; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: defined as a "measure" but placed under a quality (BCSO:0387); the record treats Se as the quality and the number as its value. Sensitivity of a prediction model depends on lead time and on whether alerts after clinician recognition are counted; the definition does not ask for a lead time, and profiles must. Acuity BCSO:0381 (Tier 2) is the property triage sensitivity is measured against (wanted link: BCSOR:117 BCSO:0381, Tier 2, via triage).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
