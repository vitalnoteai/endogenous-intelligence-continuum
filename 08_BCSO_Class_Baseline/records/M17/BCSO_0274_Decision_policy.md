---
id: BCSO:0274
label: Decision policy
module: M17
parent: Information content entity
constraints: A02, A25, A33, A38, A51
predicates: none
links:
  - BCSOR:093 BCSO:0273 | uses decision rule: a policy applies one or more rules at each decision point
  - BCSOR:088 BCSO:0266 | has objective: a policy is optimized or designed for declared objectives over time
  - BCSOR:092 BCSO:0272 | has risk tolerance: a policy embeds a declared tolerance for adverse outcomes
  - BCSOR:091 BCSO:0271 | has preference: a policy is tied to the preferences of the authority it serves
  - BCSOR:007 BCSO:0017 | has state variable: the policy's choices depend on declared state variables
  - BCSOR:059 BCSO:0179 | governed by: a decision policy operates inside governance policy
  - BCSOR:069 BCSO:0231 | ends at: the policy is defined up to a declared decision horizon
---
# BCSO:0274 Decision policy

## 1. Identity
ID BCSO:0274, label Decision policy, module M17 Decision, Objective & Value Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A state- and context-dependent strategy that selects among permitted actions at each of a series of repeated or sequential decisions over time."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a strategy specification, mapping states and contexts to choices across a sequence of decisions. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance declares the state variables it reads, the decision points, the action set, the rules or mapping it uses at each point, its objectives and horizon. A damage-control resuscitation protocol that, every few minutes, chooses the next blood products and pressure target from current pressure, lactate, coagulation tests and bleeding control status is one.
- Decision rule BCSO:0273: one mapping from inputs to one recommendation. A policy uses rules repeatedly and can switch rules as state changes.
- Policy BCSO:0179: a governance artifact that permits, forbids or requires. A decision policy chooses among permitted actions; the governance policy sets which are permitted, forbidden or required. RC-3.0 states this in both definitions, so the shared word no longer leaves the distinction to the records.
- Care plan BCSO:0193: a patient-level plan of intended actions. A care plan can instantiate a decision policy for one patient but is usually a schedule, not a state-dependent strategy.
- Intervention sequence BCSO:0143: a declared ordering of interventions. A sequence is fixed order with dependencies; a policy chooses the next step from the state.
- Controller BCSO:0031: the functional entity that runs a policy in a loop.

## 4. Necessary conditions
- More than one decision over time (repeated or sequential).
- Dependence on state or context. A fixed schedule that ignores state is a sequence, not a policy.
- A declared action set and decision points. The actions selected among are ones a governance policy permits; a strategy that chooses outside them is not a decision policy.

## 5. Required attributes
- `state_variables[]`, `context_ref`, `action_set`, `decision_points` (event- or time-triggered), `rules[]` or `mapping`, `objective_refs[]` with priorities (A38), `risk_tolerance_ref`, `horizon` (BCSO:0231), `reassessment_interval`, `version`, `authorized_by`, `time` index on each decision (A02).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: massive transfusion activation, then ratio-based product release, then laboratory- or viscoelastic-guided correction.
- has objective (BCSOR:088) BCSO:0266 Objective: haemorrhage control, adequate oxygen delivery, limiting coagulopathy.
- has risk tolerance (BCSOR:092) BCSO:0272 Risk tolerance: accept product wastage to avoid delayed transfusion.
- has preference (BCSOR:091) BCSO:0271 Preference: a documented refusal of blood components removes those actions from the set.
- has state variable (BCSOR:007) BCSO:0017 State variable: systolic pressure, lactate, haemoglobin, fibrinogen, temperature, bleeding control status.
- governed by (BCSOR:059) BCSO:0179 Policy: the institutional major haemorrhage policy.
- ends at (BCSOR:069) BCSO:0231 Decision horizon: the resuscitation phase ends at haemorrhage control and stabilization.

## 7. Domain profile bindings
Not warranted: decision policies are encoded as protocols and computable guidelines, which are formats rather than concept codes for this class.

## 8. Physiological exemplar
Damage-control resuscitation is a sequential policy: early haemorrhage control, permissive hypotension with a systolic target of 80 to 90 mmHg until bleeding is controlled (higher in brain injury), restricted crystalloid, early plasma and platelets with red cells, tranexamic acid within 3 hours, and goal-directed correction of coagulopathy guided by repeated tests [S1, high]. In PROPPR, a 1:1:1 plasma, platelet and red-cell policy reduced death from exsanguination at 24 hours against 1:1:2, without a significant difference in all-cause mortality at 24 hours or 30 days [S2, high].

## 9. Failure and pathophysiology
Policies fail when they read the wrong state, when they react to a misleading signal, and when they keep running after the context has changed. A policy that de-escalates on a falling heart rate can stop resuscitation at the phase II switch near 30 percent blood loss, when the fall in heart rate marks failing compensation, not recovery [S3, moderate]. Fixed-volume crystalloid policies that target normal pressure in uncontrolled bleeding worsen dilutional coagulopathy [S1, high]. [authoring judgment]

## 10. Observables and measurement
A policy is evaluated, not measured: adherence (proportion of decisions consistent with the policy), outcomes under the policy against a comparator policy, and time to each decision. Off-policy evaluation from logged data needs a model of how the logged actions were chosen [S4, high].

## 11. Temporal behaviour
Decisions recur at declared intervals or on events (each cooler of products, each new blood gas). The policy's horizon may be minutes (resuscitation) or months (rehabilitation). A policy optimal for a short horizon can be poor for a long one. [S4, high]

## 12. Clinical reasoning use
Question: at this point in the sequence, given the current state, what does our strategy say to do next, and when do we look again? The error from ignoring the class is treating each decision as isolated, so earlier choices (crystalloid volume, delay to theatre) are not accounted for in later ones. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Damage-control resuscitation with permissive hypotension, restricted crystalloid and early blood products is recommended for bleeding trauma patients [Evidence: guideline] [S1, high].
- A 1:1:1 transfusion ratio policy reduced early death from exsanguination [Evidence: RCT] [S2, high].

## 14. Non-biological realization
A reinforcement-learning policy for data-centre cooling or an inventory reorder policy (reorder when stock falls below a level). Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
In a Markov decision process (S, A, P, R, γ) a deterministic policy is π: S → A, a stochastic one π(a | s); its value is V^π(s) = E_π[Σ_{t=0}^{H} γ^t R(s_t, a_t) | s_0 = s], and an optimal policy satisfies the Bellman equation V*(s) = max_a [R(s, a) + γ Σ_{s'} P(s' | s, a) V*(s')] [S4, high] [S5, high]. A partially observed setting replaces s with a belief state. With several objectives, R is a vector and a scalar reward needs a declared trade-off (A38). [authoring judgment]

## 16. Parameters and ranges
- systolic target before haemorrhage control, trauma without brain injury | SBP_target | 80 to 90 | mmHg | [S1, high]
- latest start of tranexamic acid within the policy | t_TXA_max | 3 | h | [S1, high]
- plasma to platelet to red-cell ratio in the PROPPR intervention arm | ratio_PROPPR | 1:1:1 | units ratio | [S2, high]

## 17. Computational realization
A versioned `DecisionPolicy` artifact: state variables, action set, decision points, rule list or mapping, objectives, tolerance, horizon, reassessment interval. RT05 evaluates it at each decision point against the time-indexed state; RT09 filters actions by admissibility before the policy chooses; RT12 logs state, choice and policy version. A learned policy may propose changes to itself, but adopting a changed policy is an authority-gated mutation (A25, A33). The policy reads effort and recovery from several channels and never treats a falling heart rate alone as a de-escalation trigger. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names decision policy in its source basis or takes it directly as an argument.

## 19. Executable check
`validate_policy(pi)` confirms state variables, action set, decision points, objectives with priorities, horizon and authority. It refuses a policy that reads no state (that is a fixed sequence), refuses an action set containing actions the governing policy BCSO:0179 does not permit, refuses a policy whose objectives conflict without a declared trade-off, refuses silent self-modification of an adopted policy, and refuses a de-escalation trigger based on heart rate alone.

## 20. Falsifier
If a state-dependent policy produced no better outcomes than a fixed schedule of the same interventions in a comparison within its declared context, the state dependence would add nothing for that decision problem.

## 21. Competency questions
- Which state variables does the policy read, and what does it choose at this decision point?
- Which rules does it use, and when does it reassess?
- Which version of the policy was in force, and who authorized changes to it?

## 22. Axiom bindings
- A02 State-time binding: each policy decision is indexed to the time of the state it read.
- A25 Authority before mutation: adopting or changing a policy is authority-gated.
- A33 No hidden semantic mutation: a learning system may propose policy changes but may not silently apply them.
- A38 Goal plurality: multiple objectives need declared trade-offs inside the policy.
- A51 Decision objective explicitness: the policy names objectives, constraints and authority.

## 23. Source register
- S1: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S2: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: Sutton RS and Barto AG, Reinforcement Learning: An Introduction, 2nd edition, 2018, MIT Press, Cambridge MA (chapter/page not verified); bibliographic details not web-verified on 2026-12-18 (search budget exhausted); flagged for a later check.
- S5: Puterman ML, Markov Decision Processes: Discrete Stochastic Dynamic Programming, 1994, Wiley, New York, doi:10.1002/9780470316887 (page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C064 separated the two in their definitions: a decision policy selects among permitted actions, and Policy BCSO:0179 states what is permitted, forbidden or required and governs the rules and policies used within its scope. The release adds no relation that expresses "chooses within", so governed by (BCSOR:059) is still used here. BCSOR:012 controlled by runs from a process to a controller or policy, but there is no relation from a policy to the process it controls. BCSOR:091 and BCSOR:092 are worded for an agent, role or policy; their use from a decision policy assumes "policy" in their domain includes decision policies, which the RC-2.2 core, carried into RC-3.0 does not say.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
