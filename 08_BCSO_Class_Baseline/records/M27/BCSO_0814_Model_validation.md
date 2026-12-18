---
id: BCSO:0814
label: Model validation
module: M27
parent: Planned process
constraints: A29, A31, A40, A50, A60
predicates: P006
links:
  - BCSOR:112 BCSO:0376 | tests: evaluates a prediction model's performance on data not used in fitting
  - BCSOR:015 BCSO:0474 | consumes: a validation dataset, whose value as unseen data is used up by repeated looks
  - BCSOR:075 BCSO:0097 | has result: performance estimates with confidence intervals, recorded as measurement records
  - BCSOR:093 BCSO:0273 | uses decision rule: prespecified acceptance criteria for discrimination, calibration and utility
  - BCSOR:106 BCSO:0211 | satisfies: a successful validation discharges the validation obligation for the declared use
---
# BCSO:0814 Model validation

## 1. Identity
ID BCSO:0814, label Model validation, module M27 Knowledge Generation & Learning Systems, release parent Planned process (RC-3.0 draft, Tier 1).
Definition: "A planned process evaluating a model's performance on data not used in its fitting, or by resampling, against prespecified criteria."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A planned process: a protocolled evaluation that consumes a model and data and produces a performance record and a verdict against criteria. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Kinds: internal validation (bootstrap or cross-validation on the development data, estimating optimism), internal-external validation (leave-one-site-out or leave-one-period-out), temporal validation (later data, same place), external validation (different place or population) [S1, high].
- Study BCSO:0817: the parent kind of activity; a validation is a study whose question is a model's performance.
- Causal transport test BCSO:0265: tests whether a causal effect transports; validation tests whether predictive performance holds.
- Diagnostic test BCSO:0119: evaluates a patient; validation evaluates a model.
- Apparent performance on the development data is not validation.

## 4. Necessary conditions
- A fixed model version.
- Evaluation data not used in fitting, or a resampling scheme that corrects for optimism.
- Prespecified criteria. Remove prespecification and the evaluation becomes post-hoc description, open to selective reporting.

## 5. Required attributes
- `model_ref` and locked version, `validation_type` (internal, internal-external, temporal, external), `dataset_ref` with population, period, n, events, `predictor_and_outcome_definitions` (and any differences from development), `criteria` (prespecified), `results` (AUROC, calibration slope and intercept, net benefit, threshold metrics with CIs), `verdict`, `protocol_ref`, `reporting_standard` (TRIPOD or TRIPOD+AI), `date`.

## 6. Connections
- is_a Planned process (release parent, upper level).
- tests (BCSOR:112) BCSO:0376 Prediction model.
- consumes (BCSOR:015) BCSO:0474 Dataset: test data lose their independence as they are reused for model selection.
- has result (BCSOR:075) BCSO:0097 Measurement record.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule.
- satisfies (BCSOR:106) BCSO:0211 Validation obligation.
- Incoming: BCSO:0815 Predictive performance is assessed by it; BCSO:0376 Prediction model is tested by it.

## 7. Domain profile bindings
Not warranted: model validation is a research and governance process; regulatory frameworks describe it, but no terminology code identifies the class.

## 8. Physiological exemplar
Wong et al. externally validated the Epic Sepsis Model in a retrospective cohort of 27,697 patients (38,455 hospitalizations) at Michigan Medicine, using a sepsis definition based on clinical criteria, and found AUROC 0.63 against developer-reported 0.76 to 0.83, sensitivity 33 percent and PPV 12 percent at the recommended threshold [S2, high]. Shock index classes derived from the TraumaRegister DGU [S3, moderate] would need temporal and external validation before use as a transfusion trigger in a prehospital service with a different case mix and blood-pressure method. [authoring judgment]

## 9. Failure and pathophysiology
Validation fails when information leaks from test to training data (patients in both sets, preprocessing fitted on all data), when the test set is reused for model selection until it is effectively training data, when the outcome definition differs or leaks treatment, when samples are too small (fewer than about 100 events), and when only discrimination is reported [S1, high] [S4, high]. External validation in a population like the development one says little about transport. [authoring judgment]

## 10. Observables and measurement
Discrimination (AUROC with CI), calibration (plot, slope, intercept), overall fit (Brier), clinical utility (net benefit), threshold metrics; for internal validation, optimism-corrected estimates by bootstrap [S1, high] [S4, high]. Risk of bias of the validation is appraised with PROBAST [S5, high]; reporting follows TRIPOD or TRIPOD+AI [S6, high] [S7, high].

## 11. Temporal behaviour
Validation is a snapshot. A deployed model needs repeated temporal validation as outcomes mature (for example monthly or quarterly), and revalidation after any change in predictors, data pipeline, outcome definition or population. [authoring judgment]

## 12. Clinical reasoning use
Question: does this model perform well enough, here, for the use we intend? The error from skipping or misreading it is deploying a model whose performance was never tested in the target population, as with widely deployed proprietary models before independent validation [S2, high].

## 13. Intervention and pharmacological evidence
Validation of accuracy is distinct from evidence of benefit; prediction-model impact on outcomes is assessed by comparative studies, ideally cluster randomized trials [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
Held-out evaluation of a machine-learning model: k-fold cross-validation, a locked test set, temporal backtesting, or evaluation on a shifted distribution, against acceptance criteria before release. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Given model f fixed on D_dev and validation data D_val with D_val ∩ D_dev = ∅ (or bootstrap resamples B_k of D_dev): compute Perf(f, D_val); optimism-corrected Perf = Perf_apparent − mean_k[Perf(f_Bk, B_k) − Perf(f_Bk, D_dev)] [S1, high]. Verdict = ∧_j [Perf_j ∈ criterion_j] over prespecified criteria. [authoring judgment]

## 16. Parameters and ranges
- minimum events for external validation | n_events_val | at least 100, preferably 200 | events | [S4, high]
- ideal calibration slope in validation | b_ideal | 1 | dimensionless | [S4, high]
- Epic Sepsis Model external AUROC | AUC_ext | 0.63 | dimensionless | [S2, high]
- bootstrap resamples commonly used for optimism correction | B | 200 or more | resamples | [S1, moderate]

## 17. Computational realization
A `ValidationRun` planned process with locked model hash, dataset hash, protocol and criteria, executed reproducibly; RT12 replays it from pinned data and code (P013, P014). Its result writes a `PerformanceRecord` and a verdict; RT09 (assurance kernel) allows consequence-bearing use only when a passing validation for the declared population exists (P006). [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient: a validation run is the evidence whose scope (population), freshness (date), provenance (locked versions) and uncertainty (CIs, events) P006 checks before a model's output may support a consequence-bearing use. P006 does not name BCSO:0814 in its source basis; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_validation(v)` requires locked model version, dataset with population and period, prespecified criteria and results with CIs. It refuses a run whose data overlap the development data, refuses criteria dated after the results, refuses a verdict based on fewer events than the profile minimum, and refuses apparent performance labelled as validation.

## 20. Falsifier
If performance estimated by internal resampling reliably matched later external performance across settings, the requirement for external and temporal validation before deployment would be unnecessary.

## 21. Competency questions
- Has this model version been validated on data like ours, and against which criteria?
- Did it pass, with what discrimination and calibration?
- Is the validation still current given changes since?

## 22. Axiom bindings
- A29 Target-domain validation: a model moved to a new site is validated there before reliance.
- A31 Boundary-condition obligation: the validation states the population it covers.
- A40 Falsifiability: validation can show the model fails.
- A50 Transportability burden: external validation is the evidence for transport.
- A60 Executable validation: criteria are machine-testable and prespecified.

## 23. Source register
- S1: Steyerberg EW, 2019, Clinical Prediction Models, 2nd edition, Springer; validation chapters; edition and page to confirm.
- S2: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: Van Calster B et al., 2019, Calibration: the Achilles heel of predictive analytics, BMC Medicine 17:230.
- S5: Wolff RF et al., 2019, PROBAST: a tool to assess the risk of bias and applicability of prediction model studies, Annals of Internal Medicine 170(1):51 to 58.
- S6: Collins GS et al., 2015, The TRIPOD statement, BMJ 350:g7594.
- S7: Collins GS et al., 2024, TRIPOD+AI statement, BMJ 385:e078378.

## 24. Known gaps and limitations
Release finding: the definition covers "a model" generally (mechanistic, causal or predictive), but the record's measures are those of prediction models; validation of a dynamical or causal model uses other criteria. Model development BCSO:0830 is Tier 2 (wanted link: BCSOR:044 follows BCSO:0830, Tier 2). BCSOR:015 consumes is the nearest relation for "uses as evaluation data" and is strained; a "uses data" relation would be cleaner.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
