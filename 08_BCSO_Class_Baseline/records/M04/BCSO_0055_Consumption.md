---
id: BCSO:0055
label: Consumption
module: M04
parent: Process
constraints: A02, A37
predicates: none
links:
  - BCSOR:015 BCSO:0046 | consumes: consumption is the use of a declared resource
  - BCSOR:023 BCSO:0047 | depletes: consumption without matching supply depletes the pool
  - BCSOR:073 BCSO:0224 | changes at rate: consumption has a rate that can change
  - BCSOR:025 BCSO:0057 | contributes to: consumption exceeding supply contributes to a deficit
---
# BCSO:0055 Consumption

## 1. Identity
ID BCSO:0055, label Consumption, module M04 Resource, Capacity & Reserve, RC-3.0 parent Process.
RC-3.0 definition: "Use or depletion of a resource during system activity."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a process in which system activity uses a resource: mitochondrial oxygen consumption, consumption of clotting factors at a wound, glucose use by the brain.
- Loss (not a BCSO class): resource leaving the system without being used, as blood leaves a vessel in haemorrhage. Test: was the resource used by a system process, or did it cross the boundary? Haemorrhage is loss, not consumption; this class covers it only in the broad "depletion" sense of the definition (field 24).
- Demand BCSO:0052: the requirement; consumption is what actually happens.
- Replenishment BCSO:0056: the opposite flow.
- Load BCSO:0053: burden on a component; consumption is resource flow.

## 4. Necessary conditions
- A declared resource.
- A system activity that uses it, over an interval.

## 5. Required attributes
- `resource_ref`, `consuming_process_ref`, `rate` with unit, `interval` (A02), `scale` (A37), `measured_or_estimated`.

## 6. Connections
- is_a Process (release parent, upper level).
- consumes (BCSOR:015) BCSO:0046 Resource: oxygen, glucose, fibrinogen.
- depletes (BCSOR:023) BCSO:0047 Resource pool: fibrinogen consumed at wound sites depletes the plasma fibrinogen pool.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change: oxygen consumption rises with shivering and falls when supply-limited.
- contributes to (BCSOR:025) BCSO:0057 Resource deficit: when clotting factor consumption outpaces synthesis, a deficit develops.

## 7. Domain profile bindings
Not warranted: Consumption is a general process class; oxygen uptake and similar measures carry codes in physiology domain profiles, not here.

## 8. Physiological exemplar
Whole-body oxygen consumption at rest is about 250 mL/min, calculated by the Fick principle as cardiac output times the arteriovenous oxygen content difference [S1, high]. In major trauma, clotting factors and platelets are consumed at sites of injury and fibrinogen falls early; acute traumatic coagulopathy is present on arrival in roughly a quarter of severely injured patients [S2, moderate] [S3, moderate].

## 9. Failure and pathophysiology
When oxygen delivery falls below a critical level, consumption becomes supply-dependent and anaerobic metabolism raises lactate [S1, high]. Consumptive coagulopathy depletes the factors needed to stop the bleed that caused it [S2, moderate].

## 10. Observables and measurement
Oxygen consumption by Fick or indirect calorimetry (mL/min); fibrinogen by Clauss assay (g/L) and viscoelastic tests; consumption is usually inferred from falling levels rather than measured directly [S1, high] [S2, moderate].

## 11. Temporal behaviour
Oxygen consumption is continuous and changes within minutes; clotting factor consumption is concentrated in the first hours after injury [S2, moderate].

## 12. Clinical reasoning use
"What is being used up, and faster than it is made?" Distinguishing consumption from loss and dilution decides treatment: a consumed factor needs replacement, a diluted one needs less crystalloid, a lost one needs haemostasis. Ignoring the distinction mis-targets therapy. [authoring judgment]

## 13. Intervention and pharmacological evidence
Tranexamic acid inhibits fibrinolysis; in the CRASH-2 trial of bleeding trauma patients it reduced all-cause mortality, 14.5 versus 16.0 percent [Evidence: RCT] [S4, high]. Guidelines recommend fibrinogen replacement when plasma fibrinogen falls to about 1.5 g/L or below in major haemorrhage [Evidence: guideline] [S5, moderate].

## 14. Non-biological realization
Fuel burn by a generator, or energy draw by a data centre [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
A flow c(t) ≥ 0 out of a stock R: dR/dt = s(t) − c(t). For oxygen, VO2 = Q × (CaO2 − CvO2) by the Fick principle [S1, high].

## 16. Parameters and ranges
- resting whole-body oxygen consumption | VO2 | about 200 to 300 | mL/min | [S1, high]
- fibrinogen level prompting replacement in major haemorrhage | Fib_trig | about 1.5 | g/L | [S5, moderate]

## 17. Computational realization
A `Flow` record `{resource_ref, process_ref, rate, unit, interval, scale}` appended as events in RT06 (event-sourced state store), which integrates flows into pool sizes. RT05 (semantic validator) refuses a consumption of an undeclared resource; RT04 (type and unit checker) refuses summing flows of different units. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Consumption; its effect reaches P001 only as falling resource levels in the pools it depletes.

## 19. Executable check
`consume(resource, process, rate, interval)` refuses a negative rate, a rate without unit or interval, and a consumption that would drive the pool below zero.

## 20. Falsifier
If a declared consumption flow is stopped and the pool's decline is unchanged, the flow was not the cause of depletion.

## 21. Competency questions
- Which resources are being consumed faster than they are replenished?
- Is the fall in fibrinogen due to consumption, loss or dilution?

## 22. Axiom bindings
- A02 State-time binding: consumption is stated over an interval.
- A37 Multi-scale consistency: whole-body oxygen consumption is not projected to a single organ without a decomposition model.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, oxygen transport and metabolism chapters (chapter/page not verified); verified 2026-12-18.
- S2: Hess JR et al., 2008, The coagulopathy of trauma: a review of mechanisms, Journal of Trauma 65(4):748-754, doi:10.1097/TA.0b013e3181877a9c; verified 2026-12-18.
- S3: Brohi K et al., 2003, Acute traumatic coagulopathy, Journal of Trauma 54(6):1127-1130, doi:10.1097/01.TA.0000069184.82147.06; verified 2026-12-18.
- S4: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734).
- S5: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: "use or depletion" merges use by system activity with depletion by loss or dilution, which have different treatments; a profile should tag the mechanism. The RC-2.2 core, carried into RC-3.0 has no class or relation for resource loss across the boundary as distinct from consumption.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
