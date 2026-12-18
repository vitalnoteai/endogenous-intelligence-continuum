---
id: BCSO:0376
label: Prediction model
module: M08
parent: Information content entity
constraints: A31, A35, A39, A45, A50
predicates: P016
links:
  - BCSOR:101 BCSO:0474 | derived from: the model is fitted on a development dataset with declared population and provenance
  - BCSOR:007 BCSO:0017 | has state variable: its predictors, each with definition, unit and measurement time
  - BCSOR:117 BCSO:0815 | has quality: its predictive performance (discrimination, calibration, clinical utility)
  - BCSOR:066 BCSO:0213 | has boundary condition: the population, setting, predictor definitions and time of prediction it was developed for
  - BCSOR:108 BCSO:0232 | has horizon: the outcome horizon of a prognostic model, or zero for a diagnostic one
  - BCSOR:112 BCSO:0814 | tested by: internal and external validation
  - BCSOR:031 BCSO:0109 | has provenance: developer, version, training data and code
---
# BCSO:0376 Prediction model

## 1. Identity
ID BCSO:0376, label Prediction model, module M08 Diagnostic Reasoning, release parent Information content entity (RC-3.0 draft, Tier 1).
Definition: "An information content entity mapping predictor values to an estimated probability or value of a current (diagnostic) or future (prognostic) target state for a defined population."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a specified function with fitted parameters, a version, and a declared population and use. The running software that evaluates it is an estimator; the model is what it evaluates. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a logistic regression early-warning score, NEWS2 (an expert-derived points score), the ABC massive-transfusion score, the Epic Sepsis Model (a proprietary penalized regression), a gradient-boosted or neural risk model.
- Causal model BCSO:0117: encodes intervention effects; a prediction model encodes association and may not be used to answer "what if we act" (A15).
- Estimator BCSO:0030: the functional entity that runs the model and estimates a latent state; the model is its specification.
- Diagnostic test BCSO:0119: a procedure; a thresholded model behaves like a test and inherits its accuracy measures.
- Prognosis BCSO:0128: the patient-level prediction produced; the model is the general mapping.
- Decision rule BCSO:0273: maps a probability to an action; a model plus a threshold makes one, but the model alone does not prescribe.

## 4. Necessary conditions
- Declared predictors with definitions and measurement times.
- A declared target state (outcome) with definition, and for prognostic models a horizon.
- A declared population for which estimates are intended.
- A mapping from predictors to a probability or value. Remove the population and its estimates have no reference class.

## 5. Required attributes
- `model_id`, `version`, `type` (diagnostic | prognostic), `predictors[]` with units and timing, `outcome` definition, `horizon`, `population` and setting (A45), `functional_form` and parameters or a locked artifact hash, `intercept` / baseline risk, `development_dataset_ref`, `validation_refs[]`, `performance` (AUROC, calibration slope and intercept, net benefit), `intended_use`, `reporting_standard` (TRIPOD or TRIPOD+AI), `risk_of_bias` (PROBAST).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- derived from (BCSOR:101) BCSO:0474 Dataset: the development data.
- has state variable (BCSOR:007) BCSO:0017 State variable: predictors.
- has quality (BCSOR:117) BCSO:0815 Predictive performance.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.
- has horizon (BCSOR:108) BCSO:0232 Outcome horizon.
- tested by (BCSOR:112) BCSO:0814 Model validation.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- Incoming: BCSO:0387 Diagnostic accuracy, BCSO:0375 Diagnostic specificity and BCSO:0378 Probabilistic calibration are qualities of it.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes prediction models as a class; individual scores (NEWS2, ESI) may carry LOINC panel codes, which belong in their own profiles.

## 8. Physiological exemplar
The Epic Sepsis Model, a proprietary model embedded in a widely used electronic record, scores inpatients every 15 minutes. The developer reported AUROC 0.76 to 0.83; external validation at Michigan Medicine on 38,455 hospitalizations found AUROC 0.63 (95% CI 0.62 to 0.64), and at a score threshold of 6, sensitivity 33 percent, specificity 83 percent and PPV 12 percent [S1, high]. For haemorrhage, the ABC score is a four-item points model for massive transfusion [S2, moderate], and the shock index is a single-ratio predictor whose classes track transfusion requirement [S3, moderate].

## 9. Failure and pathophysiology
Prediction models fail by overfitting (optimistic apparent performance, calibration slope below 1 on new data), by dataset shift between development and deployment, by predictors measured differently in practice, by outcome definitions that leak treatment (for example a sepsis label partly defined by antibiotic orders the model also sees), and by use outside the intended population [S4, high] [S5, high]. Most published models are at high risk of bias by PROBAST, usually from small samples and poor handling of missing data [S6, high].

## 10. Observables and measurement
Performance is assessed by discrimination (AUROC, c-statistic), calibration (calibration plot, slope, intercept or calibration-in-the-large, observed/expected ratio) and clinical utility (net benefit by decision curve analysis) on data not used for fitting [S4, high] [S7, high]. Reporting follows TRIPOD 2015 and, for machine-learning models, TRIPOD+AI 2024 [S8, high] [S9, high]; risk of bias is appraised with PROBAST [S6, high]. Sample size for development is set by the criteria of Riley et al., which target small overfitting (expected shrinkage ≥ 0.9) and precise intercept [S10, high].

## 11. Temporal behaviour
A model is fixed at its version while the world moves: performance decays through calibration drift as case mix, practice and outcome rates change, so a deployed model needs monitoring and scheduled recalibration or redevelopment [S11, moderate]. Diagnostic models predict a current state (horizon zero); prognostic models must declare the horizon (for example sepsis within 6 h, death at 30 days). [authoring judgment]

## 12. Clinical reasoning use
Question: what is this patient's estimated probability of the target state, and how trustworthy is that number here? The error from ignoring the class is treating a score as a test result with fixed accuracy, ignoring its population, calibration and version, as happened when a vendor's reported discrimination was assumed to hold in a new hospital [S1, high].

## 13. Intervention and pharmacological evidence
A model's alerts are an intervention on clinicians; whether a model improves outcomes needs an impact study (cluster RCT or stepped-wedge), which is separate from accuracy validation [Evidence: expert consensus] [S4, high]. Treatment given because of a model's prediction changes the outcome it predicts (treatment paradox), which biases later validation. [authoring judgment]

## 14. Non-biological realization
Any trained classifier or risk scorer, including a learned failure predictor or value function inside an agent; the same need for a declared population, horizon, versioning and validation applies. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
f_θ: X → [0, 1], p̂(x) = P̂(Y = 1 | X = x, Π, h) for predictors x, population Π, horizon h, fitted parameters θ from dataset D_dev [S4, high]. Logistic case: logit p̂ = β₀ + βᵀx. Validation estimates on D_val: AUROC; calibration intercept a and slope b from logit P(Y = 1) = a + b·logit p̂; net benefit NB(p_t) = TP/n − FP/n × p_t/(1 − p_t) [S7, high] [S12, high].

## 16. Parameters and ranges
- Epic Sepsis Model external AUROC, hospitalization level | AUC_ESM_ext | 0.63 (95% CI 0.62 to 0.64) | dimensionless | [S1, high]
- Epic Sepsis Model developer-reported AUROC | AUC_ESM_dev | 0.76 to 0.83 | dimensionless | [S1, high]
- ideal calibration slope on validation data | b_ideal | 1 | dimensionless | [S7, high]
- ideal calibration intercept on validation data | a_ideal | 0 | logit units | [S7, high]
- target expected shrinkage for development sample size | S_target | at least 0.9 | dimensionless | [S10, high]

## 17. Computational realization
A versioned `PredictionModel` artifact with locked parameters or hash, intended-use declaration and performance record. RT03 (ontology and profile resolver) resolves the version and intended population; RT05 (semantic validator) refuses evaluation when an input's population, units or predictor timing fall outside the declared domain; RT11 (monitor) tracks calibration and discrimination in deployment; RT12 replays any score from pinned inputs and version (P014). [authoring judgment]

## 18. Predicate roles
- P016 SafeAbstentionRequired: when a consequence-bearing action would rest on a model output and the case lies outside the model's declared population, or its monitoring status is unknown, the action abstains or escalates. The model supplies the "mapping entitlement or monitoring unknown" condition; P016 does not name BCSO:0376 in its source basis, and the binding is by role. [authoring judgment]

## 19. Executable check
`validate_prediction_model(m)` requires version, outcome definition, horizon (prognostic), population, predictors with units and at least one validation reference. It refuses a model with no validation on data not used in fitting, refuses use for a case outside its declared population without an override record, and refuses a probability output when only discrimination (no calibration) has been assessed for a use that needs absolute risk.

## 20. Falsifier
If deployed prediction models with declared populations and versions did not lose calibration or discrimination when moved to new settings more often than chance, the boundary-condition and monitoring requirements of this record would be unnecessary burden.

## 21. Competency questions
- What probability does the model give for this patient, at which version, for which outcome and horizon?
- Is this patient inside the model's validated population?
- How well calibrated and discriminating is the model here, and when was that last checked?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the model declares population, setting and horizon.
- A35 Version provenance: every score is traceable to a model version.
- A39 Model-error allowance: out-of-distribution inputs are representable and flagged.
- A45 Reference contextuality: estimates refer to a named population.
- A50 Transportability burden: moving a model to a new site requires declared assumptions and local validation.

## 23. Source register
- S1: Wong A, Otles E, Donnelly JP et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070, doi:10.1001/jamainternmed.2021.2626.
- S2: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC?, Journal of Trauma 66(2):346 to 352.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement?, Critical Care 17(4):R172.
- S4: Steyerberg EW, 2019, Clinical Prediction Models: A Practical Approach to Development, Validation, and Updating, 2nd edition, Springer; edition and page to confirm.
- S5: Finlayson SG et al., 2021, The clinician and dataset shift in artificial intelligence, New England Journal of Medicine 385(3):283 to 286.
- S6: Wolff RF et al., 2019, PROBAST: a tool to assess the risk of bias and applicability of prediction model studies, Annals of Internal Medicine 170(1):51 to 58.
- S7: Van Calster B, McLernon DJ, van Smeden M, Wynants L and Steyerberg EW, 2019, Calibration: the Achilles heel of predictive analytics, BMC Medicine 17:230.
- S8: Collins GS, Reitsma JB, Altman DG and Moons KGM, 2015, Transparent reporting of a multivariable prediction model for individual prognosis or diagnosis (TRIPOD): the TRIPOD statement, BMJ 350:g7594.
- S9: Collins GS et al., 2024, TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods, BMJ 385:e078378.
- S10: Riley RD et al., 2020, Calculating the sample size required for developing a clinical prediction model, BMJ 368:m441.
- S11: Davis SE, Lasko TA, Chen G, Siew ED and Matheny ME, 2017, Calibration drift in regression and machine learning models for acute kidney injury, Journal of the American Medical Informatics Association 24(6):1052 to 1061.
- S12: Vickers AJ and Elkin EB, 2006, Decision curve analysis: a novel method for evaluating prediction models, Medical Decision Making 26(6):565 to 574.

## 24. Known gaps and limitations
Release finding: the class sits in M08 Diagnostic Reasoning but covers prognostic models and is the object of M27 validation and updating; the module placement is workable. Model development BCSO:0830 is Tier 2, so the development process has no in-scope link (wanted link: BCSOR:101 BCSO:0830 or a "produced by" relation, Tier 2). Discrimination BCSO:0390 is Tier 2 (wanted link: BCSOR:117 BCSO:0390). The relation set has no "produces" relation from a model to its per-patient output (Prognosis BCSO:0128, Risk BCSO:0129); BCSOR:101 derived from could be used from the output side.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
