---
id: BCSO:0156
label: Stabilization
module: M10
parent: System state
constraints: A02, A07, A23, A47
predicates: none
links:
  - BCSOR:044 BCSO:0155 | follows: stabilization is declared after prespecified deterioration has ceased
  - BCSOR:018 BCSO:0020 | constrained by: critical variables must stay within a declared admissible region
  - BCSOR:070 BCSO:0222 | persists for: the state must hold for a defined interval
  - BCSOR:026 BCSO:0136 | mediated by: stabilization is often achieved and held by supportive intervention
---
# BCSO:0156 Stabilization

## 1. Identity
ID BCSO:0156, label Stabilization, module M10 Response, Recovery & Prevention, frozen parent System state.
Frozen definition: "A bounded system state in which prespecified deterioration has ceased and critical variables remain within a declared admissible region for a defined interval."
Development record. RC-2.2 frozen definition controls.

## 2. Ontological category
A system state over an interval, not an instant. The label reads like a process (stabilizing), but the definition fixes it as the state reached. Parent System state fits the definition (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is an interval in which the declared deterioration has stopped and the critical variables stay inside a declared region: after damage-control surgery, MAP held at 65 to 80 mmHg, lactate falling, no further transfusion need for 6 hours, on a low stable noradrenaline dose.
- Recovered state BCSO:0235: also requires recovery criteria, reserve adequacy, acceptable burden, residual-deficit limits and persistence. A stabilized patient may still depend on support or compensation (A07). Test: are reserve, burden and residual deficit criteria met?
- Stability BCSO:0043: a system quality (tendency to return after perturbation). Stabilization is a state reached. Test: is it a disposition or an observed interval?
- Compensation BCSO:0065: may be what holds the stabilized state.
- Remission BCSO:0158: reduced manifestations of a condition; not about deterioration having stopped.

## 4. Necessary conditions
- A prespecified deterioration that had been occurring and has ceased.
- Declared critical variables and an admissible region for each.
- A defined interval over which they stay inside it.

## 5. Required attributes
- `deterioration_ref`, `critical_variables[]` with admissible region and unit, `interval` (start, minimum duration) (A02), `supports[]` (interventions and compensations active), `assessed_at`.

## 6. Connections
- is_a System state BCSO:0016 (frozen parent, M02).
- follows (BCSOR:044) BCSO:0155 Deterioration.
- constrained by (BCSOR:018) BCSO:0020 Viability envelope: the admissible region lies inside the viability envelope.
- persists for (BCSOR:070) BCSO:0222 Duration.
- mediated by (BCSOR:026) BCSO:0136 Supportive intervention: vasopressor, ventilation, blood products.

## 7. Domain profile bindings
Not warranted: "stabilized" is used clinically without an agreed coded definition, and the admissible regions are always profile and patient specific.

## 8. Physiological exemplar
In bleeding trauma patients without brain injury, the European guideline recommends a target systolic pressure of 80 to 90 mmHg (permissive hypotension) until major bleeding is stopped [S1, high]; a stabilized state in that phase is one where pressure holds in that band and transfusion requirement has stopped rising. After haemorrhage control, the admissible region widens to normal targets and adds lactate and base deficit trends [S1, high].

## 9. Failure and pathophysiology
Stabilization fails when the admissible region is left (re-bleeding, exhaustion of compensation) or when the interval was too short to show the deterioration had truly ceased [authoring judgment]. The reasoning failure is reading stabilization as recovery: a patient held in range by a rising vasopressor dose is not stable in the sense required, and one held by compensation still carries the deficit (A07, A23) [S2, high].

## 10. Observables and measurement
The declared critical variables, measured serially across the interval: MAP (mmHg), heart rate (beats/min), lactate (mmol/L), haemoglobin (g/dL), transfusion rate (units/h), vasopressor dose (µg/kg/min) [S1, high].

## 11. Temporal behaviour
Defined over an interval, typically hours in acute care. It can end in recovery (criteria met), in renewed deterioration, or in a prolonged supported plateau [authoring judgment].

## 12. Clinical reasoning use
Question: has the worsening stopped, and can we move from rescue to repair? Stabilization licenses the next phase (definitive surgery, transfer, weaning) but not discharge. The error from ignoring the distinction from recovery is premature step-down [authoring judgment].

## 13. Intervention and pharmacological evidence
Permissive hypotension with a target systolic pressure of 80 to 90 mmHg until bleeding is controlled is recommended in trauma without traumatic brain injury [Evidence: guideline] [S1, high].

## 14. Non-biological realization
After an outage, a service whose error rate has stopped rising and stays under 1 percent for two hours while running on a failover cluster: stabilized, not yet restored [authoring judgment]. Mapping kind: control; TM0.

## 15. Mathematical representation
Stab([t_s, t_s + T]) = ¬D(t, t + Δ) for all t in the interval ∧ ∀ v ∈ V_crit, ∀ t ∈ [t_s, t_s + T]: v(t) ∈ A_v, with D the declared deterioration criterion, A_v the admissible region and T the minimum interval. [authoring judgment]

## 16. Parameters and ranges
- permissive-hypotension systolic target before haemorrhage control, no brain injury | SBP_target | 80 to 90 | mmHg | [S1, high]
- minimum stabilization interval | T_stab | profile-defined, often hours in acute care | h | [authoring judgment]

## 17. Computational realization
A `Stabilization` state interval asserted by RT05 (semantic validator) when RT11 (monitor) reports no deterioration and all critical variables inside their regions for the minimum interval. It lists the supports active; RT11 keeps watching and closes the interval on any excursion. RT05 refuses to derive Recovered from it [S3, high]. [authoring judgment]

## 18. Predicate roles
No frozen predicate names Stabilization in its source basis. It is a precondition-like input to P009 Recovered (which needs viability throughout a horizon) and is often concurrent with P002 Compensated [S4, high]. [authoring judgment]

## 19. Executable check
`stabilization(variables, regions, interval, deterioration)` refuses an interval shorter than declared, a variable with no admissible region, or a missing prior deterioration; it refuses to report Recovered and flags stabilization held by escalating support as not stabilized.

## 20. Falsifier
If patients meeting the declared stabilization criteria deteriorated again within the next interval as often as those not meeting them, the criteria do not identify a stabilized state.

## 21. Competency questions
- Has the deterioration ceased, and for how long have critical variables stayed in range?
- What supports or compensations are holding the state?
- Is the patient stabilized but not recovered?

## 22. Axiom bindings
- A02 State-time binding: stabilization is an interval state.
- A07 Compensation distinction: stabilization under compensation is not recovery.
- A23 Recovery burden test: stabilization held by unacceptable burden does not support a recovery inference.
- A47 Recovery process/state distinction: stabilization is distinct from recovery process and from recovered state.

## 23. Source register
- S1: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61); specific page not verified; verified 2026-12-18.
- S3: BCSO-UBSRL RC-2.2 frozen release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S4: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P002 and P009.

## 24. Known gaps and limitations
Frozen-core finding: the label names a process but the definition and parent make it a state; a profile reading "stabilization" as the act of stabilizing would misclassify it. No frozen predicate covers it, and there is no relation for "held by" support other than mediated by. Whether a state held by escalating support counts is not settled by the definition; this record excludes it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
