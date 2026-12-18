---
id: BCSO:0830
label: Model development
module: M27
parent: Planned process
constraints: A13, A31, A35, A39
predicates: none
links:
  - BCSOR:075 BCSO:0376 | has result: the fitted and selected prediction model, with its specification and coefficients
  - BCSOR:015 BCSO:0474 | consumes: the development dataset used for specification, fitting and selection
  - BCSOR:093 BCSO:0273 | uses decision rule: prespecified criteria for selecting predictors and choosing among candidate models
  - BCSOR:044 BCSO:0814 | precedes: model validation on data not used in fitting follows development
  - BCSOR:025 BCSO:0833 | contributes to: flexible fitting of many candidate predictors on few events contributes to overfitting
  - BCSOR:064 BCSO:0672 | maps to: fitting a model to data is the machine counterpart of learning from experience
---
# BCSO:0830 Model development

## 1. Identity
ID BCSO:0830, label Model development, module M27 Knowledge Generation & Learning Systems, release parent Planned process (RC-3.0 draft, Tier 2).
Definition: "A planned process of specifying, fitting and selecting a model from a development dataset."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A planned process: specify the question, outcome and candidate predictors; fit; select; produce a model artifact. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: development of the ABC score for predicting massive transfusion in trauma from four bedside items; fitting a logistic regression sepsis-risk model to electronic record data; training a neural network on images.
- Model validation BCSO:0814: evaluates on data not used in fitting; development uses the development data. Internal validation by resampling is often reported with development but is a separate process.
- Model updating (BCSO:0831, Tier 2): revises an existing deployed model; development creates a new one.
- Prediction model BCSO:0376: the product.
- Study BCSO:0817: model development can be done as a study under a protocol; the class requires a plan, not necessarily a registered protocol.
- Causal model BCSO:0117 and Dynamical model BCSO:0303: also models, developed differently (from mechanism or causal assumptions); this record's measures are for prediction models.

## 4. Necessary conditions
- A development dataset.
- A model specification (outcome, candidate predictors, functional form or architecture).
- Fitting and selection producing one model. Without a declared development dataset, the model cannot be validated on independent data, because no one knows what "independent" means.

## 5. Required attributes
- `development_id`, `question` and intended use, `outcome` definition and horizon, `candidate_predictors[]`, `dataset_ref` and version (population, setting, period, events), `missing_data_method`, `model_class`, `selection_procedure`, `shrinkage_or_penalization`, `sample_size_justification`, `apparent_performance`, `internal_validation`, `model_ref` and version, `code_ref`, `reporting_standard` (TRIPOD), `performed_at` (A02).

## 6. Connections
- is_a Planned process (release parent, upper level).
- has result (BCSOR:075) BCSO:0376 Prediction model.
- consumes (BCSOR:015) BCSO:0474 Dataset.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: selection criteria.
- precedes (BCSOR:044) BCSO:0814 Model validation (the wanted link in BCSO:0814 field 24).
- contributes to (BCSOR:025) BCSO:0833 Overfitting.
- maps to (BCSOR:064) BCSO:0672 Learning.

## 7. Domain profile bindings
Reporting binds to TRIPOD in a clinical prediction profile [S1, high].

## 8. Physiological exemplar
The ABC (assessment of blood consumption) score was developed to predict massive transfusion in trauma from four items available early: penetrating mechanism, emergency department systolic pressure 90 mmHg or less, heart rate 120 or more, and a positive FAST examination; one point each, with a score of 2 or more prompting activation of a massive transfusion protocol [S4, moderate]. The development choices (four binary items rather than continuous values, a cut-off of 2) trade some discrimination for bedside use; the heart-rate item is blunted in patients on beta-blockers, a boundary condition of the model. [authoring judgment] on the beta-blocker boundary.

## 9. Failure and pathophysiology
Development fails by too few outcome events for the number of candidate predictors (overfitting, optimistic apparent performance) [S2, high] [S3, moderate], by data-driven predictor selection without shrinkage, by dichotomizing continuous predictors, by mishandling missing data, by outcome definitions that leak information from the future, and by development data unrepresentative of the intended population [S5, high].

## 10. Observables and measurement
Apparent and optimism-corrected discrimination and calibration, the shrinkage factor, events per candidate parameter, and the sample size achieved against a calculated minimum [S2, high]. A rule of thumb of at least 10 events per variable came from simulation [S3, moderate] and has been replaced by explicit sample size criteria [S2, high].

## 11. Temporal behaviour
A development run takes hours (a regression) to weeks (large neural networks). The model inherits the period of its data; performance degrades as practice and populations shift after development. [authoring judgment]

## 12. Clinical reasoning use
Question: from what data, population and period was this score or model developed, with how many events, and what does that limit? The error from ignoring the class is applying a model outside its development population, or trusting its apparent performance. [S5, high]

## 13. Intervention and pharmacological evidence
Not warranted: model development produces a prediction model; whether its use improves outcomes is tested later in impact studies, recorded under validation and intervention classes.

## 14. Non-biological realization
A training run: specifying architecture and objective, fitting on a training split, selecting hyperparameters on a tuning split, and producing a versioned checkpoint. Mapping kind: functional; TM2, since the procedure is the same in kind. [authoring judgment]

## 15. Mathematical representation
Given development data D = {(x_i, y_i)}, model family F = {f_θ}, loss L and penalty λR: θ̂ = argmin_θ Σ L(y_i, f_θ(x_i)) + λR(θ); selection picks among families or λ by a criterion C (cross-validation error, AIC). Expected optimism = E[performance_apparent − performance_new]; shrinkage factor S estimates it for calibration slope. [authoring judgment]

## 16. Parameters and ranges
- ABC score threshold for predicting massive transfusion | ABC_cut | 2 or more | points | [S4, moderate]
- traditional minimum events per candidate variable in logistic regression | EPV_min_Peduzzi | 10 | events per variable | [S3, moderate]
- target expected uniform shrinkage factor in sample size calculation for model development | S_shrink_target | 0.9 or more | dimensionless | [S2, high]

## 17. Computational realization
A `ModelDevelopment` record in RT06 (event-sourced state store) linking dataset version, specification, code, selection procedure and resulting model version. RT05 (semantic validator) refuses a model artifact without a resolvable development dataset version; RT04 (type and unit checker) checks predictor units against the model specification; RT12 replays training from pinned data and code where deterministic. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0830 in its source basis; its product model enters P014 VersionClosed and P006 only through versions and validation evidence.

## 19. Executable check
`validate_model_development(d)` requires question, outcome definition, candidate predictors, dataset version with event count, selection procedure and resulting model version. It refuses a model whose development dataset version cannot be resolved, refuses one whose validation data overlap the development data, and flags development with fewer events than the declared sample size criterion.

## 20. Falsifier
If models whose development was fully specified (dataset version, events, selection procedure, shrinkage) performed no better on external validation than models developed without such specification, the class's required attributes would not matter for reliability.

## 21. Competency questions
- From which dataset, population and period was this model developed, with how many outcome events?
- How were predictors selected, and was shrinkage applied?
- Which validation followed development?

## 22. Axiom bindings
- A13 Provenance requirement: the model traces to its data, code and procedure.
- A31 Boundary-condition obligation: the development population and period set the model's known validity limits.
- A35 Version provenance: dataset and model versions are identifiable.
- A39 Model-error allowance: development records the optimism and limits that later validation tests.

## 23. Source register
- S1: Collins GS, Reitsma JB, Altman DG and Moons KGM, 2015, Transparent reporting of a multivariable prediction model for individual prognosis or diagnosis (TRIPOD): the TRIPOD statement, Annals of Internal Medicine 162(1):55 to 63.
- S2: Riley RD et al., 2020, Calculating the sample size required for developing a clinical prediction model, BMJ 368:m441.
- S3: Peduzzi P, Concato J, Kemper E, Holford TR and Feinstein AR, 1996, A simulation study of the number of events per variable in logistic regression analysis, Journal of Clinical Epidemiology 49(12):1373 to 1379.
- S4: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)?, Journal of Trauma 66(2):346 to 352.
- S5: Steyerberg EW, 2019, Clinical Prediction Models: A Practical Approach to Development, Validation, and Updating, 2nd edition, Springer; chapter and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition covers "a model" in general, but the record's measures (events per variable, shrinkage, discrimination) are for prediction models, as in BCSO:0814; development of mechanistic or causal models needs its own measures. The link to Overfitting BCSO:0833 uses BCSOR:025 contributes to, a causal relation; A14 applies and the claim rests on simulation and methods literature. BCSOR:015 consumes for "uses as development data" is strained, as in BCSO:0814 (wanted relation: "uses data"). Mapping to Learning BCSO:0672 uses BCSOR:064, a translation relation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
