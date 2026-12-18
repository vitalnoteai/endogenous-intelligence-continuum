---
id: BCSO:0846
label: External validation
module: M27
parent: BCSO:0814
constraints: A29, A31, A39, A50
predicates: P006
links:
  - BCSOR:112 BCSO:0264 | tests: whether the model's performance transports to the new population, setting, time or source
  - BCSOR:112 BCSO:0376 | tests: a fixed prediction model on data from outside its development sample
  - BCSOR:074 BCSO:0815 | observes: discrimination, calibration and clinical utility in the new data
  - BCSOR:074 BCSO:0811 | observes: differences in case mix, predictors and outcome rates between development and validation data
  - BCSOR:044 BCSO:0830 | follows: external validation comes after model development and internal validation
  - BCSOR:106 BCSO:0211 | satisfies: a passing external validation in the target setting discharges the target-domain validation obligation
---
# BCSO:0846 External validation

## 1. Identity
ID BCSO:0846, label External validation, module M27 Knowledge Generation & Learning Systems, release parent BCSO:0814 Model validation (RC-3.0 draft, Tier 3).
Definition: "A model validation using data from a different population, setting, time or source than the development data."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A planned process, a subkind of model validation distinguished by where its data come from. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Kinds by what differs: temporal (later period), geographic (other sites or countries), domain or spectrum (different case mix or care setting), and methodological (different measurement of predictors or outcome) [S1, high] [S2, high].
- Model validation BCSO:0814: parent; internal validation by bootstrap or cross-validation reuses the development sample and estimates optimism, not transport.
- Internal-external validation (leave-one-site-out within pooled data) sits between the two; the record counts it as external only for the held-out site. [authoring judgment]
- Causal transport test BCSO:0265: tests whether a causal effect transports; external validation tests whether predictive performance does.
- Replication attempt BCSO:0837: repeats an inquiry; an external validation is the model-specific case.
- Dataset shift BCSO:0811: the process that makes external performance differ; external validation measures its consequence.

## 4. Necessary conditions
- A fixed model, not refitted on the validation data.
- Validation data differing from the development data in population, setting, time or source, with the difference declared.
- Prespecified criteria (inherited from Model validation). A random split of the development sample is not external.

## 5. Required attributes
- `model_ref` and locked version, `development_data_summary`, `validation_data_ref` with population, setting, period, n, events, `difference_type` (temporal, geographic, domain, methodological), `predictor_and_outcome_definitions` and differences, `results` (AUROC, calibration slope and intercept, net benefit, with CIs), `case_mix_comparison`, `verdict`, `independent_investigators` (yes or no).

## 6. Connections
- is_a BCSO:0814 Model validation (release parent).
- tests (BCSOR:112) BCSO:0264 Transportability assumption.
- tests (BCSOR:112) BCSO:0376 Prediction model.
- observes (BCSOR:074) BCSO:0815 Predictive performance.
- observes (BCSOR:074) BCSO:0811 Dataset shift.
- follows (BCSOR:044) BCSO:0830 Model development.
- satisfies (BCSOR:106) BCSO:0211 Validation obligation.

## 7. Domain profile bindings
Not warranted: external validation is a methodological process reported under TRIPOD; no terminology code identifies it.

## 8. Physiological exemplar
Wong et al. externally validated the Epic Sepsis Model at Michigan Medicine in 27,697 patients (38,455 hospitalizations): AUROC 0.63 against developer-reported 0.76 to 0.83, sensitivity 33 percent and positive predictive value 12 percent at the recommended threshold [S3, high]. Different site, different outcome definition and independent investigators: a geographic and methodological external validation that showed the model did not transport. A shock-index transfusion rule derived in one trauma registry would need the same before prehospital use elsewhere. [authoring judgment]

## 9. Failure and pathophysiology
Failures: "external" data that are in fact similar to the development data, so the test says little about transport [S4, high]; too few events (fewer than about 100) for stable estimates [S5, high]; reporting discrimination without calibration, which is what shifts most across settings; recalibrating on the validation data and reporting the recalibrated result as external performance; validation done only by the developer. [authoring judgment]

## 10. Observables and measurement
AUROC, calibration slope and intercept (calibration-in-the-large), calibration plot, net benefit, with CIs; case-mix comparison (distribution of linear predictor, outcome rate) between development and validation data to interpret whether the test was one of reproducibility or transportability [S4, high] [S1, high].

## 11. Temporal behaviour
A snapshot of one setting at one time. Temporal external validation must be repeated as practice, coding and population change; a model valid at release can fail later. [authoring judgment]

## 12. Clinical reasoning use
Question: has this model been shown to work in a population like ours, by someone other than its developers? The error from ignoring the class is trusting developer-reported performance in a setting where it was never tested, as happened with the Epic Sepsis Model [S3, high].

## 13. Intervention and pharmacological evidence
Methodological guidance recommends external validation before clinical use, with at least 100 and preferably 200 events, and reporting of calibration as well as discrimination [Evidence: expert consensus] [S5, high] [S6, high].

## 14. Non-biological realization
Out-of-distribution evaluation of a machine-learning model on data from a new site, time period or sensor: a held-out hospital, a later quarter of production traffic, a new camera. Mapping kind: identity/reuse (the same statistical process); TM0. [authoring judgment]

## 15. Mathematical representation
Model f fixed on D_dev ~ P_dev. External data D_ext ~ P_ext with P_ext ≠ P_dev declared along a difference axis. Compute Perf(f, D_ext); calibration by logistic regression logit(y) = a + b · lp(f) on D_ext, ideal a = 0, b = 1 [S4, high]. Transport verdict = ∧_j [Perf_j(f, D_ext) ∈ criterion_j]. [authoring judgment]

## 16. Parameters and ranges
- minimum events for external validation | n_events_val | at least 100, preferably 200 | events | [S5, high]
- ideal calibration slope in validation | b_ideal | 1 | dimensionless | [S4, high]
- Epic Sepsis Model external AUROC | AUC_ext | 0.63 | dimensionless | [S3, high]

## 17. Computational realization
An `ExternalValidationRun` (subtype of `ValidationRun`) that records the difference axis and the case-mix comparison. RT09 (assurance kernel) allows consequence-bearing use in a deployment profile only when a passing external validation exists for a population matching that profile (P006); RT11 (monitor) schedules temporal revalidation. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient: an external validation is the evidence whose scope (population and setting), freshness and independence P006 checks before a model output may support use in a new setting. P006 does not name BCSO:0846 in its source basis; the binding is by role, as for the parent BCSO:0814. [authoring judgment]

## 19. Executable check
`validate_external(v)` requires a locked model, a declared difference axis and a case-mix comparison. It refuses a run whose data share patients or period with the development data, refuses a model refitted on the validation data, and refuses a verdict from fewer events than the profile minimum.

## 20. Falsifier
If performance in internal validation predicted performance in external settings as well as external validation itself did, across many models and settings, external validation would add no information.

## 21. Competency questions
- Has this model been externally validated, along which difference (time, place, case mix, method)?
- How did calibration and discrimination change from development?
- Was the validation independent of the developers?

## 22. Axiom bindings
- A29 Target-domain validation: external validation is the target-domain evidence before reliance.
- A31 Boundary-condition obligation: the validated population and setting state the model's known validity limits.
- A39 Model-error allowance: degraded external performance is expected and represented.
- A50 Transportability burden: transport of the model is tested, not assumed from similarity.

## 23. Source register
- S1: Justice AC, Covinsky KE, Berlin JA, 1999, Assessing the generalizability of prognostic information, Annals of Internal Medicine 130(6):515 to 524.
- S2: Steyerberg EW, 2019, Clinical Prediction Models, 2nd edition, Springer; validation chapters; edition and page to confirm.
- S3: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S4: Debray TPA, Vergouwe Y, Koffijberg H, Nieboer D, Steyerberg EW, Moons KGM, 2015, A new framework to enhance the interpretation of external validation studies of clinical prediction models, Journal of Clinical Epidemiology 68(3):279 to 289.
- S5: Collins GS, Ogundimu EO, Altman DG, 2016, Sample size considerations for the external validation of a multivariable prognostic model: a resampling study, Statistics in Medicine 35(2):214 to 226.
- S6: Collins GS et al., 2024, TRIPOD+AI statement, BMJ 385:e078378.

## 24. Known gaps and limitations
Release finding: the definition lists population, setting, time or source but not "independent investigators", which many authors treat as part of external validation; the record makes it an attribute. Internal-external validation falls between parent and child. BCSOR:112 tests BCSO:0264 Transportability assumption is apt in spirit, though BCSO:0264 is defined for causal or mechanistic evidence, not predictive performance; a predictive transportability assumption has no class. Replication attempt BCSO:0837 asked for a subclass or member link; no relation expresses "is a case of" between sibling processes. Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
