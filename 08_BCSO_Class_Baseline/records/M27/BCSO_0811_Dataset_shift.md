---
id: BCSO:0811
label: Dataset shift
module: M27
parent: Process
constraints: A02, A31, A39, A50, A56
predicates: P016
links:
  - BCSOR:002 BCSO:0112 | process of: shift is a change in the data-generating process between development and deployment
  - BCSOR:107 BCSO:0264 | violates: shift breaks the assumption that a model fitted in one setting transports to another
  - BCSOR:111 BCSO:0670 | inhibits: shift defeats the generalization of a learned model to deployment data
  - BCSOR:026 BCSO:0215 | mediated by: concept and label shift can arise through semantic drift in outcome or code definitions
---
# BCSO:0811 Dataset shift

## 1. Identity
ID BCSO:0811, label Dataset shift, module M27 Knowledge Generation & Learning Systems, release parent Process (RC-3.0 draft, Tier 1).
Definition: "A process in which the joint distribution of inputs and outcomes differs between development and deployment data, including covariate, label and concept shift."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process: a change over time or across settings in the data-generating process, observed as a difference between two distributions. Parent Process fits; the difference itself (a divergence measure) is a quality of a dataset pair. [authoring judgment]

## 3. Scope and distinctions
Kinds, writing P(X, Y) = P(Y | X)P(X) = P(X | Y)P(Y) [S1, high]:
- Covariate shift: P(X) changes, P(Y | X) stable (an older, sicker deployment population).
- Label (prior probability) shift: P(Y) changes, P(X | Y) stable (sepsis prevalence rises in winter).
- Concept shift: P(Y | X) changes (the outcome is redefined, or practice changes what a predictor means).
Distinctions:
- Semantic drift BCSO:0215: change in the meaning of a term or mapping; it is one mechanism of concept shift.
- Regime shift BCSO:0287: an abrupt change of a system's dynamics; may cause dataset shift but is a property of the system, not of data used by a model.
- Bias BCSO:0108 and Selection mechanism BCSO:0258: systematic distortion within one dataset; shift is a difference between datasets, though selection differences are a common cause.
- Generalization (BCSO:0670): the capacity shift tests.

## 4. Necessary conditions
- Two declared data sources (development and deployment, or two periods or sites).
- A difference between their joint distributions of inputs and outcomes, beyond sampling error.
- Remove either source and there is nothing to compare.

## 5. Required attributes
- `source_ref` and `target_ref` (datasets or periods), `kind` (covariate | label | concept | mixed | unknown), `variables_affected`, `detection_method` and statistic, `magnitude`, `onset` (A02), `suspected_cause` (population, practice, measurement, definition, pandemic), `impact_on_performance` (AUROC, calibration change).

## 6. Connections
- is_a Process (release parent, upper level).
- process of (BCSOR:002) BCSO:0112 Data-generating process.
- violates (BCSOR:107) BCSO:0264 Transportability assumption.
- inhibits (BCSOR:111) BCSO:0670 Generalization.
- mediated by (BCSOR:026) BCSO:0215 Semantic drift.
- Incoming: BCSO:0815 Predictive performance and BCSO:0378 Probabilistic calibration are perturbed by it.

## 7. Domain profile bindings
Not warranted: dataset shift is a methodological concept in statistics and machine learning with no terminology code in clinical or technical standards.

## 8. Physiological exemplar
The Epic Sepsis Model's external AUROC of 0.63 against developer-reported 0.76 to 0.83 reflects transport across sites with different populations, documentation and sepsis definitions [S2, high]. During the COVID-19 pandemic, daily sepsis alerts from the same model rose sharply across 24 US hospitals while patient census fell, a shift in case mix and in the meaning of inputs such as fever, respiratory rate and oxygen need [S3, moderate]. Concept shift: the Sepsis-3 redefinition (2016) changed which patients count as septic, so a model labelled under SIRS-based criteria predicts a different target [S4, high]. Finlayson et al. list causes including changes in EHR software, coding systems, population and practice [S5, high]. In haemorrhage, a shock-index screen developed in young blunt-trauma patients meets covariate shift in an older, beta-blocked population, where heart rate no longer rises with volume loss. [authoring judgment]

## 9. Failure and pathophysiology
Shift degrades calibration first (label shift moves the intercept), then discrimination (concept shift changes the ranking) [S6, moderate]. The danger is silence: a deployed model keeps producing confident numbers. Feedback loops cause shift too: a model's alerts change treatment, which changes the outcomes later used to judge it. [authoring judgment]

## 10. Observables and measurement
Input monitoring: per-variable distribution tests (Kolmogorov-Smirnov, chi-squared), population stability index, classifier two-sample tests; label monitoring: outcome prevalence over time; performance monitoring: calibration intercept and slope, AUROC on matured outcomes [S5, high] [S6, moderate]. Missingness and measurement-method changes are checked separately. [authoring judgment]

## 11. Temporal behaviour
Gradual (ageing population, drifting practice), recurring (seasonal infections) or abrupt (pandemic, new assay, EHR migration, coding change). Abrupt shifts may not reverse when the cause ends. [S5, high] [authoring judgment]

## 12. Clinical reasoning use
Question: is the model, rule or threshold still describing the population in front of us? The error from ignoring the class is trusting a model or a reference value after the population, practice or definitions changed, as clinicians are urged to watch for in AI tools [S5, high].

## 13. Intervention and pharmacological evidence
Responses are statistical, not pharmacological: for label shift, recalibrate the intercept to the new prevalence; for covariate shift, importance-weight or retrain on representative data; for concept shift, redevelop with the new outcome definition [Evidence: mechanistic] [S7, moderate] [S8, moderate]. A widely adopted new treatment (for example earlier antibiotics) can itself cause concept shift by changing outcomes for the same predictor values. [authoring judgment]

## 14. Non-biological realization
Distribution shift in deployed AI: a vision model trained on one hospital's scanners, a fraud model after a change in customer behaviour, or a language-model agent facing new tools or user populations. Mapping kind: functional; TM1, since the formal definition is domain-neutral. [authoring judgment]

## 15. Mathematical representation
Shift ⇔ P_dev(X, Y) ≠ P_dep(X, Y). Covariate: P_dev(X) ≠ P_dep(X), P_dev(Y | X) = P_dep(Y | X). Label: P_dev(Y) ≠ P_dep(Y), P_dev(X | Y) = P_dep(X | Y). Concept: P_dev(Y | X) ≠ P_dep(Y | X) [S1, high]. Label-shift correction: logit p′ = logit p + logit π_dep − logit π_dev [S8, moderate]. Covariate-shift weight w(x) = p_dep(x)/p_dev(x) [S7, moderate].

## 16. Parameters and ranges
- Epic Sepsis Model AUROC, developer-reported vs external | dAUC_ESM | 0.76 to 0.83 vs 0.63 | dimensionless | [S2, high]
- population stability index level conventionally read as major shift | PSI_major | above 0.25 | dimensionless | [authoring judgment]
- ideal calibration intercept, absent label shift | a_ideal | 0 | logit units | [S6, moderate]

## 17. Computational realization
A `ShiftAssessment` process run by RT11 (monitor) on rolling windows: input distribution statistics against the model's development profile, outcome prevalence, and calibration on matured outcomes. A detected shift is written to RT06 (event-sourced state store) and flags the model's outputs as out-of-domain for affected cases; RT09 (assurance kernel) applies P016 (abstain or escalate) for consequence-bearing actions until revalidation. RT05 (semantic validator) refuses a code-system or unit change in an input feed without a declared mapping. [authoring judgment]

## 18. Predicate roles
- P016 SafeAbstentionRequired: when shift is detected or the shift status of a model is unknown, the monitoring and mapping-entitlement conditions are insufficient and consequence-bearing actions resting on the model abstain or escalate. P016 does not name BCSO:0811 in its source basis; the binding is by role. [authoring judgment]

## 19. Executable check
`assess_shift(model, window)` compares deployment inputs and outcomes with the development profile and returns NONE, SHIFT(kind, magnitude) or UNKNOWN. It refuses to return NONE when outcomes have not matured or inputs are missing (UNKNOWN instead, A12-style), and refuses to classify a shift as label-only without evidence that P(X | Y) is stable.

## 20. Falsifier
If deployed models' performance stayed within validation tolerance across sites and years despite measured changes in input and outcome distributions, the claimed link between shift and degradation would be wrong for that model class.

## 21. Competency questions
- Has the input, outcome or input-outcome relationship changed since the model was developed?
- Which kind of shift is it, and what correction fits?
- Which outputs should be flagged out-of-domain until revalidation?

## 22. Axiom bindings
- A02 State-time binding: distributions are indexed to periods.
- A31 Boundary-condition obligation: a model's development population is its validity limit.
- A39 Model-error allowance: out-of-distribution conditions are representable.
- A50 Transportability burden: moving across settings requires declared assumptions, which shift violates.
- A56 Regime awareness: abrupt shifts may not reverse when the cause ends.

## 23. Source register
- S1: Moreno-Torres JG, Raeder T, Alaiz-Rodríguez R, Chawla NV and Herrera F, 2012, A unifying view on dataset shift in classification, Pattern Recognition 45(1):521 to 530.
- S2: Wong A, Otles E, Donnelly JP et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S3: Wong A, Cao J, Lyons PG et al., 2021, Quantification of sepsis model alerts in 24 US hospitals before and during the COVID-19 pandemic, JAMA Network Open 4(11):e2135286; figures to confirm.
- S4: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.
- S5: Finlayson SG, Subbaswamy A, Singh K et al., 2021, The clinician and dataset shift in artificial intelligence, New England Journal of Medicine 385(3):283 to 286.
- S6: Davis SE et al., 2017, Calibration drift in regression and machine learning models for acute kidney injury, Journal of the American Medical Informatics Association 24(6):1052 to 1061.
- S7: Shimodaira H, 2000, Improving predictive inference under covariate shift by weighting the log-likelihood function, Journal of Statistical Planning and Inference 90(2):227 to 244.
- S8: Saerens M, Latinne P and Decaestecker C, 2002, Adjusting the outputs of a classifier to new a priori probabilities: a simple procedure, Neural Computation 14(1):21 to 41.

## 24. Known gaps and limitations
Release finding: the definition limits shift to "development and deployment data"; shift between two deployment periods or two validation sites is the same phenomenon and the record includes it. There is no relation from a shift process to the datasets it compares; BCSO:0474 Dataset is reached only through attributes (wanted relation: "compares" or "between"). The PSI threshold is industry convention, not a clinical standard, and is graded as authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
