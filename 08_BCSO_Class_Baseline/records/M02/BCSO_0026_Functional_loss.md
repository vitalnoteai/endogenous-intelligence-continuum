---
id: BCSO:0026
label: Functional loss
module: M02
parent: Quality
constraints: A07, A45
predicates: none
links:
  - BCSOR:028 BCSO:0095 | manifests as: functional loss shows as manifestations
  - BCSOR:037 BCSO:0126 | has severity: functional loss is graded
  - BCSOR:064 BCSO:0078 | maps to: functional loss is the quality side of dysfunction
---
# BCSO:0026 Functional loss

## 1. Identity
ID BCSO:0026, label Functional loss, module M02 Function & State, RC-3.0 parent Quality.
RC-3.0 definition: "Reduction or absence of ability to realize a specified function relative to a reference or required state."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality: the size of the shortfall in ability, relative to a reference. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Functional performance BCSO:0025: the level achieved; loss is the gap from reference.
- Dysfunction BCSO:0078: the abnormal operation; functional loss is its measurable consequence.
- Resource deficit BCSO:0057: shortfall of a resource, which may cause functional loss.

## 4. Necessary conditions
- A specified function.
- A reference or required state.
- Ability below that reference.

## 5. Required attributes
- `function_ref`, `reference` (with population or baseline, A45), `magnitude`, `masked` (whether compensation currently hides it, A07).

## 6. Connections
- is_a Quality (release parent, upper level).
- manifests as (BCSOR:028) BCSO:0095 Manifestation: reduced renal function shows as oliguria.
- has severity (BCSOR:037) BCSO:0126 Severity: KDIGO acute kidney injury stages.
- maps to (BCSOR:064) BCSO:0078 Dysfunction: functional loss quantifies a dysfunction.

## 7. Domain profile bindings
Not warranted: Functional loss is neutral; specific losses (acute kidney injury) carry codes in clinical domain profiles.

## 8. Physiological exemplar
Prerenal loss of kidney function after haemorrhage: reduced renal perfusion lowers glomerular filtration, raising creatinine; KDIGO stage 1 is a creatinine rise of at least 26.5 µmol/L within 48 hours or urine output below 0.5 mL/kg/h for 6 to 12 hours [S1, high].

## 9. Failure and pathophysiology
Loss can be hidden: in compensated haemorrhage, loss of circulating volume is masked by vasoconstriction so pressure looks normal (A07) [S2, high].

## 10. Observables and measurement
Measured as the difference between performance and reference: creatinine rise from baseline, urine output below threshold, reduction in ejection fraction. Without a known baseline, loss must be marked uncertain. [S1, high]

## 11. Temporal behaviour
Losses can be acute (minutes to hours) or chronic; creatinine lags filtration loss by many hours, so early renal loss is underestimated [S1, high].

## 12. Clinical reasoning use
Asking "loss relative to what?" prevents misreading a creatinine that is normal for the population but double this patient's baseline. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: interventions address the underlying dysfunction or its cause, recorded in M06 and M09; functional loss is what they are judged against.

## 14. Non-biological realization
Derating of a transformer due to overheating; identity/reuse. [authoring judgment]

## 15. Mathematical representation
ΔF = F_ref − F(t), or the ratio F(t)/F_ref, with both measured under comparable conditions. [authoring judgment]

## 16. Parameters and ranges
- KDIGO stage 1 creatinine rise within 48 hours | ΔCr | at least 26.5 | µmol/L | [S1, high]
- KDIGO oliguria criterion | UO | below 0.5 for 6 to 12 h | mL/kg/h | [S1, high]

## 17. Computational realization
A derived `Loss` value computed from a performance measurement and a reference with stated population. RT04 refuses subtraction across incompatible conditions; RT05 records a `masked` flag when compensation predicates are true, so loss is not reported as absent. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Functional loss as a source; P002 Compensated's DeficitPersists term reads it indirectly.

## 19. Executable check
`loss(performance, reference)` refuses a reference without a stated population or baseline and refuses to report zero loss when compensation is active and the deficit is unmeasured.

## 20. Falsifier
If the loss measure does not differ between patients with and without the dysfunction it is meant to quantify, it is not measuring that loss.

## 21. Competency questions
- How much function is lost relative to this patient's own baseline?
- Is the loss currently hidden by compensation?

## 22. Axiom bindings
- A07 Compensation distinction: loss may persist while compensation hides it.
- A45 Reference contextuality: the reference names its population.

## 23. Source register
- S1: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO Clinical Practice Guideline for Acute Kidney Injury, Kidney International Supplements 2(1).
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock; page not verified; verified 2026-12-18.

## 24. Known gaps and limitations
The release definition does not say whether loss is measured at rest or under demand, which changes its magnitude.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
