---
id: BCSO:0136
label: Supportive intervention
module: M09
parent: Intervention
constraints: A07, A08, A23
predicates: none
links:
  - BCSOR:039 BCSO:0025 | targets: a supportive intervention aims to preserve functional performance
  - BCSOR:021 BCSO:0057 | compensates for: it offsets a resource deficit that persists while the mechanism continues
  - BCSOR:018 BCSO:0020 | constrained by: its aim is to hold the state inside the viability envelope
  - BCSOR:044 BCSO:0135 | precedes: support usually starts before, and bridges to, correction
  - BCSOR:040 BCSO:0140 | justified by: the rationale names what is being preserved and until when
  - BCSOR:098 BCSO:0288 | has hazard: support carries its own harms, such as transfusion reactions or dilution
---
# BCSO:0136 Supportive intervention

## 1. Identity
ID BCSO:0136, label Supportive intervention, module M09 Intervention & Treatment Logic, RC-3.0 parent Intervention (BCSO:0133).
RC-3.0 definition: "An intervention intended to preserve function or viability while an underlying mechanism is unresolved or recovery proceeds."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, an intervention classified by intent: preservation of function or viability without acting on the mechanism. Parent Intervention fits. It is the external counterpart of internal compensation. [authoring judgment]

## 3. Scope and distinctions
An instance preserves function or viability while the mechanism continues or recovery proceeds: blood product transfusion while surgical control is arranged; a vasopressor for life-threatening hypotension; mechanical ventilation; oxygen.
- Corrective intervention BCSO:0135: changes the mechanism. Supportive intervention changes the consequences.
- Compensation BCSO:0065: an internal response with the same role. A supportive intervention is external, deliberate and governed.
- Palliative intervention BCSO:0138: aims at burden or a valued outcome, without the aim of preserving viability for recovery.
- Preventive intervention BCSO:0134: aims at a future event.

## 4. Necessary conditions
- A function or viability that would be lost without the action.
- An unresolved mechanism or an ongoing recovery. Remove both and the action has nothing to bridge.
- No claim to correct the mechanism.

## 5. Required attributes
- `supported_function_ref`, `unresolved_mechanism_ref` or `recovery_process_ref`, `bridge_to` (the corrective action or recovery endpoint), `burden` and `hazards`, `stop_condition`, plus the Intervention attributes.

## 6. Connections
- is_a BCSO:0133 Intervention (release parent).
- targets (BCSOR:039) BCSO:0025 Functional performance: oxygen delivery and perfusion pressure.
- compensates for (BCSOR:021) BCSO:0057 Resource deficit: red cells and plasma replace the volume and factors lost.
- constrained by (BCSOR:018) BCSO:0020 Viability envelope: support aims to keep oxygen delivery above the critical edge.
- precedes (BCSOR:044) BCSO:0135 Corrective intervention: blood products are started and continue until surgical control; support overlaps with correction rather than ending before it.
- justified by (BCSOR:040) BCSO:0140 Intervention rationale: preservation of function until the source is controlled.
- has hazard (BCSOR:098) BCSO:0288 Hazard: acute transfusion reactions, citrate-induced hypocalcaemia, dilutional coagulopathy.

## 7. Domain profile bindings
Not warranted: supportive intent is a neutral classification, and clinical profiles code the specific supports (transfusion, ventilation) without recording intent.

## 8. Physiological exemplar
In class III or IV haemorrhage, blood products are given to restore oxygen-carrying capacity and volume while the bleeding source is controlled [S1, high]. A ratio of plasma, platelets and red cells of 1:1:1 compared with 1:1:2 did not significantly change 24-hour or 30-day mortality, but more patients achieved haemostasis and fewer died of exsanguination in the first 24 hours [S2, high]. When fluid alone fails to hold life-threatening hypotension, a vasopressor is suggested as support [S3, moderate].

## 9. Failure and pathophysiology
Support fails when it is mistaken for correction (the bleeding source is not sought), when it adds harm (large crystalloid volumes diluting coagulation factors and raising pressure enough to disrupt clot), or when it is continued past the point where viability cannot be preserved [S3, moderate] [S4, moderate]. Support also masks deterioration: a vasopressor can hold pressure while volume loss continues (A07, A08). [authoring judgment]

## 10. Observables and measurement
The supported function is observed directly (mean arterial pressure in mmHg, haemoglobin in g/L, SpO2 in percent), alongside the support's dose (units transfused, vasopressor rate in micrograms per kg per minute) and burden markers such as ionised calcium (mmol/L) [S3, moderate]. Rising support needed to hold the same function is a sign of ongoing loss. [authoring judgment]

## 11. Temporal behaviour
Begins promptly and lasts until the mechanism is corrected or recovery suffices, or until support is judged futile. Escalating support with stable output means the underlying problem is worsening. [authoring judgment]

## 12. Clinical reasoning use
Question: what is this support buying time for, and is the support requirement falling or rising? The error from ignoring the class is "the pressure is fine on noradrenaline", read as stability while the patient continues to bleed. [authoring judgment]

## 13. Intervention and pharmacological evidence
1:1:1 versus 1:1:2 transfusion ratio in severe trauma: no significant mortality difference at 24 hours or 30 days; more haemostasis and fewer early exsanguination deaths with 1:1:1 [Evidence: RCT] [S2, high]. In bleeding trauma patients without brain injury, a target systolic pressure of about 80 to 90 mmHg is recommended until major bleeding is stopped [Evidence: guideline] [S3, moderate]. Delaying fluid until operative control improved survival in hypotensive penetrating torso trauma [Evidence: RCT] [S4, moderate].

## 14. Non-biological realization
Scaling out extra servers to keep a service up while a memory leak is investigated, or running a backup generator while the grid fault is repaired. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A supportive input u_s with ∂y/∂u_s ≠ 0 and ∂δ/∂u_s = 0, holding y(t) ∈ Y_target while δ(t) > 0; support requirement r(t) = min{u_s : y(t) ∈ Y_target}, whose trend dr/dt tracks the mechanism. [authoring judgment]

## 16. Parameters and ranges
- target systolic pressure during uncontrolled bleeding, no brain injury | SBP_target | about 80 to 90 | mmHg | [S3, moderate]
- plasma to platelet to red cell ratio compared in PROPPR | ratio | 1:1:1 versus 1:1:2 | units | [S2, high]

## 17. Computational realization
A `SupportiveIntervention` linked to the function it holds and the mechanism still open. RT11 (monitor) keeps the mechanism obligation open while support is active and watches the support requirement trend; rising requirement at stable output raises an escalation obligation. RT05 (semantic validator) refuses to evaluate recovery while output depends on support unless the profile defines that as the endpoint (A23). [authoring judgment]

## 18. Predicate roles
No release predicate names Supportive intervention. Supported output under an unresolved deficit is the external analogue of P002 Compensated, and P009 Recovered and P010 ApparentRecovery must treat support-dependent output as not recovered [S5, high]. [authoring judgment]

## 19. Executable check
`validate_supportive(a)` refuses an instance with no unresolved mechanism or recovery process to bridge; refuses closing the mechanism obligation because the supported function is in range; and flags rising support at constant output for escalation.

## 20. Falsifier
If withdrawing a declared supportive intervention while the mechanism persisted did not move the supported function out of range, the action was not supporting that function.

## 21. Competency questions
- What function is being held, and against which unresolved mechanism?
- What is the support bridging to, and is the requirement rising or falling?
- What harm is the support adding?

## 22. Axiom bindings
- A07 Compensation distinction: support preserves output while dysfunction persists and does not entail recovery.
- A08 Health beyond output: in-range output on support is not health.
- A23 Recovery burden test: recovery is not inferred while output depends on the support's burden.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61); specific page not verified; verified 2026-12-18.
- S2: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: Bickell WH et al., 1994, Immediate versus delayed fluid resuscitation for hypotensive patients with penetrating torso injuries, New England Journal of Medicine 331(17):1105 to 1109.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002, P009, P010.

## 24. Known gaps and limitations
No release predicate represents supported-but-not-corrected state; P002 Compensated covers internal compensation, and the RC-2.2 core, carried into RC-3.0 does not say whether external support counts as CompensationActive. A profile must decide. The overlap with Corrective intervention BCSO:0135 ("compensate for") is recorded there. "Precedes" is only an approximation: support and correction usually overlap, and the RC-2.2 core, carried into RC-3.0 lacks a "bridges to" relation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
