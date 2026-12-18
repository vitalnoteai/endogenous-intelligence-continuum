---
id: BCSO:0299
label: Safe state
module: M19
parent: System state
constraints: A01, A02, A08, A12, A32
predicates: P001, P007
links:
  - BCSOR:018 BCSO:0181 | constrained by: a safe state satisfies the declared safety invariants
  - BCSOR:018 BCSO:0272 | constrained by: bounded-risk criteria come from a declared risk tolerance
  - BCSOR:066 BCSO:0213 | has boundary condition: a state is safe only for its declared operating context
  - BCSOR:007 BCSO:0060 | has state variable: the safety margin to each invariant characterizes how safe the state is
---
# BCSO:0299 Safe state

## 1. Identity
ID BCSO:0299, label Safe state, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent System state.
RC-3.0 definition: "A state satisfying declared safety invariants and bounded-risk criteria for the relevant operating context."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A time-indexed system state, picked out by satisfying declared rules and risk bounds in a declared context. Parent System state fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the time, the operating context, the invariants and risk criteria, and the evidence that each holds. An infusion pump that stops delivery and alarms on detecting an occlusion is in its designed safe state. A trauma patient after damage-control surgery with surgical bleeding controlled, core temperature restored and lactate falling is in a safe state for transfer to intensive care, though not recovered.
- Recovered state BCSO:0235: meets recovery criteria over a persistence horizon; a safe state can be far from recovered (a packed abdomen).
- Stabilized state BCSO:0156: a state in which deterioration has stopped; a stable state can still violate an invariant (stably hypotensive), and a safe state can be deliberately non-stable for a short time.
- Hazardous state BCSO:0289: materially raised risk; a state can be neither safe nor clearly hazardous.
- Target state BCSO:0018: the desired state; the safe state is the acceptable one, often a fallback when the target cannot be reached.
- Viability envelope BCSO:0020: the region of continued existence; safe states are usually a smaller region inside it, bounded by invariants and risk tolerance.

## 4. Necessary conditions
- Declared safety invariants, each satisfied.
- Declared bounded-risk criteria, met.
- A declared operating context. Without a context the same state can be safe at rest and unsafe in transport.

## 5. Required attributes
- `system_ref`, `time` (A02), `context_ref` (A01), `invariants[]` each with status TRUE, FALSE or UNKNOWN (A12), `risk_criteria[]` with values, `margin` to each invariant, `evidence[]`, `fallback` (designed safe state) or `achieved`.

## 6. Connections
- is_a System state (release parent, M02).
- constrained by (BCSOR:018) BCSO:0181 Safety invariant: no active uncontrolled bleeding source, compatible blood only, pump stops on occlusion.
- constrained by (BCSOR:018) BCSO:0272 Risk tolerance: the residual risk accepted for transfer or continued operation.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: safe for ICU care, not for a long road transfer.
- has state variable (BCSOR:007) BCSO:0060 Safety margin: how far the state is from each invariant edge.
- Incoming: Containment BCSO:0296 is constrained by it.

## 7. Domain profile bindings
Functional safety profile: ISO 26262 "safe state" (an operating mode of an item without an unreasonable level of risk) and the IEC 61508 notion of a safe state reached by a safety function are close matches for the engineering reading [S1, high] [S2, moderate]. No clinical terminology codes a safe state as such.

## 8. Physiological exemplar
After damage-control surgery in haemorrhage, the aim is a state that is safe for intensive care resuscitation rather than recovered: surgical bleeding controlled, normothermia being restored, coagulopathy being corrected, and perfusion improving [S3, moderate] [S4, moderate]. During uncontrolled bleeding, guidelines accept a lower pressure as the safe operating point: a systolic target of about 80 to 90 mmHg in patients without brain injury, but a mean pressure of 80 mmHg or more with severe traumatic brain injury [S3, moderate]. The safe state therefore depends on context, as the definition requires. A falling heart rate alone does not show that a safe state has been reached; in haemorrhage it can mark phase II decompensation [S5, moderate].

## 9. Failure and pathophysiology
Reasoning fails by declaring a state safe on output alone (normal pressure under maximal vasoconstriction, A08), by declaring it safe when an invariant's status is unknown (A12), and by carrying a safe-state judgment into a new context (from theatre to transport) without re-checking. Engineering safe states fail when the fail-safe action itself is unsafe in some context (an infusion stopped on a patient dependent on a vasopressor). [authoring judgment]

## 10. Observables and measurement
Each invariant is checked with its own observables: for haemorrhage, blood pressure (mmHg), core temperature (°C), lactate (mmol/L), haemoglobin (g/L), viscoelastic or standard coagulation tests [S3, moderate]. For devices, the safe state is verified by the device's self-test and status signals. [authoring judgment]

## 11. Temporal behaviour
A safe state holds at a time and must be re-verified; it can be designed as a fallback reached within a fault-tolerant time interval after a fault (ISO 26262) [S1, high], or achieved over hours, as in damage-control resuscitation. [authoring judgment]

## 12. Clinical reasoning use
Question: is the patient safe enough, for this context, to proceed (transfer, scan, extubate), even if not yet recovered? The error from ignoring the class is to wait for recovery before any move, or to confuse a safe state with a recovered one and step down care too early. [authoring judgment]

## 13. Intervention and pharmacological evidence
Damage-control resuscitation aims for a safe state rather than normal physiology: restrictive volume, permissive hypotension until bleeding is controlled, early blood products and correction of coagulopathy and hypothermia are recommended [Evidence: guideline] [S3, moderate].

## 14. Non-biological realization
An automated vehicle performing a minimal-risk manoeuvre to stop at the roadside; a reactor scram. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Safe(x(t), c) = ∧_i I_i(x(t), c) ∧ R(x(t), c, H) ≤ ρ_c, with I_i the declared invariants, R the risk of harm over horizon H, and ρ_c the risk tolerance for context c. Three-valued: if any I_i is UNKNOWN, Safe is UNKNOWN, not TRUE. The safe set S_c = {x : Safe(x, c)} is a subset of the viability envelope K. [authoring judgment]

## 16. Parameters and ranges
- systolic target during uncontrolled bleeding without brain injury | SBP_safe | about 80 to 90 | mmHg | [S3, moderate]
- mean arterial pressure target with severe traumatic brain injury | MAP_TBI | 80 or above | mmHg | [S3, moderate]
- core temperature below which trauma hypothermia is defined | T_floor | 35 | °C | [S3, moderate]

## 17. Computational realization
A derived `SafeState` assertion over RT06 (event-sourced state store), computed by RT05 (semantic validator) for a named context. RT09 (assurance kernel) uses it as the Safety conjunct of action admissibility and as the target of fallback actions when an action is refused; it refuses to treat UNKNOWN invariant status as safe. RT11 (monitor) re-checks safe-state status on any context change. [authoring judgment]

## 18. Predicate roles
- P001 Viable: a safe state satisfies HardInvariantsSatisfied and normally lies within the viability envelope, so it implies most of P001; P001 can hold without a safe state [S6, high].
- P007 ActionAdmissible: the Safety(a, Z_t) conjunct asks whether the action keeps or returns the system to a safe state [S6, high]. No release predicate names this class. [authoring judgment]

## 19. Executable check
`safe_state(z, context)` refuses to evaluate without a declared context and invariant list, returns UNKNOWN rather than TRUE when any invariant is unknown, and refuses to carry a TRUE result across a context change without re-evaluation.

## 20. Falsifier
If systems or patients certified to be in the safe state for a context had harm rates over the horizon above the declared risk tolerance, the safe-state criteria are wrong for that context.

## 21. Competency questions
- Is this patient in a safe state for transfer to intensive care, and which invariants support that?
- Which invariant statuses are unknown?
- What is the designed safe state of this device on fault?

## 22. Axiom bindings
- A01 Contextualized identity: a safe state is relative to a declared context.
- A02 State-time binding: the state holds at a time.
- A08 Health beyond output: normal output does not by itself make a state safe.
- A12 Uncertainty explicitness: unknown invariants give UNKNOWN, not safe.
- A32 Safety priority: reaching or keeping a safe state dominates performance optimization.

## 23. Source register
- S1: International Organization for Standardization, ISO 26262-1:2018, Road vehicles: functional safety, Part 1: Vocabulary, definitions of safe state and fault tolerant time interval; clause numbers not verified; verified 2026-12-18.
- S2: International Electrotechnical Commission, IEC 61508-4:2010 (edition 2.0), Functional safety of electrical/electronic/programmable electronic safety-related systems, Part 4: Definitions and abbreviations; clause not verified; verified 2026-12-18.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: Rotondo MF et al., 1993, Damage control: an approach for improved survival in exsanguinating penetrating abdominal injury, Journal of Trauma 35(3):375 to 382.
- S5: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001 and P007.

## 24. Known gaps and limitations
No release predicate "Safe" exists, although P007 uses Safety(a, Z_t) as a conjunct; the record supplies its state reading. Finding: the RC-2.2 core, carried into RC-3.0 does not state that the safe set lies inside the viability envelope; the record assumes it. Clinical safe-state thresholds are guideline values graded moderate and context-specific.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
