---
id: BCSO:0192
label: Care goal
module: M12
parent: System state specification
constraints: A04, A38, A46, A52
predicates: none
links:
  - BCSOR:064 BCSO:0018 | maps to: a care goal is a target state specified for a patient in a care context
  - BCSOR:040 BCSO:0271 | justified by: patient-centred goals rest on the patient's declared preferences
  - BCSOR:018 BCSO:0020 | constrained by: a goal must lie within the patient's viability envelope
  - BCSOR:070 BCSO:0232 | persists for: a goal is evaluated over a declared outcome horizon
---
# BCSO:0192 Care goal

## 1. Identity
ID BCSO:0192, label Care goal, module M12 Healthcare Lifecycle, RC-3.0 parent System state specification.
RC-3.0 definition: "Desired patient-centered or clinical state/outcome that guides planning and evaluation."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact specifying a desired state or outcome. The RC-3.0 parent "System state specification" is the same label Target state BCSO:0018 carries, though it is still not itself a registry class; the nearest registry classes are Target state BCSO:0018 and Outcome specification BCSO:0024. [authoring judgment]

## 3. Scope and distinctions
An instance needs a desired state or outcome, an owner (patient, clinician, or both), and a role in planning or evaluation. "Systolic pressure 80 to 90 mmHg until haemorrhage is controlled" (clinical) and "walk to the bathroom unaided by discharge" (patient-centred) are both care goals.
- Target state BCSO:0018 and Target range BCSO:0019: system-level targets for variables; a care goal can be a qualitative, patient-defined outcome.
- Outcome specification BCSO:0024: a general specification of outcome criteria; a care goal adds patient ownership and a guiding role in a plan.
- Objective BCSO:0266: a decision-theoretic objective function; care goals may conflict and need explicit priority (A38).
- Recovery criterion BCSO:0165: a goal-like criterion for declaring recovery, which also needs persistence.

## 4. Necessary conditions
- A described desired state or outcome, evaluable in principle.
- A subject (the patient) and a declared owner or agreement.
- Use in planning or evaluation; a wish not used to guide care is not a care goal.

## 5. Required attributes
- `patient_ref`, `description`, `target` (measure, detail, due date), `priority`, `lifecycle_status`, `achievement_status`, `expressed_by`, `addresses[]` (conditions), `horizon`, `outcome_assessments[]`.

## 6. Connections
- is_a System state specification (release parent, outside the registry; the same parent as Target state BCSO:0018).
- maps to (BCSOR:064) BCSO:0018 Target state: the clinical goal "SBP 80 to 90 mmHg" is a target state for a regulated variable.
- justified by (BCSOR:040) BCSO:0271 Preference: patient-centred goals, and limits such as declining transfusion, rest on preference.
- constrained by (BCSOR:018) BCSO:0020 Viability envelope: permissive hypotension is bounded by cerebral and coronary perfusion; it is not used with severe brain injury.
- persists for (BCSOR:070) BCSO:0232 Outcome horizon: "until haemorrhage control" or "by discharge".
- Incoming: Care episode BCSO:0185 has target; Care plan BCSO:0193 has part.

## 7. Domain profile bindings
HL7 FHIR R4 Goal is the clean match, with lifecycleStatus, achievementStatus, target.measure, target.detail and target.due, and expressedBy [S1, high].

## 8. Physiological exemplar
In bleeding trauma patients without brain injury, the European guideline recommends a target systolic pressure of 80 to 90 mmHg (mean 50 to 60 mmHg) until major bleeding is controlled, and a mean arterial pressure of at least 80 mmHg with severe traumatic brain injury [S2, high]. Later goals in the same episode shift from pressure to haemoglobin, function and the patient's own priorities. [authoring judgment]

## 9. Failure and pathophysiology
Goals fail when they target a proxy that can be met while the patient worsens (normal pressure under vasopressors with ongoing haemorrhage), when they conflict without declared priority (A38), or when patient preferences are replaced by clinician defaults (A52). [authoring judgment]

## 10. Observables and measurement
Achievement is assessed by an outcome assessment against the target: blood pressure in mmHg, haemoglobin in g/L, distance walked, a patient-reported score [S1, high]. A met goal is one criterion met, not global recovery (A46). [authoring judgment]

## 11. Temporal behaviour
Goals carry due dates or horizons and move through proposed, active, achieved, cancelled. Resuscitation goals are minutes to hours; rehabilitation goals weeks to months [S1, high].

## 12. Clinical reasoning use
Question: what are we trying to achieve, for whom, and by when? Ignoring the class lets aggressive fluid resuscitation chase a normal pressure that worsens bleeding, against the declared goal. [authoring judgment]

## 13. Intervention and pharmacological evidence
Restrictive volume replacement to reach the lower pressure target until haemorrhage control is guideline-recommended [Evidence: guideline] [S2, high]. Hypotensive resuscitation trials in penetrating torso trauma support the approach, though evidence in blunt trauma is weaker [Evidence: RCT] [S3, moderate].

## 14. Non-biological realization
A service-level objective in a computing system ("99.9 percent availability per month") that guides capacity planning and is assessed at the end of the window. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
G = ⟨patient, measure m, target set T_m, due τ, priority π, owner⟩; achieved(G, t) = [m(t) ∈ T_m] ∧ t ≤ τ; for multiple goals, a declared partial order over π rather than a single scalar (A38).

## 16. Parameters and ranges
- target systolic pressure until bleeding control, no severe brain injury | SBP_goal | 80 to 90 | mmHg | [S2, high]
- target mean arterial pressure with severe traumatic brain injury | MAP_TBI | 80 or above | mmHg | [S2, high]

## 17. Computational realization
A goal object in RT06 (event-sourced state store) referenced by the care plan; RT08 (planner) ranks actions against active goals with their declared priorities; RT05 (semantic validator) evaluates achievement through outcome assessments, refusing to infer global recovery from one achieved goal; RT11 (monitor) watches due dates. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Care goal; goals supply profile targets for FunctionWithinTarget in P002 and RecoveryCriteriaMet in P009, but the class is not itself an argument.

## 19. Executable check
`goal_valid(g)` refuses a goal with no evaluable target or horizon, refuses two conflicting active goals with no declared priority, and refuses to mark recovery from one goal's achievement.

## 20. Falsifier
If pressure-targeted goals of 80 to 90 mmHg systolic before haemorrhage control produced worse survival than normotensive goals in a well-powered trial, the clinical goal used as exemplar here would be wrong.

## 21. Competency questions
- Which goals are active now, and which has priority when they conflict?
- Was this goal achieved by its due date, and by which assessment?

## 22. Axiom bindings
- A04 Targeted regulation: a regulated variable in a clinical goal references its target range.
- A38 Goal plurality: conflicting goals need declared priority or authority.
- A46 Outcome realization distinction: goal specification, realized outcome and assessment are distinct.
- A52 Value plurality: patient and clinician values are not merged into one score without a stated rule.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (4.0.1), 2019, Goal resource definition.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: Bickell WH et al., 1994, Immediate versus delayed fluid resuscitation for hypotensive patients with penetrating torso injuries, New England Journal of Medicine 331(17):1105 to 1109.

## 24. Known gaps and limitations
RC-3.0 C028 replaced "Target state specification" with "System state specification", so Care goal and Target state BCSO:0018 now share one parent label; that label is still not a registry class, so is_a continues to leave BCSO at this point. The release definition does not say who owns a goal when patient and clinician disagree.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
