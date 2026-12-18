---
id: BCSO:0833
label: Overfitting
module: M27
parent: Quality
constraints: A31, A39, A40, A60
predicates: none
links:
  - BCSOR:117 BCSO:0376 | quality of: a fitted prediction model, or any model learned from a finite sample
  - BCSOR:111 BCSO:0670 | inhibits: fitting sample-specific noise defeats generalization to new data from the same or another population
  - BCSOR:104 BCSO:0814 | assessed by: model validation estimates its extent as optimism, the gap between apparent and validated performance
  - BCSOR:025 BCSO:0815 | contributes to: inflated apparent and reduced validated predictive performance, typically miscalibration with a slope below 1
---
# BCSO:0833 Overfitting

## 1. Identity
ID BCSO:0833, label Overfitting, module M27 Knowledge Generation & Learning Systems, release parent Quality (RC-3.0 draft, Tier 2).
Definition: "A quality of a model that captures sample-specific noise, yielding performance in development data that does not generalise."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality inhering in a fitted model relative to the sample it was fitted on and the population it is meant for. It is graded (a degree, measured as optimism or shrinkage needed), not all-or-none. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a logistic regression with 30 candidate predictors selected by stepwise testing on 80 events; a deep network that reaches near-zero training error on randomly relabelled data; a sepsis score tuned on one hospital whose apparent AUROC far exceeds its later external AUROC.
- Dataset shift BCSO:0811: performance drops because the deployment distribution differs; overfitting drops performance even on new data from the same distribution. Test: does performance hold on a fresh random sample of the development population?
- Noise BCSO:0107: a quality of data; overfitting is a quality of a model that has fitted that noise.
- Bias BCSO:0108: systematic error in estimates or data; overfitting is variance-driven error from too flexible a model for the sample. Underfitting (too rigid a model) is its opposite and is not covered by this class.
- Predictive performance BCSO:0815: the measured agreement of predictions with outcomes; overfitting is one cause of a gap between apparent and validated performance.
- Multiplicity BCSO:0365: many tests or selections inflate false findings; it is a main driver of overfitting in model selection but is a quality of an analysis, not of a model.

## 4. Necessary conditions
- A model fitted to a finite development sample.
- Apparent (development) performance that exceeds performance on new data from the intended population.
- The excess is attributable to fitting sample-specific variation, not to a change of population (remove this and the gap is dataset shift).

## 5. Required attributes
- `model_ref`, `development_sample` (n, events, candidate predictors or parameters), `apparent_performance`, `validated_performance` (internal or external), `optimism` per metric, `calibration_slope` on validation, `shrinkage_applied`, `scale` (A53: one model, one population), `assessed_at` (A02).

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0376 Prediction model.
- inhibits (BCSOR:111) BCSO:0670 Generalization.
- assessed by (BCSOR:104) BCSO:0814 Model validation.
- contributes to (BCSOR:025) BCSO:0815 Predictive performance (its degradation on new data).

## 7. Domain profile bindings
Not warranted: overfitting is a statistical property of fitted models, and no clinical or engineering terminology code identifies it cleanly.

## 8. Physiological exemplar
A model predicting massive transfusion from heart rate, blood pressure, shock index, base deficit, FAST result and twenty other candidate variables, selected by univariable p-values on a single-centre sample with few massive-transfusion events, would show high apparent discrimination and a calibration slope well below 1 on validation, with predictions too extreme at both ends; sample size methods for prediction models exist to prevent exactly this [S2, high] [S1, high]. [authoring judgment]

## 9. Failure and pathophysiology
Drivers: many candidate predictors or parameters relative to events, data-driven predictor selection (stepwise, univariable screening), dichotomizing continuous predictors, flexible learners without regularization, and repeated tuning against the same test set until it is effectively training data [S1, high] [S3, high]. The rule of thumb of 10 events per variable came from simulation of logistic regression [S4, moderate]; later work shows required sample size depends on outcome prevalence, expected fit and number of parameters, so a fixed ratio is not sufficient [S2, high]. Highly flexible neural networks can fit randomly assigned labels perfectly, showing that capacity alone does not explain generalization [S5, moderate].

## 10. Observables and measurement
Optimism (apparent minus validated performance) estimated by bootstrap or cross-validation; calibration slope on validation data (below 1 indicates overfitting, predictions too extreme); gap between training and validation loss curves in machine learning [S1, high] [S2, high].

## 11. Temporal behaviour
Overfitting is fixed at fitting time for a given model version; it shows up immediately on first validation and does not grow with time, unlike drift. In iterative training it increases with training epochs beyond the point where validation loss is lowest. [authoring judgment]

## 12. Clinical reasoning use
Question: is this model's reported performance likely to hold for our patients, or was it flattered by fitting noise? The error from ignoring the class is adopting a score validated only on its development data, then finding predictions too extreme and decisions mis-thresholded [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: overfitting is a property of statistical models, so no drug or clinical intervention acts on it; its remedies (shrinkage, penalization, adequate sample size, validation) are methods covered in fields 9, 10 and 15.

## 14. Non-biological realization
The same quality in machine learning: a model memorizes training data, with low training loss and high test loss; remedies are regularization, early stopping, data augmentation and held-out test sets. Mapping kind: identity/reuse, since the statistical concept is the same. A heuristic analogue in cognition is over-generalized learning from few episodes, TM0. [authoring judgment]

## 15. Mathematical representation
Optimism O = E[Perf(f̂, D_dev)] − E[Perf(f̂, D_new)] with D_new from the same population [S1, high]. For a logistic model, the expected calibration slope on new data is below 1 when overfitted; a heuristic shrinkage factor s ≈ (χ²_model − df)/χ²_model gives the multiplier for the coefficients [S1, high]. Overfit(f̂) holds when O exceeds a profile tolerance or validated slope < 1 − δ. [authoring judgment]

## 16. Parameters and ranges
- ideal calibration slope on new data | b_ideal | 1 | dimensionless | [S1, high]
- target expected shrinkage factor in sample size calculation | S_target | 0.9 or above | dimensionless | [S2, high]
- historical events-per-variable rule of thumb (not sufficient on its own) | EPV_rule | 10 | events per candidate parameter | [S4, moderate]

## 17. Computational realization
An `overfitting` assessment attached to each model version: optimism per metric, validated calibration slope, development events per parameter. RT05 (semantic validator) refuses to register a model whose only performance evidence is apparent performance; RT09 (assurance kernel) blocks consequence-bearing use when validated slope or optimism is outside profile tolerance. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0833 in its source basis; overfitting reaches predicates only through the validation evidence that P006 evaluates for a model.

## 19. Executable check
`assess_overfitting(m)` requires development n, events, number of candidate parameters, apparent and validated performance. It refuses an assessment where validated performance comes from data that overlap the development data, refuses a "not overfitted" verdict without any internal or external validation, and flags a validated calibration slope below the profile threshold.

## 20. Falsifier
If models with high apparent performance from small samples and data-driven selection reliably kept that performance on new data from the same population, overfitting as defined here would not be a meaningful failure mode.

## 21. Competency questions
- How much optimism does this model's reported performance contain?
- Was the development sample large enough for the number of parameters fitted?
- Is the validated calibration slope close enough to 1 for use?

## 22. Axiom bindings
- A31 Boundary-condition obligation: a model states the population on which its performance holds.
- A39 Model-error allowance: models are expected to err; overfitting is a named, measurable source of error.
- A40 Falsifiability: overfitting is detected by validation that could show performance holds.
- A60 Executable validation: optimism and slope thresholds are machine-testable.

## 23. Source register
- S1: Steyerberg EW, 2019, Clinical Prediction Models, 2nd edition, Springer; chapters on overfitting, optimism and shrinkage; edition and page to confirm.
- S2: Riley RD et al., 2020, Calculating the sample size required for developing a clinical prediction model, BMJ 368:m441.
- S3: Hawkins DM, 2004, The problem of overfitting, Journal of Chemical Information and Computer Sciences 44(1):1 to 12.
- S4: Peduzzi P, Concato J, Kemper E, Holford TR, Feinstein AR, 1996, A simulation study of the number of events per variable in logistic regression analysis, Journal of Clinical Epidemiology 49(12):1373 to 1379.
- S5: Zhang C, Bengio S, Hardt M, Recht B, Vinyals O, 2017, Understanding deep learning requires rethinking generalization, International Conference on Learning Representations (ICLR).

## 24. Known gaps and limitations
Release finding: definition and parent fit. No relation links a quality to the process that produces it (Model development BCSO:0830 gives rise to overfitting); wanted relation "arises in / gives rise to" between a quality and a process. BCSOR:104 assessed by is defined for assessments of outcomes, states or processes; applying it to a model quality follows the precedent of BCSO:0815. Remedies (shrinkage, penalization) have no class; Preregistration BCSO:0848 (Tier 3) guards against test-set overfitting (wanted link, Tier 3).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
