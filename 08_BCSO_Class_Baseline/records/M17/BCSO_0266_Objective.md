---
id: BCSO:0266
label: Objective
module: M17
parent: Information content entity
constraints: A01, A32, A38, A51
predicates: none
links:
  - BCSOR:008 BCSO:0018 | has target: an objective that names a state points to a declared target state
  - BCSOR:018 BCSO:0181 | constrained by: an objective is pursued only inside safety invariants
  - BCSOR:059 BCSO:0179 | governed by: which objectives a decision process may pursue is set by policy
  - BCSOR:053 BCSO:0174 | authorized by: declaring or reprioritizing an objective needs a named authority
  - BCSOR:069 BCSO:0232 | ends at: an objective is judged at a declared outcome horizon
---
# BCSO:0266 Objective

## 1. Identity
ID BCSO:0266, label Objective, module M17 Decision, Objective & Value Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A declared state, function, performance criterion, or safety property to be pursued or preserved by a decision process; a value held by a stakeholder for choosing among options is a Preference."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a declaration about what a decision process is for. It is not the state it names and it is not the decision process that pursues it. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names what is to be pursued or preserved (a state, function, performance criterion or safety property), the decision process it binds, and who declared it. "Maintain tissue oxygen delivery until haemorrhage control" is one, and so is "give no component the patient has refused", which the decision process must preserve; the refusal itself is held by the patient and is a Preference BCSO:0271.
- Target state BCSO:0018 and Target range BCSO:0019: the region a regulated variable should occupy. An objective may point at one (link above), but an objective can also be a safety property with no state-space region.
- Care goal BCSO:0192: a clinical, patient-level target state specification. A care goal is a clinical objective; Objective is the domain-neutral class that also covers machine and governance objectives.
- Outcome specification BCSO:0024: how success will be measured. The objective says what is wanted; the outcome specification says what counts as having got it.
- Utility BCSO:0267: a numerical or ordered representation of preference over outcomes. An objective need not be scalarized; turning several objectives into one utility needs an explicit aggregation rule (A38, A52).
- Preference BCSO:0271: a stakeholder's ordering among outcomes, interventions or trade-offs. A value held for choosing among options is a preference, not an objective; a preference can be the reason an objective was declared, and it can remove actions from the set, but it is not itself what the decision process is to achieve.
- Safety invariant BCSO:0181: a hard requirement that must hold. A safety property may be declared as an objective to preserve, but an invariant is not traded against other objectives (A32).

## 4. Necessary conditions
- A named thing to pursue or preserve (state, function, performance criterion or safety property). A value held by a stakeholder is a Preference BCSO:0271, not an objective.
- A decision process that it binds. Without one, the declaration is a description, not an objective.
- A declaring source (agent, role, policy or profile). Remove it and there is no way to resolve conflicts between objectives (A38).

## 5. Required attributes
- `object_ref` (state, function, performance criterion or safety property), `kind` (pursue or preserve), `decision_process_ref`, `declared_by`, `priority` or trade-off rule relative to other active objectives (A38), `horizon` (BCSO:0232), `context_ref` (A01), `time` of declaration.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has target (BCSOR:008) BCSO:0018 Target state: "adequate perfusion" points to a target state such as lactate clearing and urine output above 0.5 mL/kg/h.
- constrained by (BCSOR:018) BCSO:0181 Safety invariant: "restore pressure" may not be pursued by transfusing incompatible blood.
- governed by (BCSOR:059) BCSO:0179 Policy: the hospital major-haemorrhage policy states which objectives the trauma team pursues first.
- authorized by (BCSOR:053) BCSO:0174 Authority: the trauma team leader may reorder objectives, for example from full resuscitation to palliation.
- ends at (BCSOR:069) BCSO:0232 Outcome horizon: haemorrhage control is judged within hours; survival at 24 hours and 30 days.
- Incoming: System context BCSO:0011 and Outcome specification BCSO:0024 link here with has objective (BCSOR:088); Decision rule BCSO:0273 and Decision policy BCSO:0274 do the same.

## 7. Domain profile bindings
Not warranted: Objective is a domain-neutral declaration, and clinical patient-level goals are bound under Care goal BCSO:0192 instead.

## 8. Physiological exemplar
Damage-control resuscitation in haemorrhagic shock pursues several objectives at once: stop the bleeding, keep oxygen delivery above the critical level, limit dilutional coagulopathy, and avoid hypothermia and acidosis [S1, high] [S2, high]. Two of them conflict: in trauma without brain injury, a systolic target of 80 to 90 mmHg is accepted until bleeding is controlled, trading perfusion pressure against rebleeding, while in severe traumatic brain injury a mean arterial pressure of at least 80 mmHg is preferred, putting cerebral perfusion first [S2, high].

## 9. Failure and pathophysiology
Reasoning fails when one objective is pursued as if it were the only one: driving systolic pressure to normal with crystalloid restores the headline number while diluting clotting factors and worsening bleeding [S2, high]. It also fails when an observable proxy replaces the objective; a normal blood pressure in class II haemorrhage does not mean adequate oxygen delivery [S1, high]. A third failure is an unstated objective: if survival with function and survival at any cost are not distinguished, the team cannot say when to stop. [authoring judgment]

## 10. Observables and measurement
Not directly observable. Whether an objective is met is read from its outcome specification and the observables that specification names (pressure in mmHg, lactate in mmol/L, urine output in mL/kg/h). The objective itself is checked for presence, declared source, priority and horizon in the record. [authoring judgment]

## 11. Temporal behaviour
Objectives change with phase: in haemorrhage the order moves from haemorrhage control and perfusion in the first hour, to correction of coagulopathy and organ support in intensive care, to rehabilitation [S2, high]. An objective can be withdrawn by an authorized decision, for example a move to comfort care. [authoring judgment]

## 12. Clinical reasoning use
Question: what is this decision trying to achieve, and what wins when two aims conflict? Ignoring the class leads to optimizing whatever is easiest to measure, and to recommendations that cannot be audited because no one can say what they were for (A51). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an objective is a declaration that no drug or procedure acts on; the interventions belong to the objectives' target states.

## 14. Non-biological realization
A service-level objective (for example 99.9 percent of requests answered within 300 ms) or the objective function of an optimization solver. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A tuple O = (x, k, D, s, π, H): x the object (a predicate or region over states, a function, a criterion or a safety property), k ∈ {pursue, preserve}, D the decision process, s the declaring source, π a priority or trade-off relation over the active set {O_1, …, O_n}, and H the horizon. Several objectives form a vector objective; a scalar objective exists only when an aggregation rule is declared [S3, high].

## 16. Parameters and ranges
- permissive hypotension systolic target, trauma without brain injury | SBP_target | 80 to 90 | mmHg | [S2, high]
- mean arterial pressure target, severe traumatic brain injury | MAP_target | at least 80 | mmHg | [S2, high]

## 17. Computational realization
An `Objective` record with the fields above, held in the active decision context. RT05 reads objectives when it evaluates whether a recommendation serves them; RT09 checks that no objective is pursued through an action that violates a safety invariant (A32); RT12 records which objectives were active for each decision. When two active objectives conflict and no priority or trade-off is declared, the runtime refuses to scalarize them and escalates for an authority decision (A38). [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names this class in its source basis or takes objectives directly as an argument.

## 19. Executable check
`validate_objective(o, context)` confirms a named object, a decision process, a declaring source and a horizon. It refuses an objective with no declaring source, refuses a set of conflicting objectives with no declared priority or trade-off (A38), and refuses an objective whose stated means violates an active safety invariant (A32).

## 20. Falsifier
If decision records in a governed setting could be fully reconstructed and audited (A26) without any declared objective, and conflicts between aims were resolved consistently without one, the class would add nothing to the model.

## 21. Competency questions
- Which objectives were active for this decision, who declared them, and in what order of priority?
- Which objective did the chosen action serve, and which did it trade off?
- Was any objective pursued in a way that broke a safety invariant?

## 22. Axiom bindings
- A01 Contextualized identity: an objective is declared within a system context with a purpose and horizon.
- A32 Safety priority: safety invariants dominate any performance objective.
- A38 Goal plurality: conflicting objectives need declared priorities, trade-offs or an authority.
- A51 Decision objective explicitness: a recommendation must name its objective.

## 23. Source register
- S1: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter (chapter/page not verified); verified 2026-12-18.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: Keeney RL and Raiffa H, 1976, Decisions with Multiple Objectives: Preferences and Value Tradeoffs, Wiley, New York; reissued by Cambridge University Press, 1993, doi:10.1017/CBO9781139174084 (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C077 removed "value" from the definition and points a value held by a stakeholder for choosing among options to Preference BCSO:0271, so the overlap with Preference and Utility BCSO:0267 is settled in the release rather than left to profiles. There is no relation for "objective conflicts with objective" (BCSOR:033 is epistemic), so conflicts are recorded in the priority attribute rather than as links. The boundary with Care goal BCSO:0192, whose parent is Target state specification, depends on that record.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
