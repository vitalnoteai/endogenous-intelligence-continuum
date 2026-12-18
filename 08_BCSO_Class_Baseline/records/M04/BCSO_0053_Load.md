---
id: BCSO:0053
label: Load
module: M04
parent: Quality
constraints: A02, A53
predicates: none
links:
  - BCSOR:025 BCSO:0069 | contributes to: sustained load accumulates as adaptive burden
  - BCSOR:025 BCSO:0071 | contributes to: load beyond capacity is overload
  - BCSOR:010 BCSO:0029 | sensed by: mechanical load is sensed by stretch receptors
---
# BCSO:0053 Load

## 1. Identity
ID BCSO:0053, label Load, module M04 Resource, Capacity & Reserve, RC-3.0 parent Quality.
RC-3.0 definition: "Realized burden imposed at a given time by demand, disturbance, or internal process on a system component or function, as distinct from burden accumulated over sustained or repeated adaptation."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A time-indexed quality of a component: what it is actually bearing. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Demand BCSO:0052: the requirement; load is the realized burden on a specific component. Test: is it located on a component?
- Utilization BCSO:0054: load as a fraction of capacity.
- Adaptive burden BCSO:0069: the accumulated cost of load over time; load is instantaneous.
- Overload BCSO:0071: load beyond capacity or tolerance.
- Stressor BCSO:0062: the cause; load is what it imposes.

## 4. Necessary conditions
- A loaded component or function.
- A realized, not merely required, burden at a time.

## 5. Required attributes
- `component_ref`, `kind` (pressure, volume, metabolic, work), `value` with unit, `time` (A02), `scale` (A53), `source` (demand, disturbance, internal).

## 6. Connections
- is_a Quality (release parent, upper level).
- contributes to (BCSOR:025) BCSO:0069 Adaptive burden: sustained tachycardia under load adds to myocardial burden.
- contributes to (BCSOR:025) BCSO:0071 Overload: myocardial oxygen demand beyond coronary supply is overload.
- sensed by (BCSOR:010) BCSO:0029 Sensor: atrial and ventricular stretch, and arterial baroreceptors, sense volume and pressure load.

## 7. Domain profile bindings
Not warranted: Load is a neutral quality; preload, afterload and wall stress are coded in a cardiovascular domain profile, not this class.

## 8. Physiological exemplar
The left ventricle bears preload (end-diastolic volume or stretch) and afterload (the wall stress it must develop to eject), with wall stress approximated by the Laplace relation, pressure times radius divided by twice wall thickness [S1, high]. In haemorrhage, tachycardia and contractility rise to hold output, increasing myocardial oxygen load while diastolic coronary perfusion time shortens [S1, high].

## 9. Failure and pathophysiology
Load beyond capacity causes overload: in a patient with coronary disease, the tachycardia of haemorrhage can produce demand ischaemia [S1, high]. Reasoning fails when load on one component is inferred from whole-body measures without an aggregation rule (A53). [authoring judgment]

## 10. Observables and measurement
Rate-pressure product (heart rate times systolic pressure, mmHg/min) as a proxy for myocardial oxygen load; natriuretic peptides released with ventricular wall stretch (ng/L) [S1, high] [S2, moderate].

## 11. Temporal behaviour
Load changes beat to beat with pressure and volume; sustained load over hours to days drives burden and remodelling. [authoring judgment]

## 12. Clinical reasoning use
"Which component is carrying the strain?" A bleeding patient's normal pressure is bought by a heart working harder; in an older patient that load may be the next failure. Ignoring load locates all risk in volume loss. [authoring judgment]

## 13. Intervention and pharmacological evidence
Reducing heart rate and afterload lowers myocardial oxygen load; in haemorrhage the load is instead lowered by restoring volume, so that compensatory tachycardia is no longer needed [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Current carried by a transmission line relative to its thermal rating [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
L_c(t) for component c in units of its loading quantity; wall stress σ = P·r/(2h); cumulative load ∫ L_c(τ) dτ feeds burden.

## 16. Parameters and ranges
- rate-pressure product at rest, adult | RPP | about 6000 to 10000 | mmHg/min | [authoring judgment]
- normal resting heart rate, adult | HR | 60 to 100 | beats/min | [S1, high]

## 17. Computational realization
A `Load` value per component in RT06 (event-sourced state store); RT05 (semantic validator) compares it with the component's capacity to flag overload and with its history to compute burden; RT04 (type and unit checker) refuses aggregation across components without a declared rule. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate reads Load directly; it reaches P003 only through the BurdenAboveCeiling term owned by Adaptive burden BCSO:0069.

## 19. Executable check
`load(component, t)` refuses a load without a component, unit or time, and refuses a whole-body value assigned to a single component without an aggregation rule.

## 20. Falsifier
If a declared load measure rises without any change in that component's energy use, stress or eventual burden, it is not measuring load on that component.

## 21. Competency questions
- Which component is bearing the burden of compensation now?
- Is load on the heart approaching its capacity?

## 22. Axiom bindings
- A02 State-time binding: load is asserted at a time.
- A53 Scale binding: load is located on a component at a declared scale.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, cardiac muscle, coronary circulation and haemorrhage chapters (chapter/page not verified); verified 2026-12-18.
- S2: Ponikowski P et al., 2016, 2016 ESC Guidelines for the diagnosis and treatment of acute and chronic heart failure, European Heart Journal 37(27):2129-2200, doi:10.1093/eurheartj/ehw128; verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C083 made load the burden realized at a given time and left burden accumulated over sustained or repeated adaptation with Adaptive burden BCSO:0069, so the separation this record drew is now stated in the release. The rate-pressure product range is authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
