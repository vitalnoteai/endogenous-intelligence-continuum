---
id: BCSO:0815
label: Predictive performance
module: M27
parent: Quality
constraints: A08, A31, A39, A45, A51
predicates: none
links:
  - BCSOR:117 BCSO:0376 | quality of: the performance of a prediction model in a stated population and period
  - BCSOR:104 BCSO:0814 | assessed by: estimated in internal or external model validation
  - BCSOR:066 BCSO:0213 | has boundary condition: performance holds for the population, setting and period of the validation data
  - BCSOR:019 BCSO:0811 | perturbed by: dataset shift between development and deployment degrades performance
  - BCSOR:102 BCSO:0670 | indicator of: performance on data unlike the development data is the measured indicator of a model's generalization
  - BCSOR:032 BCSO:0104 | has uncertainty: confidence intervals on AUROC, calibration and net benefit
---
# BCSO:0815 Predictive performance

## 1. Identity
ID BCSO:0815, label Predictive performance, module M27 Knowledge Generation & Learning Systems, release parent Quality (RC-3.0 draft, Tier 1).
Definition: "A quality denoting how well a model's predictions agree with observed outcomes, including discrimination, calibration and clinical utility."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality of a model-in-a-population, with three dimensions that do not collapse to one number: discrimination, calibration and clinical utility. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance: "Epic Sepsis Model, Michigan Medicine adult inpatients, 2018 to 2019: AUROC 0.63; at score ≥ 6 sensitivity 33 percent, PPV 12 percent".
- Diagnostic accuracy BCSO:0387 and Probabilistic calibration BCSO:0378: its children, narrower aspects.
- Functional performance BCSO:0025: the general performance of a function; predictive performance is that quality for a predictive function, judged against outcomes.
- Generalization (BCSO:0670, M23): success on data unlike training data. Predictive performance on external data is how generalization is measured; the two differ in that generalization is about the learner, performance about the model-population pair.
- Benefit BCSO:0269: whether using the model improved patient outcomes, which needs an impact study; net benefit is a decision-analytic proxy, not realized benefit.

## 4. Necessary conditions
- A model that issues predictions.
- Observed outcomes for those predictions in a declared population.
- At least one agreement measure. Remove the outcomes and performance is unknowable; remove the population and it has no referent.

## 5. Required attributes
- `model_ref` and version, `dataset_ref` (role: apparent, internal, external, temporal), `population` and period (A45), `n`, `events`, `auroc` with CI, `calibration` (intercept, slope, curve), `brier`, `net_benefit` over a threshold range, `threshold_metrics` (Se, Sp, PPV at declared thresholds), `optimism_correction` method if internal.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0376 Prediction model.
- assessed by (BCSOR:104) BCSO:0814 Model validation.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.
- perturbed by (BCSOR:019) BCSO:0811 Dataset shift.
- indicator of (BCSOR:102) BCSO:0670 Generalization.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- Incoming: BCSO:0387 Diagnostic accuracy and BCSO:0378 Probabilistic calibration are is_a children.

## 7. Domain profile bindings
Not warranted: predictive performance is a study-level evaluation property with no clinical terminology code; reporting is governed by TRIPOD, not by coding.

## 8. Physiological exemplar
Epic Sepsis Model: developer-reported AUROC 0.76 to 0.83; in external validation on 38,455 hospitalizations (27,697 patients) at Michigan Medicine, sepsis in 7 percent of hospitalizations, AUROC 0.63, and at the threshold of 6, sensitivity 33 percent, specificity 83 percent, PPV 12 percent; of the 2,552 hospitalizations with sepsis, only 183 (7 percent) were flagged by the model and had not received timely antibiotics, which is the group in which an alert could add value, while the model alerted in 18 percent of all hospitalizations [S1, high]. For haemorrhage, the ABC score's reported sensitivity and specificity for massive transfusion (about 75 and 86 percent) are a threshold summary of its predictive performance [S2, moderate].

## 9. Failure and pathophysiology
Apparent performance (on the development data) is optimistic; internal validation by bootstrap estimates the optimism, external validation tests transport [S3, high]. Performance degrades with dataset shift; calibration usually degrades first [S4, moderate]. Reporting only AUROC hides miscalibration and poor utility at the thresholds that matter [S5, high]. A model can have high AUROC and negative net benefit at the decision threshold in use. [authoring judgment]

## 10. Observables and measurement
Discrimination: AUROC (c-statistic) [S6, high]. Calibration: calibration plot, intercept and slope, O/E [S5, high]. Overall: Brier score [S7, high]. Clinical utility: net benefit across threshold probabilities by decision curve analysis [S8, high]. Validation sample sizes should give at least about 100, preferably 200 or more, events [S5, high].

## 11. Temporal behaviour
Performance is time-indexed: it must be re-estimated on recent data because case mix, outcome rates and practice drift; temporal validation (train on earlier, test on later) is the direct test of decay [S4, moderate] [S3, high].

## 12. Clinical reasoning use
Question: how far should we trust this model's output in our population now, and is it worth acting on? The error from ignoring the class is deploying on the strength of developer-reported discrimination, as in the Epic Sepsis Model case [S1, high].

## 13. Intervention and pharmacological evidence
Whether acting on a model improves patient outcomes is a separate question requiring an impact study (ideally a cluster randomized trial); good predictive performance is necessary but not sufficient [Evidence: expert consensus] [S3, high].

## 14. Non-biological realization
Evaluation metrics of a deployed machine-learning model (AUROC, ECE, precision at k, cost-weighted utility) on held-out and production data. Mapping kind: functional; TM1, since the formal measures are identical across domains. [authoring judgment]

## 15. Mathematical representation
Perf(f, Π, t) = ⟨AUROC, (a, b), Brier, NB(p_t)⟩ where AUROC = P(f(x₁) > f(x₀) | y₁ = 1, y₀ = 0) [S6, high]; logit P(Y = 1) = a + b·logit f(x) [S5, high]; Brier = E[(f(X) − Y)²] [S7, high]; NB(p_t) = TP/n − (FP/n)·p_t/(1 − p_t) [S8, high]. Optimism = Perf_apparent − Perf_validated.

## 16. Parameters and ranges
- Epic Sepsis Model external AUROC | AUC_ext | 0.63 (95% CI 0.62 to 0.64) | dimensionless | [S1, high]
- Epic Sepsis Model developer-reported AUROC | AUC_dev | 0.76 to 0.83 | dimensionless | [S1, high]
- sepsis prevalence, Epic Sepsis Model validation cohort | pi | 0.07 | proportion of hospitalizations | [S1, high]
- AUROC of a non-discriminating model | AUC_null | 0.5 | dimensionless | [S6, high]
- minimum events for external validation | n_events_val | at least 100, preferably 200 | events | [S5, high]

## 17. Computational realization
A `PerformanceRecord` keyed by (model version, dataset, population, period), written by the validation process and by RT11 (monitor) on rolling windows of matured outcomes. RT05 (semantic validator) refuses a performance claim without its dataset role and population; RT09 (assurance kernel) blocks a model's consequence-bearing use when its latest performance record is outside profile tolerance or older than the revalidation interval. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0815 in its source basis; performance reaches predicates only through evidence sufficiency rules in a profile.

## 19. Executable check
`validate_performance(p)` requires model version, dataset role, population, period, events and at least discrimination and calibration. It refuses AUROC-only claims for models used for absolute-risk decisions, refuses apparent performance presented as validated, and refuses a performance claim with fewer events than the profile minimum.

## 20. Falsifier
If external validation of deployed clinical prediction models routinely reproduced the developers' reported discrimination and calibration without local re-estimation, the boundary-condition and time-indexing requirements of this record would be unnecessary.

## 21. Competency questions
- How well does this model discriminate and calibrate in our population now?
- Is the model useful at the threshold we act on (net benefit)?
- Has performance changed since the last validation?

## 22. Axiom bindings
- A08 Health beyond output: one headline metric does not establish a model's fitness.
- A31 Boundary-condition obligation: performance states its population and period.
- A39 Model-error allowance: degradation under shift is representable.
- A45 Reference contextuality: performance refers to a population.
- A51 Decision objective explicitness: clinical utility depends on a declared threshold and harm-benefit trade.

## 23. Source register
- S1: Wong A, Otles E, Donnelly JP et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070, doi:10.1001/jamainternmed.2021.2626.
- S2: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC?, Journal of Trauma 66(2):346 to 352; values to confirm.
- S3: Steyerberg EW, 2019, Clinical Prediction Models, 2nd edition, Springer; edition and page to confirm.
- S4: Davis SE et al., 2017, Calibration drift in regression and machine learning models for acute kidney injury, Journal of the American Medical Informatics Association 24(6):1052 to 1061.
- S5: Van Calster B et al., 2019, Calibration: the Achilles heel of predictive analytics, BMC Medicine 17:230.
- S6: Hanley JA and McNeil BJ, 1982, The meaning and use of the area under a receiver operating characteristic (ROC) curve, Radiology 143(1):29 to 36.
- S7: Steyerberg EW et al., 2010, Assessing the performance of prediction models: a framework for traditional and novel measures, Epidemiology 21(1):128 to 138.
- S8: Vickers AJ and Elkin EB, 2006, Decision curve analysis: a novel method for evaluating prediction models, Medical Decision Making 26(6):565 to 574.

## 24. Known gaps and limitations
Release finding: BCSO:0387 Diagnostic accuracy and BCSO:0378 Probabilistic calibration are placed under this class, but both are defined to cover non-models (tests, reasoning agents); this class's definition says "a model's predictions". Either widen this definition to "a model, test or agent" or move those children to Quality. Discrimination BCSO:0390 (Tier 2) is a named component (wanted link: is_a child, Tier 2). Clinical utility has no class; net benefit is an attribute here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
