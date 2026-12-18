---
id: BCSO:0072
label: Saturation
module: M05
parent: System state
constraints: A05, A08, A56
predicates: P003
links:
  - BCSOR:018 BCSO:0048 | constrained by: saturation is reaching a capacity limit
  - BCSOR:007 BCSO:0042 | has state variable: saturation is characterized by control effort at its ceiling
  - BCSOR:028 BCSO:0095 | manifests as: more input or demand no longer moves the output
  - BCSOR:025 BCSO:0074 | contributes to: saturated compensation cannot absorb further loss
---
# BCSO:0072 Saturation

## 1. Identity
ID BCSO:0072, label Saturation, module M05 Stress, Adaptation & Compensation, RC-3.0 parent System state.
RC-3.0 definition: "Condition in which additional input or control demand cannot produce proportional additional response because a limit has been reached."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A time-indexed system state of a loop or effector: at or near a limit, with gain falling toward zero. Parent System state fits. [authoring judgment]

## 3. Scope and distinctions
- Overload BCSO:0071: demand above capacity for a function. Saturation is the effector-level limit; overload is the function-level imbalance.
- Exhaustion BCSO:0073: reserve depleted; a saturated effector may still have reserve in duration but not in magnitude.
- Control effort BCSO:0042: saturation is effort at its maximum.
- Tolerance BCSO:0076: a reduced response to a repeated input from a changed mechanism; saturation is a limit reached now, without that change.

## 4. Necessary conditions
- A declared input or control demand and response.
- A limit such that incremental gain falls well below its unsaturated value.

## 5. Required attributes
- `loop_or_effector_ref`, `limit` with unit, `current_value`, `incremental_gain`, `time`.

## 6. Connections
- is_a System state (release parent, in M02 as BCSO:0016).
- constrained by (BCSOR:018) BCSO:0048 Capacity: maximal heart rate, maximal vasoconstriction, plateau of the Frank-Starling curve.
- has state variable (BCSOR:007) BCSO:0042 Control effort: effort is at or near its ceiling.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: further loss drops pressure with little further change in heart rate or tone.
- contributes to (BCSOR:025) BCSO:0074 Decompensation: once saturated, further loss passes straight to the function.
- Incoming: Control effort BCSO:0042, Effector BCSO:0032, Negative feedback BCSO:0035 and Compensatory mechanism BCSO:0066 are constrained by it.

## 7. Domain profile bindings
Not warranted: saturation is a control-theoretic state, and no clinical terminology code matches it cleanly.

## 8. Physiological exemplar
As haemorrhage deepens, heart rate approaches its age-limited maximum and arteriolar constriction approaches its limit; beyond this, further loss lowers cardiac output and pressure steeply [S1, high]. Near about 30 percent loss in conscious mammals pressure can fall steeply, but Schadt and Ludbrook attribute this to an active sympathoinhibitory switch (phase II), not to effectors reaching their limits, so a steep fall is not by itself proof of saturation [S2, moderate].

## 9. Failure and pathophysiology
A saturated loop stops correcting errors: negative feedback is effectively open-loop. Hidden saturation is dangerous because output still looks in range until the last increment. [authoring judgment]

## 10. Observables and measurement
Heart rate near predicted maximum (beats/min), rising shock index with flattening heart rate response, falling pressure despite maximal tone; in research, the slope of response per unit loss [S1, high] [S3, moderate].

## 11. Temporal behaviour
Approached progressively as the deficit grows; once reached, the response to each further increment of loss is much larger than before. [authoring judgment]

## 12. Clinical reasoning use
Question: does this effector have headroom left? A heart rate of 140 in a young adult has headroom that a heart rate of 120 in an 80-year-old may not. [authoring judgment]

## 13. Intervention and pharmacological evidence
Adding a drug to an effector already at its limit (more chronotropy at maximal rate) does little; reducing the deficit restores headroom [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
Actuator saturation and integrator windup in an industrial PID loop. Mapping kind: control; TM1 for the control structure, TM0 for clinical transfer. [authoring judgment]

## 15. Mathematical representation
u = sat(v) = min(max(v, u_min), u_max); saturated iff |∂u/∂v| < ε or u = u_max [S5, high].

## 16. Parameters and ranges
- age-predicted maximum heart rate | HR_max | 220 minus age | beats/min | [S6, low]

## 17. Computational realization
A flag per effector from current output and limit. It supplies the AdverseSustainabilityTrend and effort-at-ceiling evidence for P003 StrainedCompensation [S7, high]. RT05 marks the loop as open-loop when saturated. A saturation flag on heart rate does not clear when heart rate falls: a fall with falling pressure is handed to the decompensation evaluator, not read as recovered headroom. [authoring judgment]

## 18. Predicate roles
- P003 StrainedCompensation(Z_t, Profile): this class is evidence for the strain terms (effort at its ceiling, adverse sustainability trend); P003 names BCSO:0072 in its release source [S7, high].
- P004 Decompensated lists "saturated" among the ways compensation becomes insufficient, so saturation is an input there too [S7, high].

## 19. Executable check
`saturated(effector)` requires a declared limit and current output. It refuses to evaluate saturation without a limit, and refuses to clear a saturation flag on a fall in output that coincides with a fall in the regulated variable.

## 20. Falsifier
If, at heart rates near the declared maximum, further blood loss still produced the same incremental heart rate rise as earlier, the effector was not saturated.

## 21. Competency questions
- Which effectors have headroom left?
- Is the loop still closed, or has saturation opened it?

## 22. Axiom bindings
- A05 Action is not success: maximal action can coexist with failing regulation.
- A08 Health beyond output: in-range output from a saturated loop is not health.
- A56 Regime awareness: beyond saturation the dynamics change, so local linear predictions do not hold.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock (chapter/page not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S5: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.
- S6: Tanaka H, Monahan KD and Seals DR, 2001, Age-predicted maximal heart rate revisited, Journal of the American College of Cardiology 37(1).
- S7: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P003, P004.

## 24. Known gaps and limitations
Source check 2026-12-18: S2 (Schadt and Ludbrook 1991) attributes the steep pressure fall near 30 percent loss to an active sympathoinhibitory switch, not to saturation; field 8 corrected.
Maximum heart rate rules have wide individual error (Tanaka proposed 208 minus 0.7 times age as a better fit). The phase II fall in heart rate is not saturation: it is an active reflex switch, and the records must not label it as freed headroom.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
