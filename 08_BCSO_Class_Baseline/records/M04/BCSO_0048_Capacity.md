---
id: BCSO:0048
label: Capacity
module: M04
parent: Quality
constraints: A01, A43, A53
predicates: none
links:
  - BCSOR:066 BCSO:0213 | has boundary condition: a capacity value holds only under its declared conditions and horizon
  - BCSOR:096 BCSO:0278 | decomposed by: system capacity is decomposed into component capacities by a declared rule
  - BCSOR:079 BCSO:0242 | has unit: capacity is a rate or amount with a unit
  - BCSOR:027 BCSO:0064 | moderated by: training, disease and adaptation change capacity
---
# BCSO:0048 Capacity

## 1. Identity
ID BCSO:0048, label Capacity, module M04 Resource, Capacity & Reserve, RC-3.0 parent Quality.
RC-3.0 definition: "Maximum or feasible rate/amount of function or work achievable under declared conditions and time horizon."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a system or component: a dispositional ceiling, realized only when the system is driven to it. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the maximum rate or amount of a declared function, under declared conditions: maximal cardiac output during upright exercise, maximal oxygen uptake, maximal oxygen extraction.
- Available capacity BCSO:0049: what is left after commitments and losses; capacity is the ceiling before them.
- Reserve capacity BCSO:0050: accessible capability beyond current demand; reserve = available minus demand, within a horizon.
- Functional performance BCSO:0025: what the system is achieving now. Test: is it observed at rest or only at the limit?
- Resource BCSO:0046: a quantity held; capacity is a ceiling on a rate.
- Saturation BCSO:0072: the state of operating at capacity.

## 4. Necessary conditions
- A declared function or work rate. Capacity of nothing in particular is undefined.
- Declared conditions (posture, temperature, drugs, preload) and a time horizon. Five-second peak and one-hour sustainable capacity differ.

## 5. Required attributes
- `function_ref`, `value` with `unit` (A43), `conditions`, `horizon`, `scale` (A53), `method` (measured at maximal test, estimated, or modelled), `time` of determination.

## 6. Connections
- is_a Quality (release parent, upper level).
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: maximal cardiac output measured supine, warm and unmedicated does not hold under beta blockade or hypovolaemia.
- decomposed by (BCSOR:096) BCSO:0278 Decomposition rule: whole-body oxygen transport capacity is decomposed along the cascade (ventilation, diffusion, cardiac output, haemoglobin, extraction).
- has unit (BCSOR:079) BCSO:0242 Unit of measure: L/min, mL/kg/min.
- moderated by (BCSOR:027) BCSO:0064 Adaptation: endurance training raises maximal stroke volume and cardiac output.
- Incoming: Controller BCSO:0031, Interface BCSO:0006, Bottleneck BCSO:0058, Available capacity BCSO:0049 and Replenishment BCSO:0056 are constrained by capacity (BCSOR:018).

## 7. Domain profile bindings
Not warranted: Capacity is a neutral quality; specific capacities such as maximal oxygen uptake are coded as observables in a physiology or exercise profile.

## 8. Physiological exemplar
Cardiac output rises from about 5 L/min at rest to about 20 to 25 L/min at maximal exercise in a healthy young adult, a cardiac reserve of about 300 to 400 percent, and higher in trained athletes [S1, high]. Maximal oxygen uptake in untrained young adults is commonly about 35 to 45 mL/kg/min [authoring judgment]. In healthy people maximal oxygen uptake is limited mainly by oxygen delivery, that is by cardiac output capacity [S2, moderate].

## 9. Failure and pathophysiology
Capacity falls with heart failure (reduced maximal stroke volume), with chronotropic incompetence or beta blockade, and functionally with hypovolaemia, because the Frank-Starling curve cannot be climbed without preload [S1, high]. Reasoning fails when a capacity measured under one set of conditions is applied under another (A01). [authoring judgment]

## 10. Observables and measurement
Maximal oxygen uptake by cardiopulmonary exercise testing (mL/kg/min), maximal cardiac output by thermodilution or Fick during exercise (L/min). Acutely ill patients cannot be tested to maximum, so capacity is usually estimated rather than measured [authoring judgment].

## 11. Temporal behaviour
Capacity changes slowly with training or disease (weeks to years) and quickly with conditions such as preload loss or drugs (minutes) [S1, high]. The same system has a higher short-horizon than long-horizon capacity. [authoring judgment]

## 12. Clinical reasoning use
"How much could this system do if pushed?" Preoperative exercise capacity is used to anticipate how well a patient will meet the oxygen demand of major surgery. Ignoring the declared conditions makes a resting capacity estimate look adequate in a patient who will be bleeding and beta-blocked. [authoring judgment]

## 13. Intervention and pharmacological evidence
Inotropes such as dobutamine raise achievable cardiac output in a failing ventricle; beta blockers lower maximal heart rate and therefore maximal cardiac output [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
The rated generation capacity of a power plant, or the throughput limit of a network link [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
C = sup over admissible inputs u ∈ U(conditions) of the function rate f(u) over horizon H. For a serial chain of stages i, the end-to-end capacity is bounded by min_i C_i (the decomposition rule).

## 16. Parameters and ranges
- resting cardiac output, adult | Q_rest | 4 to 6 | L/min | [S1, high]
- maximal cardiac output, healthy young adult | Q_max | about 20 to 25 | L/min | [S1, high]
- cardiac reserve, young adult | CR | about 300 to 400 | percent above rest | [S1, high]
- maximal oxygen uptake, untrained young adult | VO2max | about 35 to 45 | mL/kg/min | [authoring judgment]

## 17. Computational realization
A `Capacity` value attached to a function or component: `{function_ref, value, unit, conditions, horizon, scale, method}`. RT04 (type and unit checker) enforces unit compatibility (A43); RT05 (semantic validator) refuses using a capacity outside its declared conditions; RT08 (planner) uses capacity as an upper bound when evaluating feasible actions. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes Capacity directly; it enters predicates only through reserve and available capacity, which are bound in BCSO:0050 and BCSO:0049.

## 19. Executable check
`capacity(function, conditions, horizon)` returns value and unit. It refuses a value without conditions or horizon, a value below current measured performance under the same conditions, and comparison with a demand in incompatible units.

## 20. Falsifier
If the system is observed sustaining a rate above the declared capacity under the same conditions and horizon, the capacity value is wrong.

## 21. Competency questions
- What is the maximal achievable cardiac output for this patient under current conditions?
- Under which conditions was this capacity determined, and do they still hold?

## 22. Axiom bindings
- A01 Contextualized identity: capacity holds only under declared conditions and horizon.
- A43 Unit compatibility: capacity is compared with demand and load only in compatible units.
- A53 Scale binding: organ, organism and service capacities differ and must be declared.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, cardiac output and exercise chapters (chapter/page not verified); verified 2026-12-18.
- S2: Bassett DR Jr and Howley ET, 2000, Limiting factors for maximum oxygen uptake and determinants of endurance performance, Medicine and Science in Sports and Exercise 32(1):70-84, doi:10.1097/00005768-200001000-00012; verified 2026-12-18.

## 24. Known gaps and limitations
"Maximum or feasible" covers two different things: the absolute ceiling and a feasible level under constraints. The record treats feasible as capacity under declared conditions; a profile may need both. Capacity in critically ill patients is almost never measured.
Source check 2026-12-18: S2 (Bassett and Howley 2000) supports oxygen delivery as the main limit on VO2max but gives no untrained VO2max range or statement about acutely ill patients; those claims are now authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
