---
id: BCSO:0021
label: Operating point
module: M02
parent: System state
constraints: A02, A45
predicates: none
links:
  - BCSOR:064 BCSO:0018 | maps to: an operating point may be planned to sit inside a target
  - BCSOR:007 BCSO:0060 | has state variable: distance from the operating point to limits is the safety margin
  - BCSOR:094 BCSO:0010 | valid at scale: an operating point is declared at a hierarchy level
---
# BCSO:0021 Operating point

## 1. Identity
ID BCSO:0021, label Operating point, module M02 Function & State, RC-3.0 parent System state (BCSO:0016).
RC-3.0 definition: "A realized or planned state around which system behavior is evaluated."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A system state used as a reference for evaluating behaviour, for example for linearization or for computing gains. Parent System state fits. [authoring judgment]

## 3. Scope and distinctions
- System state BCSO:0016: any configuration; an operating point is one chosen as reference.
- Target state BCSO:0018: a desired region; an operating point may be undesired (a shocked baseline).
- Reference signal BCSO:0028: the controller's input; an operating point is where behaviour is evaluated.

## 4. Necessary conditions
- A specific state, realized or planned.
- Used as the reference for evaluating behaviour.

## 5. Required attributes
- `state_ref` or planned state values, `time` or `planned_for`, `purpose` of evaluation.

## 6. Connections
- is_a BCSO:0016 System state (release parent).
- maps to (BCSOR:064) BCSO:0018 Target state: a planned operating point is chosen inside a target region.
- has state variable (BCSOR:007) BCSO:0060 Safety margin: distance to limits from this point.
- valid at scale (BCSOR:094) BCSO:0010 Hierarchy level: declared at whole-body level for haemodynamics.

## 7. Domain profile bindings
Not warranted: an operating point is an analysis-specific reference, not a codable concept.

## 8. Physiological exemplar
Baroreflex gain depends on the operating point on its sigmoid pressure-response curve: gain is highest near the resting set point and falls toward the saturation and threshold ends [S1, high]. After haemorrhage, the operating point shifts down the curve, changing how much further compensation is available.

## 9. Failure and pathophysiology
Evaluating behaviour at the wrong operating point misleads: a gain measured at rest overstates the reflex response available after large haemorrhage, where the reflex is near saturation [S1, moderate].

## 10. Observables and measurement
Not warranted: an operating point is a chosen state; its variables are measured as for any state.

## 11. Temporal behaviour
Not warranted: an operating point is a reference fixed for an evaluation; when the system moves, a new operating point is chosen.

## 12. Clinical reasoning use
Asking "where on the curve is this patient now?" explains why a second, smaller bleed can cause a larger fall in pressure than the first. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: operating points are references for analysis; interventions move the state and are recorded with interventions.

## 14. Non-biological realization
The operating point of a generator on its capability curve, around which control gains are tuned [authoring judgment]. Mapping kind: identity/reuse.

## 15. Mathematical representation
A point x* at which the system is linearized, dx/dt ≈ A(x − x*) + B(u − u*), with A, B the Jacobians evaluated at x* [S2, high].

## 16. Parameters and ranges
- exemplar resting carotid sinus operating pressure | P_op | about 90 to 100 | mmHg | [S1, moderate]

## 17. Computational realization
An `OperatingPoint` reference attached to any local model, gain estimate or linearization in RT07 adapters. RT05 refuses to use a gain or local model outside the declared neighbourhood of its operating point. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes an operating point; it parameterizes models that feed evidence to predicates.

## 19. Executable check
`linearize(model, x_star)` refuses an operating point outside the model's validated domain and refuses to apply the result far from x_star.

## 20. Falsifier
If system responses measured at a new state match predictions from the old operating point's linearization, the choice of operating point did not matter in that range.

## 21. Competency questions
- Around which state was this gain or model estimated?
- Is the current state close enough for it to apply?

## 22. Axiom bindings
- A02 State-time binding: the operating point is time indexed or planned for a time.
- A45 Reference contextuality: baselines name the regime they apply to.

## 23. Source register
- S1: Kirchheim HR, 1976, Systemic arterial baroreceptor reflexes, Physiological Reviews 56(1).
- S2: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press, linearization.

## 24. Known gaps and limitations
The release definition does not require a neighbourhood of validity, which is needed for any local model.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
