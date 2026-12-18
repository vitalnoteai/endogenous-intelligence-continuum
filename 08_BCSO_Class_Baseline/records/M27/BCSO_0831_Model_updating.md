---
id: BCSO:0831
label: Model updating
module: M27
parent: Process
constraints: A13, A26, A33, A35, A39, A60
predicates: P014
links:
  - BCSOR:126 BCSO:0811 | counteracts: recalibration or re-estimation is chosen to oppose the performance loss that dataset shift causes in a deployed model
  - BCSOR:039 BCSO:0376 | targets: the deployed prediction model whose intercept, coefficients, predictors or structure are revised
  - BCSOR:105 BCSO:0834 | triggered by: a drift alarm or performance breach detected by post-deployment surveillance
  - BCSOR:044 BCSO:0830 | follows: updating revises a model that model development produced and that was then deployed
  - BCSOR:044 BCSO:0814 | precedes: the updated model must pass model validation before it replaces the current version
  - BCSOR:059 BCSO:0449 | governed by: a change control plan that prespecifies which modifications are allowed and how they are verified
  - BCSOR:001 BCSO:0828 | part of: the model-level arm of the learning cycle, from monitoring back to changed practice
  - BCSOR:060 BCSO:0182 | recorded in: the audit trail that keeps every prior model version and the reason for each update recoverable
---
# BCSO:0831 Model updating

## 1. Identity
ID BCSO:0831, label Model updating, module M27 Knowledge Generation & Learning Systems, release parent Process (RC-3.0 draft, Tier 2).
Definition: "A process revising a deployed model by recalibration, re-estimation, extension or replacement in response to drift or new evidence."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process that acts on an information artifact (a deployed model) and yields a new model version. In practice it is nearly always planned and governed, so Planned process would also fit; the release parent Process is broader but not wrong, since online learning can update a model without a discrete plan per step. [authoring judgment]

## 3. Scope and distinctions
Instances: recalibrating the intercept of a mortality model whose calibration drifted; re-estimating EuroSCORE as EuroSCORE II on contemporary data; adding a lactate predictor to an existing shock risk model; nightly fine-tuning of a deployed classifier under a change control plan.
- Model development BCSO:0830 (Tier 2): builds a model from a development dataset; updating starts from a deployed model and keeps or reuses it, at most replacing it after comparison.
- Model validation BCSO:0814: evaluates a fixed model; updating changes the model and must be followed by validation.
- Knowledge update BCSO:0813: revises knowledge claims in a knowledge base; model updating is the analogous change to a model's parameters. Every model update is a knowledge change, but not every knowledge update touches a model.
- Learning BCSO:0672: an agent's internal adaptive change; model updating is the governed, versioned revision of an external artifact.
- Rollback BCSO:0298: restores a prior version after a fault; updating moves forward to a new version.
- Dose adjustment BCSO:0401: adjusts an intervention for a patient, not a model for a population.

## 4. Necessary conditions
- A deployed model version exists (remove it and the process is development, not updating).
- A trigger: detected drift, a performance breach, or new evidence (new predictors, new outcome definitions).
- A revision of at least one model element: intercept, slope, coefficients, predictor set, or the whole model.
- A new identified version with lineage to the prior one (A35); an untracked change is a silent mutation (A33), not an update in this sense.

## 5. Required attributes
- `model_ref` and prior version, `new_version`, `trigger` (drift alarm, performance breach, new evidence) with date, `method` (intercept recalibration, logistic recalibration, selective re-estimation, full revision, extension, replacement), `updating_dataset` with population, period and events, `change_control_plan_ref`, `validation_ref` for the new version, `authorized_by`, `effective_from`, `rollback_target`.

## 6. Connections
- is_a Process (release parent, upper level).
- counteracts (BCSOR:126) BCSO:0811 Dataset shift: the update is the corrective action chosen against the diagnosed drift mechanism.
- targets (BCSOR:039) BCSO:0376 Prediction model.
- triggered by (BCSOR:105) BCSO:0834 Post-deployment surveillance.
- follows (BCSOR:044) BCSO:0830 Model development.
- precedes (BCSOR:044) BCSO:0814 Model validation.
- governed by (BCSOR:059) BCSO:0449 Change control plan.
- part of (BCSOR:001) BCSO:0828 Learning cycle.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.

## 7. Domain profile bindings
Not warranted: model updating is a methodological and governance process, and no clinical or engineering terminology code identifies it cleanly.

## 8. Physiological exemplar
The original EuroSCORE (1999) came to overestimate operative mortality in contemporary cardiac surgery as case mix and outcomes changed; it was re-estimated as EuroSCORE II from a new international cohort of about 22,000 patients collected in 2010 [S4, moderate]. In acute kidney injury prediction, models fitted on 2003 data in US Veterans Affairs hospitals lost calibration over the following years while discrimination held up better, and the authors argue for monitoring and recalibration [S3, moderate]. For the haemorrhage exemplar, a shock-index-based transfusion model moved to a prehospital service with a different case mix would first be recalibrated (intercept, then slope) on local data before any revision of coefficients. [authoring judgment]

## 9. Failure and pathophysiology
Updating fails when it is done on too few events (re-estimation then reintroduces overfitting), when the updating sample differs from the target population, when a feedback loop exists (the model's own alerts changed treatment and so the outcomes it is retrained on), when the update is not revalidated, and when prior versions are overwritten so that past decisions cannot be reconstructed [S1, high] [S2, moderate]. Updating too often chases noise; too rarely lets drift accumulate. [authoring judgment]

## 10. Observables and measurement
The need for updating is read from calibration-in-the-large, calibration slope and calibration plots on recent data, with discrimination (AUROC) tracked separately because calibration usually drifts first [S3, moderate] [S1, high]. The effect of an update is measured on data not used for the update, comparing old and updated versions on the same sample. [authoring judgment]

## 11. Temporal behaviour
Discrete updates happen on a schedule (for example quarterly) or on a trigger; continual learning updates in small steps. Each update has a latency from trigger to validated release. Calibration drift in AKI models appeared over a period of years [S3, moderate]. [authoring judgment]

## 12. Clinical reasoning use
Question: does this model still fit our patients, and if not, what is the least change that restores it? The error from ignoring the class is either continuing to trust a drifted model, or discarding a useful model and developing a new one on a small sample when simple recalibration would have restored performance [S2, moderate] [S1, high].

## 13. Intervention and pharmacological evidence
Simple recalibration methods (intercept, or intercept and slope) restored most of the lost performance of a prediction model applied to new patients, and more extensive revision added little unless the updating sample was large [Evidence: observational] [S2, moderate]. Regulators have proposed that planned modifications of AI/ML software be prespecified with their verification method before marketing, so that updates within the plan need no new submission [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
Continual learning, fine-tuning, or recalibration of a deployed machine-learning model under a change control plan: new checkpoint, regression tests, shadow evaluation, staged rollout. Mapping kind: identity/reuse for ML prediction models, since the methods are the same; for a biological learner the mapping to plasticity is heuristic, TM0. [authoring judgment]

## 15. Mathematical representation
Given deployed linear predictor LP_old(x): intercept recalibration logit p = a + LP_old(x); logistic recalibration logit p = a + b·LP_old(x); revision re-estimates selected β_j; extension logit p = a + b·LP_old(x) + γ·x_new; replacement fits f_new and selects it only if Perf(f_new) − Perf(f_upd) on held-out data exceeds a prespecified margin [S1, high] [S2, moderate]. Each update maps version v_k to v_{k+1} with lineage edge and trigger record. [authoring judgment]

## 16. Parameters and ranges
- ideal calibration slope after updating | b_ideal | 1 | dimensionless | [S1, high]
- ideal calibration-in-the-large intercept after updating | a_ideal | 0 | logit units | [S1, high]
- recalibration intercept | a_recal | estimated on updating data, form logit p = a + LP_old | logit units | [S1, high]
- EuroSCORE II development cohort | n_EuroSCOREII | about 22,000 | patients | [S4, moderate]

## 17. Computational realization
A `ModelUpdate` process record: prior and new model hashes, trigger, method, updating data hash, change-control reference. RT11 (monitor) raises the trigger; RT08 (planner) proposes the least-change method; RT05 (semantic validator) refuses an update outside the change control plan; RT09 (assurance kernel) blocks release until a passing validation of the new version exists; RT06 (event-sourced state store) and RT12 keep all versions replayable (P014). [authoring judgment]

## 18. Predicate roles
- P014 VersionClosed: every decision made with the model must resolve to the exact model version in force; an update creates a new version that P014 must be able to resolve and reconstruct. P014 does not name BCSO:0831 in its source basis; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_model_update(u)` requires prior and new version identifiers, trigger, method, updating data with events, and a change control reference. It refuses an update that overwrites the prior version without lineage, refuses release of a new version without a passing validation record, refuses a method not permitted by the change control plan, and refuses full re-estimation when updating events fall below the profile minimum.

## 20. Falsifier
If deployed prediction models were found to keep their calibration and discrimination across time and settings without revision, the class would describe a remedy for a problem that does not occur; equally, if simple recalibration were shown never to restore performance, the least-change hierarchy in fields 15 and 19 would be wrong.

## 21. Competency questions
- Which version of this model was in force for this decision, and why was it last updated?
- Is drift present, and is recalibration enough or is revision needed?
- Was the updated version validated before release, and under which change control plan?

## 22. Axiom bindings
- A13 Provenance requirement: the new version traces to its updating data, method and trigger.
- A26 Audit reconstructability: decisions made with earlier versions stay reconstructable.
- A33 No hidden semantic mutation: a model may not change behaviour without a declared update.
- A35 Version provenance: each update yields an identified version with lineage.
- A39 Model-error allowance: updating exists because models are expected to err and drift.
- A60 Executable validation: the update is accepted only through machine-testable validation criteria.

## 23. Source register
- S1: Steyerberg EW, 2019, Clinical Prediction Models, 2nd edition, Springer; chapter on updating for a new setting; edition and page to confirm.
- S2: Janssen KJM, Moons KGM, Kalkman CJ, Grobbee DE, Vergouwe Y, 2008, Updating methods improved the performance of a clinical prediction model in new patients, Journal of Clinical Epidemiology 61(1):76 to 86.
- S3: Davis SE, Lasko TA, Chen G, Siew ED, Matheny ME, 2017, Calibration drift in regression and machine learning models for acute kidney injury, Journal of the American Medical Informatics Association 24(6):1052 to 1061.
- S4: Nashef SAM et al., 2012, EuroSCORE II, European Journal of Cardio-Thoracic Surgery 41(4):734 to 744; cohort size to confirm.
- S5: US Food and Drug Administration, 2019, Proposed regulatory framework for modifications to artificial intelligence/machine learning (AI/ML)-based software as a medical device (SaMD), discussion paper; later guidance on predetermined change control plans to confirm.

## 24. Known gaps and limitations
Release finding: the parent Process is broad; Planned process fits governed updating better, while online learning fits Process. BCSOR:126 counteracts is defined for a mechanism of action, intervention or agent against a mechanism or pathological process; using it for a model update against dataset shift is a translation of that relation to the model domain, and should be confirmed by the lead. No relation says "produces version" (process to Knowledge base version BCSO:0826); BCSOR:060 recorded in an audit trail is the nearest. Replacement after head-to-head comparison overlaps Model development BCSO:0830. Wanted link: BCSOR:098 has hazard to a feedback-loop or performative-prediction class, which does not exist.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
