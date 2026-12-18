---
id: BCSO:0378
label: Probabilistic calibration
module: M08
parent: BCSO:0815
constraints: A12, A39, A45, A53
predicates: none
links:
  - BCSOR:117 BCSO:0376 | quality of: the calibration of a prediction model's probabilities in a stated population
  - BCSOR:117 BCSO:0172 | quality of: the calibration of a reasoning agent's stated confidence, human or artificial
  - BCSOR:066 BCSO:0213 | has boundary condition: calibration holds for a population, setting and period, and is lost under shift
  - BCSOR:032 BCSO:0104 | has uncertainty: the sampling uncertainty of calibration slope, intercept and curve
  - BCSOR:019 BCSO:0811 | perturbed by: dataset shift, especially a change in outcome rate, degrades calibration first
---
# BCSO:0378 Probabilistic calibration

## 1. Identity
ID BCSO:0378, label Probabilistic calibration, module M08 Diagnostic Reasoning, release parent BCSO:0815 Predictive performance (RC-3.0 draft, Tier 1).
Definition: "A quality of a prediction model or reasoning agent describing agreement between its stated probabilities or confidence and observed outcome frequencies."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality of a probability-issuing bearer (model or agent) in a population. It can only be observed over many predictions, never in one. Parent Predictive performance fits for models; for a human reasoner it is a stretch (see field 24). [authoring judgment]

## 3. Scope and distinctions
An instance: "risk model M v2.1 in adult ED patients 2025: calibration slope 0.78, calibration-in-the-large +0.4 logits (underpredicts)". Or "this team's 80-percent-confident diagnoses were correct 55 percent of the time".
- Calibration state BCSO:0248: whether an instrument's readings match a reference standard of the measurand. Different referent: physical measurement, not probability statements.
- Diagnostic confidence BCSO:0125: the confidence stated for one conclusion; calibration is how such statements match outcomes across many.
- Discrimination (BCSO:0390, Tier 2): ranking cases above non-cases. A model can discriminate perfectly and be badly calibrated (all risks doubled), or be calibrated-in-the-large and discriminate poorly.
- Uncertainty BCSO:0104: the representation; calibration is whether that representation is honest.

## 4. Necessary conditions
- A bearer that issues probabilities or graded confidence.
- Observed outcomes for those predictions, in a defined population.
- A comparison of predicted with observed frequency. Remove the outcomes and calibration is unknowable.

## 5. Required attributes
- `bearer_ref` and version, `population` and period (A45), `n` and events, `calibration_in_the_large` (O/E ratio or intercept with slope fixed at 1), `calibration_slope`, `calibration_curve` (smoothed), `ece` for machine-learning use, `brier_score`, `ci95` for each, `assessment_date`.

## 6. Connections
- is_a BCSO:0815 Predictive performance (release parent).
- quality of (BCSOR:117) BCSO:0376 Prediction model.
- quality of (BCSOR:117) BCSO:0172 Agent: clinicians, teams and AI agents can be over- or underconfident.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- perturbed by (BCSOR:019) BCSO:0811 Dataset shift.

## 7. Domain profile bindings
Not warranted: calibration is an evaluation property of probability statements with no clinical or device terminology code.

## 8. Physiological exemplar
A sepsis or deterioration risk model developed where sepsis occurs in 10 percent of admissions and deployed where it occurs in 5 percent will, without recalibration, overpredict risk across the range: calibration-in-the-large is off even if AUROC is unchanged [S1, high]. In the Epic Sepsis Model case the output is a 0 to 100 score rather than a stated probability, and the external validation reported discrimination and threshold metrics (sensitivity, specificity, PPV) [S2, moderate]; a score that is not a probability cannot be checked for calibration, which limits its use in expected-value decisions [authoring judgment]. Clinicians show the same failure: in a vignette study, physicians' diagnostic accuracy fell from about 55 percent on easier to about 6 percent on harder cases while their confidence barely changed [S3, moderate].

## 9. Failure and pathophysiology
Overfitting gives slope < 1 (predictions too extreme); a change in outcome rate gives a shifted intercept; modern deep networks are often overconfident [S1, high] [S4, moderate]. Miscalibration misleads decisions that compare risk to a threshold: overprediction causes overtreatment, underprediction undertreatment, even when discrimination is good [S1, high]. In human reasoning, overconfidence drives premature closure and too little testing [S3, moderate].

## 10. Observables and measurement
Calibration hierarchy: mean (calibration-in-the-large, O/E), weak (intercept 0 and slope 1), moderate (smoothed calibration curve on the diagonal), strong (calibrated for every covariate pattern, rarely testable) [S5, high]. Assessed with flexible calibration curves, slope and intercept by logistic recalibration, and Brier score; Hosmer-Lemeshow testing is discouraged [S1, high]. In machine learning, reliability diagrams and expected calibration error (ECE) over binned confidence [S4, moderate]. Validation samples need at least about 100, preferably 200 or more, events for a stable calibration curve [S1, high].

## 11. Temporal behaviour
Calibration decays faster than discrimination as outcome rates and practice drift; drift is detectable over months to years in deployed models [S6, moderate]. It can be restored by updating the intercept, intercept and slope, or refitting. [authoring judgment]

## 12. Clinical reasoning use
Question: when this model or clinician says 30 percent, does the event happen about 30 percent of the time here? Needed whenever an absolute risk is compared to a decision threshold BCSO:0130. The error from ignoring it is acting on well-ranked but wrong absolute risks [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: calibration is changed by recalibrating or retraining a model, or by feedback to a clinician, not by any drug or clinical procedure on a patient.

## 14. Non-biological realization
Confidence calibration of a classifier or a language-model agent (stated confidence versus accuracy, measured by ECE and reliability diagrams); temperature scaling as a post-hoc fix. Mapping kind: functional; TM1, since the formal definition is identical across domains. [authoring judgment]

## 15. Mathematical representation
Perfect (strong) calibration: P(Y = 1 | p̂(X) = p) = p for all p [S5, high]. Weak calibration by logistic recalibration logit P(Y = 1) = a + b·logit p̂: ideal a = 0, b = 1 [S1, high]. O/E = Σyᵢ / Σp̂ᵢ. Brier = (1/n)Σ(p̂ᵢ − yᵢ)². ECE = Σ_m (|B_m|/n)·|acc(B_m) − conf(B_m)| over confidence bins B_m [S4, moderate].

## 16. Parameters and ranges
- ideal calibration slope | b | 1 | dimensionless | [S1, high]
- ideal calibration intercept | a | 0 | logit units | [S1, high]
- ideal observed/expected ratio | OE | 1 | dimensionless | [S1, high]
- minimum events for a calibration curve in validation | n_events_cal | at least 100, preferably 200 | events | [S1, high]
- physician diagnostic accuracy, easier vs harder vignettes | acc_easy_hard | about 0.55 vs about 0.06 | proportion | [S3, moderate]

## 17. Computational realization
A `Calibration` record attached to a model version and population, recomputed by RT11 (monitor) on rolling windows of matured outcomes. RT05 (semantic validator) refuses to pass an absolute probability to a threshold rule when the model's calibration in the current population is unknown or outside tolerance; RT07 (reasoning engine) may apply a declared recalibration map. Agent confidence statements are logged so the same calibration can be computed for human and AI reasoners. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0378 in its source basis; calibration status is an input to evidence sufficiency only through profile rules.

## 19. Executable check
`validate_calibration(c)` requires bearer version, population, period, event count, slope and intercept with intervals. It refuses a calibration claim based on fewer events than the profile minimum, refuses a calibration claim for a score that is not a probability, and refuses a single-prediction "calibration" check.

## 20. Falsifier
If, in a large validation sample of the stated population, the smoothed observed event rate departed from the predicted probability beyond its confidence band while the record states calibration within tolerance, the record would be wrong.

## 21. Competency questions
- Do this model's 20-percent predictions come true about 20 percent of the time here?
- Is miscalibration in the intercept (base rate) or the slope (overfitting)?
- Is this reasoner over- or underconfident, and by how much?

## 22. Axiom bindings
- A12 Uncertainty explicitness: calibration is what makes a stated uncertainty trustworthy.
- A39 Model-error allowance: miscalibration is a representable model inadequacy.
- A45 Reference contextuality: calibration refers to a population and period.
- A53 Scale binding: calibration is a population-scale property, not a property of one prediction.

## 23. Source register
- S1: Van Calster B, McLernon DJ, van Smeden M, Wynants L and Steyerberg EW, 2019, Calibration: the Achilles heel of predictive analytics, BMC Medicine 17:230.
- S2: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S3: Meyer AND, Payne VL, Meeks DW, Rao R and Singh H, 2013, Physicians' diagnostic accuracy, confidence, and resource requests: a vignette study, JAMA Internal Medicine 173(21):1952 to 1958; accuracy figures to confirm.
- S4: Guo C, Pleiss G, Sun Y and Weinberger KQ, 2017, On calibration of modern neural networks, Proceedings of the 34th International Conference on Machine Learning, PMLR 70:1321 to 1330.
- S5: Van Calster B et al., 2016, A calibration hierarchy for risk models was defined: from utopia to empirical data, Journal of Clinical Epidemiology 74:167 to 176.
- S6: Davis SE et al., 2017, Calibration drift in regression and machine learning models for acute kidney injury, Journal of the American Medical Informatics Association 24(6):1052 to 1061.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0815 is a quality of a model's predictions, but the definition extends calibration to a "reasoning agent", whose confidence statements are not model predictions in the parent's sense. Either Predictive performance should say "model or agent", or calibration's parent should be Quality. Discrimination BCSO:0390 is Tier 2 and is the main contrast class (wanted link: BCSOR:117 sibling reference, Tier 2). There is no relation "distinct from", so the separation from BCSO:0248 Calibration state is text-only. The Wong et al. paper's statement on calibration is cited from memory of the paper's scope (score not a probability); to confirm.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
