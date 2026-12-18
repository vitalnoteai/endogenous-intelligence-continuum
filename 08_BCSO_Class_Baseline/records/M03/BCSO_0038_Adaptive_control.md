---
id: BCSO:0038
label: Adaptive control
module: M03
parent: Control process
constraints: A33, A39
predicates: none
links:
  - BCSOR:039 BCSO:0031 | targets: adaptive control acts on the controller itself
  - BCSOR:020 BCSO:0064 | responds to: adaptation of control follows changed dynamics
  - BCSOR:034 BCSO:0117 | updates belief in: it revises the internal model
---
# BCSO:0038 Adaptive control

## 1. Identity
ID BCSO:0038, label Adaptive control, module M03 Regulation & Control, RC-3.0 parent Control process.
RC-3.0 definition: "Control in which policy, parameters, or model are modified in response to changing dynamics or evidence."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A control process that changes the controller. Parent "Control process" is upper level. [authoring judgment]

## 3. Scope and distinctions
- Feedforward control BCSO:0037: fixed controller acting on prediction.
- Allostatic adaptation BCSO:0040: changes targets; adaptive control changes policy, gains or model.
- Adaptation BCSO:0064: change in the system broadly; adaptive control is change in the controller specifically.

## 4. Necessary conditions
- A controller whose policy, parameters or model change.
- The change is driven by changed dynamics or new evidence.

## 5. Required attributes
- `controller_ref`, `adapted_element` (policy, gain or model), `trigger`, `rate`, `bounds`, `governance` (A33).

## 6. Connections
- is_a Control process (release parent, upper level).
- targets (BCSOR:039) BCSO:0031 Controller: the controller's gains, policy or model are what is changed.
- responds to (BCSOR:020) BCSO:0064 Adaptation: changed system dynamics trigger it.
- updates belief in (BCSOR:034) BCSO:0117 Causal model: the controller's internal model is revised.

## 7. Domain profile bindings
Not warranted: Adaptive control is a neutral control concept with no clinical code.

## 8. Physiological exemplar
Baroreflex resetting: sustained changes in pressure shift the reflex's operating range within minutes to days, changing the controller rather than its output [S1, moderate]. Clinically, titrating a vasopressor dose as responsiveness changes is adaptive control by the care team. [authoring judgment]

## 9. Failure and pathophysiology
Adaptation in the wrong direction or too fast destabilizes; resetting that follows a pathological pressure entrenches it [S1, moderate].

## 10. Observables and measurement
Detected as a change over time in the input-output relation of the controller (for example a shift in the baroreflex curve) [S1, moderate].

## 11. Temporal behaviour
Adaptive changes are slower than the control they adjust: baroreflex resetting over minutes to days versus beat-to-beat control [S1, moderate].

## 12. Clinical reasoning use
When a fixed protocol stops working, ask whether the patient's dynamics changed (adaptive control needed) or the diagnosis is wrong (A20). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: adaptive control describes changing controllers; specific titration strategies are interventions recorded in M09.

## 14. Non-biological realization
Self-tuning regulators in process control [S2, high]. Mapping kind: control; TM0 for physiological transfer.

## 15. Mathematical representation
A controller C_θ with parameters θ updated by θ̇ = Γ φ e (for example MIT rule or Lyapunov-based update) [S2, high].

## 16. Parameters and ranges
Not warranted: adaptation rates and bounds are specific to each adaptive loop, and no class-level physiological values are established.

## 17. Computational realization
A governed `ModelUpdate` event: RT07 proposes changes to models or gains, RT09 and the authority gate approve them (A33), RT06 versions them, RT12 can replay decisions with the old and new controller. The runtime never adapts its own policy silently. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Adaptive control; P014 VersionClosed requires that adapted model versions are resolvable.

## 19. Executable check
`propose_adaptation(controller, change)` refuses changes without a trigger, bounds or an approving authority where governance requires one.

## 20. Falsifier
If the controller's input-output relation does not change after the declared trigger, no adaptation occurred.

## 21. Competency questions
- Has the controller changed, or only its output?
- Who approved the change and when?

## 22. Axiom bindings
- A33 No hidden semantic mutation: adaptations are proposed and governed, not silent.
- A39 Model-error allowance: adaptation implies the previous model was inadequate.

## 23. Source register
- S1: Kirchheim HR, 1976, Systemic arterial baroreceptor reflexes, Physiological Reviews 56(1).
- S2: Astrom KJ and Wittenmark B, 2008, Adaptive Control, 2nd edition, Dover.

## 24. Known gaps and limitations
The registry has no dedicated relation for "modifies controller"; BCSOR:039 targets (intervention family) is the nearest fit and a reviewer may prefer another.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
