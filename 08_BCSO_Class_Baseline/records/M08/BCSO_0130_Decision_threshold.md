---
id: BCSO:0130
label: Decision threshold
module: M08
parent: Information content entity
constraints: A38, A43, A51, A52
predicates: P018
links:
  - BCSOR:001 BCSO:0273 | part of: the threshold is a component of a decision rule
  - BCSOR:040 BCSO:0267 | justified by: the threshold is derived from declared utilities of benefit and harm
  - BCSOR:018 BCSO:0272 | constrained by: the declared risk tolerance of the decision authority
  - BCSOR:053 BCSO:0174 | authorized by: the authority that sets or approves the threshold
  - BCSOR:059 BCSO:0179 | governed by: the policy or guideline that publishes it
  - BCSOR:079 BCSO:0242 | has unit: the unit of the quantity the threshold is set on
---
# BCSO:0130 Decision threshold

## 1. Identity
ID BCSO:0130, label Decision threshold, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "A value or criterion at which the preferred decision changes under stated utilities, risks, or policies."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a cut point or criterion within a decision rule. It is a property of the decision problem, not of the patient. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a value or criterion on a declared quantity, with the decisions on each side and the basis: "activate the massive transfusion protocol at ABC score 2 or more"; "treat for intra-abdominal haemorrhage when its probability exceeds the treatment threshold p_t = H / (H + B)"; "transfuse red cells at haemoglobin below 70 g/L in a stable, non-bleeding ICU patient".
- Decision rule BCSO:0273: the whole mapping from state to action. A threshold is one component.
- Reference interval BCSO:0247: a description of a reference population's values. A threshold is where the decision changes; an abnormal value need not cross a decision threshold.
- Escalation criterion BCSO:0154 and Stopping rule BCSO:0153: specific threshold-like criteria for escalation and stopping.
- Risk tolerance BCSO:0272: the authority's acceptable risk, an input to setting a threshold.
- Tipping point BCSO:0285: a threshold in system dynamics, not in a decision.

## 4. Necessary conditions
- A declared quantity or criterion on which the threshold sits.
- At least two decision options whose preference switches at it. Remove the switch and the value is only a descriptor.
- A stated basis: utilities, risks or policy (A51).

## 5. Required attributes
- `quantity` with unit or scale, `value` or criterion, `direction` (above | below | at), `options` (action on each side), `basis` (utility analysis | policy | guideline), `utilities_ref` or `policy_ref`, `authority_ref`, `population`, `version`, `margin` or hysteresis where needed.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- part of (BCSOR:001) BCSO:0273 Decision rule.
- justified by (BCSOR:040) BCSO:0267 Utility.
- constrained by (BCSOR:018) BCSO:0272 Risk tolerance.
- authorized by (BCSOR:053) BCSO:0174 Authority.
- governed by (BCSOR:059) BCSO:0179 Policy.
- has unit (BCSOR:079) BCSO:0242 Unit of measure (A43).
- Incoming: Differential set BCSO:0115 and Diagnostic question BCSO:0118 are constrained by it.

## 7. Domain profile bindings
Not warranted: decision thresholds live in guidelines and decision rules; record standards carry the measured quantity, not a coded threshold object with its basis.

## 8. Physiological exemplar
In bleeding trauma, several thresholds operate at once. European guidance recommends a target systolic pressure of 80 to 90 mmHg until major bleeding is controlled in patients without traumatic brain injury, and a haemoglobin target of 70 to 90 g/L during resuscitation [S1, high]. The ABC score threshold of 2 or more was proposed for massive transfusion activation [S2, moderate]. A haemoglobin threshold alone is a poor transfusion trigger in active haemorrhage, because early haemoglobin is near normal before haemodilution [S3, high].

## 9. Failure and pathophysiology
Thresholds fail when applied outside the decision problem they were derived for (a stable-ICU haemoglobin trigger applied to active bleeding), when units differ (g/dL versus g/L), when the threshold is crossed by a single noisy value, and when the utilities behind it are not stated, so nobody can tell whether they fit this patient [S4, high]. [authoring judgment] A heart-rate threshold for "compensation easing" will cross in the wrong direction at phase II, near 30 percent loss, when heart rate falls as the patient decompensates [S5, moderate].

## 10. Observables and measurement
The threshold is declared, not measured; it is applied to measured quantities with their units and uncertainty: systolic pressure (mmHg), haemoglobin (g/L), probability (0 to 1), score points [S1, high].

## 11. Temporal behaviour
Thresholds can be time-dependent, for example a permissive-hypotension target that applies only until bleeding is controlled [S1, high]. Repeated crossings of a noisy signal call for persistence or hysteresis rules so the decision does not oscillate. [authoring judgment]

## 12. Clinical reasoning use
Question: at what point does the preferred action change, and why there? The error from ignoring the class is acting on any abnormal value or, conversely, failing to act when probability has crossed the treatment threshold because certainty has not been reached [S4, high].

## 13. Intervention and pharmacological evidence
In stable critically ill patients, a restrictive red-cell transfusion threshold (haemoglobin 70 g/L) was at least as effective as a liberal one (100 g/L) in a randomized trial [Evidence: RCT] [S6, high]. Permissive hypotension with a systolic target of 80 to 90 mmHg until bleeding is controlled is guideline practice in trauma without brain injury [Evidence: guideline] [S1, high].

## 14. Non-biological realization
An alerting threshold in a monitoring system ("page the on-call engineer when the 5-minute error rate exceeds 2 percent for 3 consecutive minutes"), set by a service-level objective and on-call policy. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For treat versus no-treat, the treatment threshold is p_t = H / (H + B), where B is the net benefit of treating a patient with the disease and H the net harm of treating one without it; treat if P(disease | E) > p_t [S4, high]. Generally, θ* = the value of x at which E[U(a_1) | x] = E[U(a_2) | x]. [authoring judgment]

## 16. Parameters and ranges
- systolic pressure target until bleeding control, no brain injury | SBP_target | 80 to 90 | mmHg | [S1, high]
- haemoglobin target during trauma resuscitation | Hb_target | 70 to 90 | g/L | [S1, high]
- restrictive transfusion threshold, stable ICU patients | Hb_restrictive | 70 | g/L | [S6, high]
- ABC score activation threshold | ABC_thr | 2 or more | points | [S2, moderate]
- treatment threshold probability | p_t | H / (H + B), between 0 and 1 | dimensionless | [S4, high]

## 17. Computational realization
A `DecisionThreshold` object inside a decision rule, with quantity, unit, value, options, basis, authority and version. RT05 (semantic validator) compares measured quantities with it only on compatible units (A43) and applies persistence rules; RT09 (assurance kernel) uses it in admissibility checks and in P018 MechanismMatched; RT06 records which threshold version was used. [authoring judgment]

## 18. Predicate roles
- P018 MechanismMatched(intervention, hypothesis, Profile): requires that the mechanism hypothesis's evidence and action threshold satisfy the profile. The decision threshold is that action threshold. P018's release source names BCSO:0133 and BCSO:0114, not this class; the binding records the input role.

## 19. Executable check
`validate_threshold(θ)` requires a quantity with unit, a value or criterion, options on each side, a basis and an authority. It refuses comparison with a measurement in an incompatible unit without a validated conversion (A43), refuses a threshold with no stated basis (A51), and refuses use outside its declared population (for example, a stable-ICU haemoglobin trigger applied to active haemorrhage).

## 20. Falsifier
If decisions made with the declared threshold produced no better expected outcomes (net benefit at that threshold) than treating all or treating none in the declared population, the threshold would be misplaced or the utilities behind it wrong.

## 21. Competency questions
- At what value does the preferred action change, and what are the options on each side?
- Which utilities, risks or policy put the threshold there, and who authorized it?
- Does the threshold apply to this patient and these units?

## 22. Axiom bindings
- A38 Goal plurality: where objectives conflict (perfusion versus rebleeding), the threshold reflects declared priorities.
- A43 Unit compatibility: thresholds compare only compatible quantities and units.
- A51 Decision objective explicitness: the objective, benefits, harms and authority behind the threshold are named.
- A52 Value plurality: a utility-based threshold is not treated as value-neutral without an explicit aggregation rule and authority.

## 23. Source register
- S1: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S2: Nunez TC, Voskresensky IV, Dossett LA, Shinall R, Dutton WD and Cotton BA, 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)?, Journal of Trauma 66(2):346 to 352, doi:10.1097/TA.0b013e3181961c35; verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock chapter (chapter numbers and pages not verified); verified 2026-12-18.
- S4: Pauker SG and Kassirer JP, 1980, The threshold approach to clinical decision making, New England Journal of Medicine 302(20):1109 to 1117.
- S5: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S6: Hébert PC et al., 1999, A multicenter, randomized, controlled clinical trial of transfusion requirements in critical care, New England Journal of Medicine 340(6):409 to 417.

## 24. Known gaps and limitations
P018 refers to an "action threshold" that is not a frozen class; this record identifies it with Decision threshold BCSO:0130 by authoring judgment. The release relation set has no "applies to" relation between a threshold and the measured quantity, so the quantity is an attribute; BCSOR:079 has unit captures only its unit.
Source check 2026-12-18: S2 (Nunez 2009) page range corrected from 346 to 350 to 346 to 352 and DOI added; the cited ABC score content matched the abstract.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
