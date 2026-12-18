---
id: BCSO:0260
label: Counterfactual outcome
module: M16
parent: Information content entity
constraints: A12, A14, A46
predicates: none
links:
  - BCSOR:001 BCSO:0259 | part of: a counterfactual outcome is the outcome component of a counterfactual state under the same alternative
  - BCSOR:007 BCSO:0253 | a counterfactual outcome is a value of the declared outcome variable under a specified exposure
  - BCSOR:018 BCSO:0117 | a counterfactual outcome is defined only within a declared causal framework
  - BCSOR:069 BCSO:0232 | ends at: a counterfactual outcome is evaluated at the outcome horizon of the question
---
# BCSO:0260 Counterfactual outcome

## 1. Identity
ID BCSO:0260, label Counterfactual outcome, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A modeled outcome under a specified alternative exposure or intervention, defined within a declared causal framework."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: the potential value Y^a of an outcome variable for a unit or population under exposure level a. For each unit, at most one potential outcome is ever observed; the others are counterfactual [S1, high]. Parent Information content entity fits.

## 3. Scope and distinctions
An instance is "death within 24 hours for this patient had they received 1:1:1 transfusion", or its population analogue, the 24-hour mortality risk had everyone received 1:1:1.
- Outcome variable BCSO:0253: the variable; a counterfactual outcome is one of its potential values.
- Outcome realization BCSO:0233: what actually happened. Under the consistency assumption, the realized outcome equals the counterfactual outcome for the exposure actually received [S1, high].
- Counterfactual state BCSO:0259: the whole modelled state; the outcome is one component.
- Causal effect BCSO:0261: a contrast of two or more counterfactual outcomes.
- Prognosis BCSO:0128: a prediction under the actual course, not under a specified alternative.

## 4. Necessary conditions
- A declared outcome variable and horizon.
- A specified exposure level or intervention.
- A declared causal framework (potential outcomes or SCM) in which it is defined (A14).

## 5. Required attributes
- `outcome_ref` (BCSO:0253), `exposure_level`, `unit_or_population`, `horizon`, `framework` (potential outcomes, SCM, g-formula), `value` or distribution, `uncertainty`, `observed: true|false` (true only for the factual arm under consistency).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- part of (BCSOR:001) BCSO:0259 Counterfactual state: the outcome component of the modelled state.
- has state variable (BCSOR:007) BCSO:0253 Outcome variable: the variable whose value it is.
- constrained by (BCSOR:018) BCSO:0117 Causal model: the framework that defines it.
- ends at (BCSOR:069) BCSO:0232 Outcome horizon: evaluated at 24 hours, 28 days, 6 months.
- Incoming: Causal effect BCSO:0261 has it as part.

## 7. Domain profile bindings
Not warranted: counterfactual outcomes are model-defined potential values, and no clinical terminology codes outcomes under hypothetical exposures.

## 8. Physiological exemplar
In PROPPR, each patient had a potential 24-hour survival status under 1:1:1 and another under 1:1:2; randomization made the observed group mortality an unbiased estimate of each population-level counterfactual risk [S2, high]. The individual patient's outcome under the arm not received is never observed. [S1, high]

## 9. Failure and pathophysiology
Reasoning fails when an individual counterfactual is asserted as known ("he would have survived with plasma") from a population effect, when consistency is violated because "treatment" bundles different versions, and when interference (one patient's transfusion depleting stock for another) makes a unit's outcome depend on others' exposures [S1, high].

## 10. Observables and measurement
Not warranted: counterfactual outcomes are unobserved except the factual one, which is measured as an outcome realization; the class itself has no measurement procedure.

## 11. Temporal behaviour
Counterfactual outcomes are indexed to the horizon; for time-to-event outcomes, the counterfactual survival curve S^a(t) gives a value at every time [S1, high].

## 12. Clinical reasoning use
Question: what would happen to this patient, or to patients like this, under the other option? Ignoring the class leads to comparing treated and untreated patients' observed outcomes as if they were each other's counterfactuals. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a counterfactual outcome is the object that intervention evidence estimates, and evidence statements belong to Causal effect estimate BCSO:0262.

## 14. Non-biological realization
In an online experiment, a user's sessions under the new interface and under the old one are two potential outcomes, only one observed per user [S3, high]. Mapping kind: identity/reuse.

## 15. Mathematical representation
Y_i^a, the potential outcome of unit i under A = a; under consistency, Y_i = Y_i^{A_i}. The population counterfactual mean is E[Y^a]; in an SCM, Y^a is the solution for Y in the submodel M_a [S1, high] [S4, high].

## 16. Parameters and ranges
Not warranted: counterfactual outcome values belong to specific studies and units, and the class has no numeric parameter of its own.

## 17. Computational realization
A `CounterfactualOutcome` object `{outcome_ref, exposure_level, unit_or_population, horizon, framework, value, uncertainty, observed}`. RT05 refuses to set `observed = true` except for the exposure actually received with the consistency assumption declared; refuses individual-level counterfactual values presented without an individual-level model. RT07 combines counterfactual outcomes into effects. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0260 or takes counterfactual outcomes as arguments; they enter decision logic only through causal effects and estimates. [authoring judgment]

## 19. Executable check
`validate_cf_outcome(y)` refuses a counterfactual outcome with no exposure level, no horizon or no framework; refuses an individual counterfactual value derived only from a population average; returns UNKNOWN for an unobserved arm rather than imputing the factual value (A12).

## 20. Falsifier
If, for units in which both arms can be observed sequentially without carry-over (a crossover design), observed outcomes consistently disagreed with the model's counterfactual outcomes beyond their uncertainty, the framework or model generating them would be refuted for that use.

## 21. Competency questions
- Under which exposure, horizon and framework is this outcome defined?
- Is this the factual outcome (observed under consistency) or an unobserved potential outcome?
- Is an individual-level counterfactual being inferred from a population effect?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unobserved potential outcomes are UNKNOWN or modelled with uncertainty, never filled with the factual value.
- A14 Causal-claim burden: a counterfactual outcome exists only within a declared causal framework.
- A46 Outcome realization distinction: the potential outcome, the realized outcome and its assessment are distinct objects.

## 23. Source register
- S1: Hernán MA and Robins JM, 2020, Causal Inference: What If, Boca Raton: Chapman and Hall/CRC (citation form recommended by the authors; book available online), chapters 1, 3 and 17; page not verified. Verified 2026-12-18.
- S2: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5), 471 to 482.
- S3: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press; chapter/page not verified. Verified 2026-12-18.
- S4: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, chapter 7 (starts p. 201). Verified 2026-12-18.

## 24. Known gaps and limitations
BCSOR:007 has state variable is used to tie a counterfactual outcome to its variable; a "value of" relation would be more exact. The RC-2.2 core, carried into RC-3.0 has no class for the consistency or no-interference assumptions specifically; they fall under Identification assumption BCSO:0263.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
