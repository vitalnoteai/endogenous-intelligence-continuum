---
id: BCSO:0060
label: Safety margin
module: M04
parent: Quality
constraints: A08, A12, A56
predicates: none
links:
  - BCSOR:018 BCSO:0020 | constrained by: the margin is measured to the edge of a declared viability envelope
  - BCSOR:032 BCSO:0104 | has uncertainty: the margin estimate carries uncertainty about the state and the edge
  - BCSOR:072 BCSO:0223 | has trend: a shrinking margin matters as much as its size
---
# BCSO:0060 Safety margin

## 1. Identity
ID BCSO:0060, label Safety margin, module M04 Resource, Capacity & Reserve, RC-3.0 parent Quality.
RC-3.0 definition: "Distance between current state or load and a declared unsafe or nonviable boundary."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational quality: a distance in state space between a current state and a declared boundary. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Reserve capacity BCSO:0050: capability that can be mobilized; margin is distance. A patient can have reserve and a small margin (close to the edge but able to push back), or a large margin and no reserve.
- Slack BCSO:0059: margin for ordinary variability; safety margin is distance to an unsafe boundary.
- Viability envelope BCSO:0020: the region; the margin is the distance to its edge.
- Safety invariant BCSO:0181: a rule that must hold; the margin measures how far the state is from violating it.

## 4. Necessary conditions
- A declared unsafe or nonviable boundary.
- A current state or load.
- A distance measure in compatible units.

## 5. Required attributes
- `state_ref` or `load_ref`, `boundary_ref`, `metric`, `value` with unit, `uncertainty` (A12), `trend`, `time`, `regime_note` (A56, whether the edge is a tipping point).

## 6. Connections
- is_a Quality (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0020 Viability envelope: the margin to critical oxygen delivery is measured to the envelope edge.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: both the current delivery and the critical threshold are uncertain.
- has trend (BCSOR:072) BCSO:0223 Trend: a margin falling over minutes signals ongoing loss.
- Incoming: Viability envelope BCSO:0020 and Operating point BCSO:0021 have it as a state variable.

## 7. Domain profile bindings
Not warranted: Safety margin is a neutral derived quality, and no clinical terminology codes margins apart from the variables they are computed on.

## 8. Physiological exemplar
Resting oxygen delivery of about 1000 mL/min (about 14 mL/kg/min in a 70 kg adult) against a critical delivery estimated at about 3.8 to 4.5 mL/kg/min gives a margin of roughly three- to fourfold [S1, high] [S2, low]. In haemorrhage, the margin in blood volume is the distance from the current loss to the 30 to 40 percent range at which compensation commonly fails [S3, high].

## 9. Failure and pathophysiology
Near the boundary, compensation saturates and small further losses produce large falls in pressure, so a margin that looks moderate can vanish abruptly; across a tipping point the return path may differ from the path in (A56) [S3, high] [authoring judgment].

## 10. Observables and measurement
Not directly observable: computed from estimates of the current state (delivery, volume loss) and of the boundary, both uncertain. Shock index and lactate act as indirect markers of a shrinking margin [S3, high] [S4, moderate].

## 11. Temporal behaviour
The margin shrinks as loss continues and as the boundary moves inward with hypothermia, acidosis and coagulopathy [S3, high].

## 12. Clinical reasoning use
"How far from the edge, and how fast is the edge approaching?" A permissive hypotension strategy deliberately runs a smaller pressure margin to limit bleeding until haemorrhage is controlled. Ignoring the margin's trend misses deterioration hidden behind a stable value. [authoring judgment]

## 13. Intervention and pharmacological evidence
In bleeding trauma patients without brain injury, guidelines recommend a target systolic pressure of about 80 to 90 mmHg until major bleeding is stopped, a deliberate trade of pressure margin for reduced bleeding [Evidence: guideline] [S5, moderate].

## 14. Non-biological realization
Engineering safety factor, the ratio of capacity to load (for a structure, failure load to working load); most engineered and biological components fall between about 1.2 and 10 [S6, moderate]. Mapping kind: structural; TM0.

## 15. Mathematical representation
m(t) = d(x(t), ∂K), the distance from state x(t) to the boundary ∂K of envelope K under a declared metric, or the ratio form m = x_crit / x(t); trend dm/dt; a probability-of-crossing form P(x(t+H) ∉ K) when uncertainty is material.

## 16. Parameters and ranges
- resting oxygen delivery per kg, adult | DO2_rest | about 13 to 15 | mL/kg/min | [S1, high]
- critical oxygen delivery, critically ill | DO2_crit | about 3.8 to 4.5 | mL/kg/min | [S2, low]
- target systolic pressure during uncontrolled bleeding | SBP_target | about 80 to 90 | mmHg | [S5, moderate]
- typical safety factors, engineered and biological components | SF | about 1.2 to 10 | dimensionless | [S6, moderate]

## 17. Computational realization
A derived value computed by RT05 (semantic validator) from the state in RT06 (event-sourced state store) and the envelope; RT11 (monitor) raises an obligation when margin or its trend crosses a profile threshold; RT09 (assurance kernel) refuses actions whose expected effect leaves a margin below the profile minimum, and refuses to treat an UNKNOWN margin as adequate. [authoring judgment]

## 18. Predicate roles
No release predicate names Safety margin. It is a continuous companion to the WithinViabilityEnvelope term of P001 Viable, and a falling margin is one form of AdverseSustainabilityTrend in P003 [S7, high]. [authoring judgment]

## 19. Executable check
`margin(state, boundary, metric)` refuses a margin with no declared boundary, no uncertainty, incompatible units, or a missing input treated as a large margin.

## 20. Falsifier
If patients with smaller computed margins cross the boundary no more often or sooner under equal further loss than patients with larger margins, the margin is not measuring distance to the boundary.

## 21. Competency questions
- How far is this patient from critical oxygen delivery, and how fast is the gap closing?
- Is the boundary itself moving?

## 22. Axiom bindings
- A08 Health beyond output: a normal output with a small margin is not health.
- A12 Uncertainty explicitness: an unknown margin is not treated as adequate.
- A56 Regime awareness: near a tipping point the margin does not imply reversible dynamics.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, oxygen transport chapter (chapter/page not verified); verified 2026-12-18.
- S2: Ronco JJ et al., 1993, Identification of the critical oxygen delivery for anaerobic metabolism in critically ill septic and nonseptic humans, JAMA 270(14):1724-1730, doi:10.1001/jama.1993.03510140084034; critical DO2 3.8 ± 1.5 (septic) and 4.5 ± 1.3 (nonseptic) mL/min/kg, critical extraction ratio 0.61 and 0.59, n = 18 during withdrawal of life support; verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock chapter (page not verified); verified 2026-12-18.
- S4: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S5: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S6: Diamond J, 2002, Quantitative evolutionary design, Journal of Physiology 542(Pt 2):337-345, doi:10.1113/jphysiol.2002.018366; safety factor defined as capacity/load, about 1.2 to 10 for most engineered and biological components; verified 2026-12-18.
- S7: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001 and P003.

## 24. Known gaps and limitations
The critical oxygen delivery value is population- and method-dependent and graded low. The release definition allows margins from state or from load, which need different metrics; a profile must declare which.
Source check 2026-12-18: S2 (Ronco 1993) group means are 3.8 and 4.5 mL/kg/min, so DO2_crit is now stated as 3.8 to 4.5 and the margin as three- to fourfold; S6 (Diamond 2002) defines the safety factor as capacity/load and its 1.2-10 range covers engineered and biological components, grade raised to moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
