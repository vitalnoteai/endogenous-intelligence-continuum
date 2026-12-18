---
id: BCSO:0030
label: Estimator
module: M03
parent: Functional entity
constraints: A03, A12, A39
predicates: none
links:
  - BCSOR:014 BCSO:0031 | feeds back to: an estimator passes state estimates to a controller
  - BCSOR:032 BCSO:0104 | has uncertainty: estimates carry uncertainty
  - BCSOR:026 BCSO:0029 | mediated by: estimation depends on sensor inputs
---
# BCSO:0030 Estimator

## 1. Identity
ID BCSO:0030, label Estimator, module M03 Regulation & Control, RC-3.0 parent Functional entity.
RC-3.0 definition: "An entity or process that infers latent or unobserved state from available observations and models."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A functional entity that combines observations with a model to infer what cannot be seen. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Sensor BCSO:0029: acquires observations; an estimator infers beyond them.
- Diagnostic reasoning classes (M08): diagnosis infers conditions and mechanisms; an estimator infers state values.
- Causal model BCSO:0117: may be the model an estimator uses.

## 4. Necessary conditions
- A latent or unobserved target quantity.
- Observations and a model.
- An output estimate.

## 5. Required attributes
- `target_variable`, `inputs[]`, `model_ref`, `output`, `uncertainty`, `validity_domain` (A39).

## 6. Connections
- is_a Functional entity (release parent, upper level).
- feeds back to (BCSOR:014) BCSO:0031 Controller: an estimate of blood loss drives transfusion decisions.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: blood loss estimates are wide.
- mediated by (BCSOR:026) BCSO:0029 Sensor: estimation depends on sensed vital signs.

## 7. Domain profile bindings
Not warranted: Estimator is neutral; specific scores and algorithms are named in domain profiles.

## 8. Physiological exemplar
Clinical estimation of blood volume lost from vital signs, using ATLS haemorrhage classes [S1, high], or the shock index [S2, moderate]. Blood volume is latent; these are estimators. The brain also estimates: central integration of arterial and cardiopulmonary receptor input yields an implicit estimate of circulatory filling [authoring judgment].

## 9. Failure and pathophysiology
Estimators fail outside their validity domain: ATLS vital-sign classes misclassify many patients, especially the elderly and those on beta blockers [S3, moderate].

## 10. Observables and measurement
Estimator quality is measured against a reference (measured loss, transfusion requirement) by calibration and discrimination, for example area under the ROC curve for predicting massive transfusion [S2, moderate].

## 11. Temporal behaviour
Estimates update as new observations arrive; their lag equals the lag of their slowest input. [authoring judgment]

## 12. Clinical reasoning use
Treat an estimate as a range, not a number, and check whether the patient is inside the population the estimator was built on. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: estimators guide interventions but are not acted on by drugs; their use in triggering transfusion belongs to decision and intervention classes.

## 14. Non-biological realization
A power system state estimator (weighted least squares on SCADA data) [S4, moderate]. Mapping kind: functional; the analogy with clinical estimation is TM1 at most.

## 15. Mathematical representation
x̂ = E[x | z_1..k, model], with posterior uncertainty; in linear-Gaussian cases a Kalman filter [S5, high].

## 16. Parameters and ranges
- shock index threshold associated with higher transfusion need | SI | at least 1.0 | dimensionless | [S2, moderate]

## 17. Computational realization
An RT07 inference adapter with declared model and version. Its outputs are evidence, never authority [S6, high]. RT05 refuses an estimate with no uncertainty, and flags inputs outside the estimator's validity domain (A39). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Estimator; estimates enter predicates through X_t and P006 EvidenceSufficient.

## 19. Executable check
`estimate(estimator, inputs)` refuses missing required inputs, inputs outside the validity domain, or an output with no uncertainty.

## 20. Falsifier
If the estimator's outputs are no better than a constant guess at predicting the reference quantity in its declared population, it is not estimating that quantity.

## 21. Competency questions
- How much blood has this patient lost, with what uncertainty?
- Is this patient inside the population the estimator was built on?

## 22. Axiom bindings
- A03 Observation-state separation: an estimate is not the state.
- A12 Uncertainty explicitness: estimates carry uncertainty.
- A39 Model-error allowance: out-of-distribution inputs are flagged.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; classes of haemorrhage (chapter/page not verified); verified 2026-12-18.
- S2: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S3: Mutschler M et al., 2013, A critical reappraisal of the ATLS classification of hypovolaemic shock: does it really reflect clinical reality?, Resuscitation 84(3).
- S4: Abur A and Exposito AG, 2004, Power System State Estimation: Theory and Implementation, Marcel Dekker.
- S5: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press, state estimation.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv, RT07.

## 24. Known gaps and limitations
Calling central neural integration an "estimator" is an interpretation, marked as authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
