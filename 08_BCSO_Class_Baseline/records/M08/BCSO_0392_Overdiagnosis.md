---
id: BCSO:0392
label: Overdiagnosis
module: M08
parent: BCSO:0234
constraints: A14, A46, A49, A51
predicates: none
links:
  - BCSOR:104 BCSO:0124 | assesses: a diagnosis correct by criteria whose label conferred no benefit
  - BCSOR:108 BCSO:0232 | has horizon: the remaining lifetime or other horizon over which harm or benefit is judged
  - BCSOR:086 BCSO:0263 | depends on assumption: the untreated natural history, which is never observed in the individual
  - BCSOR:025 BCSO:0350 | contributes to: an intervention cascade of further tests and treatment
  - BCSOR:103 BCSO:0797 | is about: the screening or testing activity whose detections are judged
  - BCSOR:099 BCSO:0795 | mitigated by: quaternary prevention, avoiding tests and labels whose harms exceed benefit
  - BCSOR:099 BCSO:0396 | mitigated by: watchful waiting that lets time show whether a finding progresses
---
# BCSO:0392 Overdiagnosis

## 1. Identity
ID BCSO:0392, label Overdiagnosis, module M08 Diagnostic Reasoning, release parent BCSO:0234 Outcome assessment (RC-3.0 draft, Tier 2).
Definition: "An outcome assessment that a condition was correctly labelled by criteria yet would not have caused harm or benefited from intervention over the relevant horizon."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: an evaluative, counterfactual assertion about a diagnosis. At the individual level it is almost never verifiable; it is estimated at the population level. Parent Outcome assessment fits. [authoring judgment]

## 3. Scope and distinctions
Instances: screen-detected small papillary thyroid cancers that would never have caused symptoms; some screen-detected breast and prostate cancers; an incidental small adrenal adenoma labelled and followed for years; small subsegmental pulmonary emboli found by sensitive CT that might not have needed treatment.
- Diagnostic error BCSO:0388: the diagnosis was wrong, missed or late. Overdiagnosis is a correct label by criteria; it is not an error in that sense.
- False positive: the condition is not present; overdiagnosis requires that it is.
- Overtreatment: the treatment that follows; overdiagnosis is the label, overtreatment the action.
- Incidental finding (BCSO:0362, Tier 2): a source of overdiagnosis, not the same thing.
- Quaternary prevention BCSO:0795: the practice that protects against it.

## 4. Necessary conditions
- A diagnosis that meets the case criteria (correct by criteria).
- A declared horizon.
- A counterfactual judgement that, over the horizon, the condition would not have caused harm or would not have benefited from intervention. If the condition would have caused harm, the label is not overdiagnosis.

## 5. Required attributes
- `diagnosis_ref`, `case_definition_ref`, `detection_route` (screening, incidental, symptomatic), `horizon` (BCSOR:108), `estimation_method` (excess incidence, lead-time modelling, autopsy reservoir, long-term follow-up of trial arms), `level` (population estimate or individual judgement), `estimate` with uncertainty, `assumptions` (A14, A49).

## 6. Connections
- is_a BCSO:0234 Outcome assessment (release parent).
- assesses (BCSOR:104) BCSO:0124 Diagnosis.
- has horizon (BCSOR:108) BCSO:0232 Outcome horizon.
- depends on assumption (BCSOR:086) BCSO:0263 Identification assumption.
- contributes to (BCSOR:025) BCSO:0350 Intervention cascade.
- is about (BCSOR:103) BCSO:0797 Screening.
- mitigated by (BCSOR:099) BCSO:0795 Quaternary prevention.
- mitigated by (BCSOR:099) BCSO:0396 Watchful waiting.

## 7. Domain profile bindings
Not warranted: overdiagnosis is an evaluative population-level concept; no clinical terminology codes an individual diagnosis as overdiagnosed.

## 8. Physiological exemplar
In South Korea, after widespread thyroid ultrasound screening began, thyroid cancer incidence rose about fifteen-fold between 1993 and 2011 while thyroid cancer mortality stayed flat, the signature of overdiagnosis [S1, high]. The UK independent review of breast screening estimated that about 19 percent of cancers diagnosed in women invited to screening during the screening period were overdiagnosed (about 11 percent over the women's lifetime) [S2, moderate]. In trauma, whole-body CT finds incidental lesions (adrenal nodules, small lung nodules) that generate follow-up without benefit for many patients. [authoring judgment]

## 9. Failure and pathophysiology
Overdiagnosis arises from disease reservoirs (many indolent lesions), more sensitive tests, widened case definitions and lowered thresholds [S3, high]. It harms by labelling, anxiety, cost and overtreatment with its complications. It is invisible in the individual: an overdiagnosed patient who is treated appears to have been cured, which reinforces the practice (the popularity paradox) [S3, high].

## 10. Observables and measurement
Estimated, not observed: excess incidence in screened versus unscreened populations over long follow-up of randomized trials, rising incidence with flat mortality, lead-time models, and autopsy prevalence of occult disease [S2, moderate] [S3, high]. Estimates vary several-fold with method and horizon. [authoring judgment]

## 11. Temporal behaviour
The judgement depends on the horizon: a slow cancer in an 85-year-old is more likely overdiagnosed than the same lesion at 50, because competing mortality shortens the horizon. Estimates require years to decades of follow-up. [authoring judgment]

## 12. Clinical reasoning use
Question: would labelling this condition help this person over their likely horizon, or only add harm? It argues for restraint in testing and for watchful waiting when a finding's natural history is uncertain. The error from ignoring it is to count every detection as a benefit [S3, high].

## 13. Intervention and pharmacological evidence
Active surveillance rather than immediate radical treatment for low-risk prostate cancer gave similar 10-year prostate-cancer mortality in the ProtecT trial, though more metastatic progression in the monitoring arm, showing that much screen-detected disease can be managed without immediate treatment [Evidence: RCT] [S4, high]. Raising treatment thresholds and narrowing case definitions reduce overdiagnosis by design. [Evidence: expert consensus] [authoring judgment]

## 14. Non-biological realization
Remediating benign anomalies that would never have caused failure, or alert-driven over-intervention on noise in a monitoring system, with each fix carrying its own risk of change-induced outage. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Population level: overdiagnosis fraction = (I_screened − I_control) / D_screened over long follow-up, with I cumulative incidence and D screen-detected diagnoses, under the assumption that late catch-up in the control arm has finished. Individual level: Overdx(i) ⇔ D_i correct ∧ Y_i(no label, horizon H) has no harm, a counterfactual that cannot be observed for i. [authoring judgment]

## 16. Parameters and ranges
- Korean thyroid cancer incidence rise 1993 to 2011 | IR_thyroid_KR | about 15 | fold | [S1, high]
- UK breast screening overdiagnosis, women invited, screening period perspective | OD_breast_UK | about 0.19 | proportion of cancers diagnosed | [S2, moderate]

## 17. Computational realization
An `OverdiagnosisRisk` annotation attached to test-ordering and screening rules in RT03 (ontology and profile resolver), with population estimates and horizon. RT08 (planner) weighs it against expected benefit when proposing tests; RT05 (semantic validator) refuses an individual record asserting overdiagnosis as fact rather than as an estimate with method. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0392 in its source basis; overdiagnosis is a population-level assessment that informs rules, not a live state predicate.

## 19. Executable check
`validate_overdiagnosis(o)` requires horizon, estimation method, assumptions and uncertainty. It refuses an individual-level assertion without a declared counterfactual model, refuses an estimate with no horizon, and refuses classifying a false positive or a missed diagnosis as overdiagnosis.

## 20. Falsifier
If, in long-term follow-up of a randomized screening trial, cumulative incidence in the screened arm converged fully with the control arm, there would be no overdiagnosis for that condition and test, and the class's estimate for it would be zero.

## 21. Competency questions
- What fraction of detections from this test in this population are estimated to be overdiagnosed, over what horizon, by which method?
- Is this finding likely to progress within this patient's horizon?
- Which restraint (watchful waiting, higher threshold) reduces overdiagnosis here?

## 22. Axiom bindings
- A14 Causal-claim burden: "would not have caused harm" is causal and names its model.
- A46 Outcome realization distinction: the assessment is separate from the diagnosis and outcome.
- A49 Estimand declaration: the estimate names population, horizon and comparator.
- A51 Decision objective explicitness: testing decisions declare the harms of labelling.

## 23. Source register
- S1: Ahn HS, Kim HJ and Welch HG, 2014, Korea's thyroid-cancer "epidemic": screening and overdiagnosis, New England Journal of Medicine 371(19):1765 to 1767.
- S2: Independent UK Panel on Breast Cancer Screening, 2012, The benefits and harms of breast cancer screening: an independent review, Lancet 380(9855):1778 to 1786.
- S3: Welch HG and Black WC, 2010, Overdiagnosis in cancer, Journal of the National Cancer Institute 102(9):605 to 613.
- S4: Hamdy FC et al., 2016, 10-year outcomes after monitoring, surgery, or radiotherapy for localized prostate cancer, New England Journal of Medicine 375(15):1415 to 1424.

## 24. Known gaps and limitations
Release finding: the definition is individual ("a condition was correctly labelled") but the judgement is unverifiable for an individual and is estimated only for populations; the record allows both levels and requires the level to be declared. Mitigated by BCSOR:099 takes a hazard as subject; overdiagnosis is an assessment, so the two mitigation links read the overdiagnosis hazard it names. No relation expresses a counterfactual contrast directly; depends on assumption BCSOR:086 is used.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
