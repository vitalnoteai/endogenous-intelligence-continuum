---
id: BCSO:0289
label: Hazardous state
module: M19
parent: System state
constraints: A02, A03, A08, A12, A56
predicates: P001, P016
links:
  - BCSOR:007 BCSO:0060 | has state variable: the safety margin to the nearest unsafe boundary characterizes the state
  - BCSOR:028 BCSO:0095 | manifests as: the state shows through manifestations such as a raised shock index or rising lactate
  - BCSOR:037 BCSO:0126 | has severity: a hazardous state is graded, not binary
  - BCSOR:044 BCSO:0297 | precedes: a hazardous state is the usual precursor of an incident
  - BCSOR:057 BCSO:0177 | escalates to: entering a hazardous state triggers escalation to higher capability
---
# BCSO:0289 Hazardous state

## 1. Identity
ID BCSO:0289, label Hazardous state, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent System state.
RC-3.0 definition: "A state in which exposure to a hazard, failed control, or unsafe configuration materially increases risk of harm."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A time-indexed system state, picked out by its relation to risk: the state raises the probability or severity of harm compared with a declared reference state. Parent System state fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a focal system, a time or interval (A02), the route into the state (exposure, failed control, or unsafe configuration), and the risk increase against a reference. A patient with an estimated 35 percent blood loss, shock index above 1 and rising lactate is one. An infusion pump running with its dose-error-reduction library disabled is another (unsafe configuration, no exposure yet).
- Hazard BCSO:0288: the source; this class is the state of the system exposed to it or stripped of control over it.
- Incident BCSO:0297: the event in which an invariant is violated or nearly violated; a hazardous state can persist without an incident and usually precedes one.
- Safe state BCSO:0299: satisfies declared invariants and bounded-risk criteria; the two are not exhaustive, since a state can be neither clearly safe nor materially hazardous.
- Pathological state BCSO:0080: defined by dysfunction. A healthy patient connected to a misconfigured pump is in a hazardous state without any pathology; a stable chronic disease can be pathological without being hazardous in this sense.
- Decompensation BCSO:0074 and Deterioration BCSO:0155: transitions; this class is a state.
- Saturation BCSO:0072 and Exhaustion BCSO:0073: specific states of a compensatory mechanism that are often hazardous but are defined by the mechanism, not by risk.

## 4. Necessary conditions
- A declared reference state or baseline risk against which the increase is measured.
- A named route: exposure to a named hazard, a named failed control, or a named unsafe configuration.
- A material increase in risk of a named harm. Remove the increase and the state is only unusual.

## 5. Required attributes
- `system_ref`, `time` or interval (A02), `route` (exposure, failed control, unsafe configuration), `hazard_ref` or `control_ref`, `risk_increase` with uncertainty (A12), `severity`, `evidence[]` (observations, kept separate from the state, A03), `regime_flag` (whether a tipping point is near, A56).

## 6. Connections
- is_a System state (release parent, M02).
- has state variable (BCSOR:007) BCSO:0060 Safety margin: the distance in blood volume to the 30 to 40 percent range in which compensation commonly fails characterizes how hazardous the state is.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: shock index, lactate, base deficit, altered mental state, falling urine output.
- has severity (BCSOR:037) BCSO:0126 Severity: graded, for example by ATLS class or shock index band.
- precedes (BCSOR:044) BCSO:0297 Incident: the hazardous state comes before the cardiac arrest or the wrong transfusion.
- escalates to (BCSOR:057) BCSO:0177 Escalation: entering the state calls the trauma team, senior surgeon or massive transfusion protocol.
- Incoming: Hazard BCSO:0288 contributes to it.

## 7. Domain profile bindings
Medical device risk-management profile: ISO 14971 "hazardous situation", a circumstance in which people, property or the environment are exposed to one or more hazards, is a close but not identical match [S1, high]. It covers the exposure route; it does not cover the failed-control or unsafe-configuration routes before exposure, which this class includes.

## 8. Physiological exemplar
Haemorrhage beyond about 30 percent of blood volume (ATLS class III, 31 to 40 percent; class IV above 40 percent) brings falling systolic pressure, marked tachycardia, oliguria and altered mental state; compensation is failing and the risk of death rises steeply [S2, high]. The state is compounded by the lethal triad of hypothermia, acidosis and coagulopathy, each of which worsens bleeding and the others [S3, moderate]. Heart rate is not a reliable marker of this state on its own: in the phase II response to severe hypovolaemia, near 30 percent loss, sympathetic outflow is withdrawn and heart rate can fall while pressure collapses [S4, moderate]. A falling heart rate in this setting is a sign of deepening hazard, not recovery. [authoring judgment]

## 9. Failure and pathophysiology
The state worsens by positive feedback: hypoperfusion causes acidosis, acidosis and hypothermia impair coagulation, coagulopathy increases bleeding [S3, moderate]. Reasoning fails by reading normal pressure as safe in compensated haemorrhage (A08), by reading a falling heart rate as improvement, and by treating a missing lactate as normal (A12) [S2, high] [authoring judgment].

## 10. Observables and measurement
No single observable. The state is inferred from blood pressure (mmHg), heart rate (beats/min), shock index (heart rate over systolic pressure, dimensionless), lactate (mmol/L), base deficit (mmol/L), core temperature (°C), urine output (mL/kg/h) and coagulation tests [S2, high] [S5, moderate]. Lactate and base deficit are recommended as sensitive tests for the extent of bleeding and shock [S3, moderate]. Each observation is evidence about the state, not the state (A03).

## 11. Temporal behaviour
In active haemorrhage the state can deepen over minutes. It persists until the route is closed (source control, control restored, configuration corrected) and the margin is rebuilt. Near a tipping point the return path can differ from the path in (A56). [authoring judgment]

## 12. Clinical reasoning use
Question: is this patient now at materially raised risk, by which route, and how close to the edge? The error from ignoring the class is to wait for an incident (arrest, overt hypotension) before escalating, or to recognise one hazard (bleeding) and miss the compounding states (hypothermia, coagulopathy). [authoring judgment]

## 13. Intervention and pharmacological evidence
In the bleeding trauma patient, guidelines recommend minimizing time to haemorrhage control, damage-control resuscitation with restrictive volume replacement and a systolic target of about 80 to 90 mmHg until bleeding is controlled (without brain injury), early measures to reduce heat loss, and early administration of tranexamic acid [Evidence: guideline] [S3, moderate]. Tranexamic acid given within 3 hours of injury reduced all-cause mortality in a large randomized trial [Evidence: RCT] [S6, high].

## 14. Non-biological realization
A chemical reactor running above its rated temperature with the relief valve isolated for maintenance; a hospital network on which endpoint protection has been disabled. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Hazardous(t) = [R(x(t)) − R(x_ref) > δ] where R is the profile's risk function for a named harm over horizon H, x_ref the declared reference state, and δ the materiality threshold. Equivalently, with margin m(t) = d(x(t), ∂K), Hazardous(t) when m(t) < m_min or when a named control c has status failed. [authoring judgment]

## 16. Parameters and ranges
- blood loss at which ATLS class III begins | L_III | about 31 to 40 | percent of blood volume | [S2, high]
- shock index band associated with moderate to severe shock | SI | 1.0 or above | dimensionless | [S5, moderate]
- core temperature defining hypothermia in trauma | T_hypo | below 35 | °C | [S3, moderate]
- loss at which phase II sympathoinhibition typically appears | L_phaseII | about 30 | percent of blood volume | [S4, moderate]

## 17. Computational realization
A derived `HazardousState` assertion over the state in RT06 (event-sourced state store), computed by RT05 (semantic validator) from multiple channels and the profile's risk function. RT11 (monitor) opens an escalation obligation on entry and keeps it open until the route is closed. RT09 (assurance kernel) raises the evidence and authority thresholds for consequence-bearing actions taken in the state and requires abstention or escalation when its inputs are UNKNOWN (P016). The validator never clears the state on a falling heart rate alone. [authoring judgment]

## 18. Predicate roles
- P001 Viable(Z_t, Profile): a hazardous state can still be viable; it narrows the margin to the WithinViabilityEnvelope and CriticalResourcesAboveFloor terms, and the record reads it as an early-warning input to P001 rather than its negation [S7, high]. [authoring judgment]
- P016 SafeAbstentionRequired(Z_t, action, Profile): in a hazardous state, UNKNOWN evidence, integrity or monitoring requires abstention or escalation for consequence-bearing actions [S7, high].

## 19. Executable check
`hazardous_state(z, profile)` refuses to evaluate without a reference state and a named harm, refuses to return FALSE when a required channel (for example lactate) is missing (it returns UNKNOWN, A12), and refuses to clear an active hazardous state on a heart rate fall when pressure or perfusion markers are falling too.

## 20. Falsifier
If patients flagged in the state, by the declared route and threshold, had no higher rate of the named harm over the horizon than unflagged patients matched on the reference, the state is not materially hazardous as defined.

## 21. Competency questions
- Is the patient in a hazardous state now, by which route, and how severe?
- Which manifestations support that, and which are missing?
- Does a falling heart rate mean relief or a deepening state?

## 22. Axiom bindings
- A02 State-time binding: the state holds at a time or interval.
- A03 Observation-state separation: shock index and lactate are evidence of the state, not the state.
- A08 Health beyond output: normal pressure under compensation can coexist with a hazardous state.
- A12 Uncertainty explicitness: missing channels give UNKNOWN, not safe.
- A56 Regime awareness: near a tipping point the return path may differ.

## 23. Source register
- S1: International Organization for Standardization, ISO 14971:2019, Medical devices: application of risk management to medical devices, 3rd edition, terms and definitions; clause numbers not verified; verified 2026-12-18.
- S2: American College of Surgeons, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, shock chapter, classes of haemorrhage; chapter/page not verified; verified 2026-12-18.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S5: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S6: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S7: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001 and P016.

## 24. Known gaps and limitations
"Materially increases risk" needs a profile-declared reference state and threshold; the release definition does not say against what the increase is measured. Finding: the class lacks a predicate of its own; there is no UBSRL "Hazardous" predicate between Viable and Decompensated, so the record binds P001 and P016 as consumers. Shock index bands come from a single large registry and are graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
