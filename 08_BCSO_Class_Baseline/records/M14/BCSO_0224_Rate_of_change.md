---
id: BCSO:0224
label: Rate of change
module: M14
parent: Quality
constraints: A03, A34, A43
predicates: none
links:
  - BCSOR:018 BCSO:0230 | constrained by: a rate is defined over a stated interval or model
  - BCSOR:011 BCSO:0030 | estimated by: a rate from noisy samples needs a declared estimator
  - BCSOR:079 BCSO:0242 | has unit: a rate carries a quantity unit per time unit
---
# BCSO:0224 Rate of change

## 1. Identity
ID BCSO:0224, label Rate of change, module M14 Temporal Semantics, RC-3.0 parent Quality.
RC-3.0 definition: "Change in a quantity per unit time over a specified interval or model."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a changing quantity: its first time derivative or finite difference. Parent Quality fits for the true rate; the estimated rate in a record is an information artifact about it. [authoring judgment]

## 3. Scope and distinctions
An instance names a quantity, its rate with unit per time, and the interval or model used. Blood loss of 100 mL/min, haemoglobin falling 1 g/dL per hour, lactate falling 20 percent per hour are instances.
- Trend BCSO:0223: direction and pattern; rate is the magnitude.
- Acceleration of change BCSO:0225: change in the rate.
- Time constant BCSO:0228: a model parameter that sets the rate of a first-order response; the rate varies over the response while τ does not.
- Consumption BCSO:0055: a process that has a rate; the rate is a quality of it.

## 4. Necessary conditions
- A quantity with a unit.
- A time base: interval endpoints or a model.
- A change in the quantity over that base.

## 5. Required attributes
- `quantity_ref`, `value`, `unit` (quantity unit per time unit), `interval` or `model_ref`, `estimator`, `uncertainty`.

## 6. Connections
- is_a Quality (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0230 Observation window: a rate over 5 minutes and over 1 hour differ.
- estimated by (BCSOR:011) BCSO:0030 Estimator: finite difference, regression slope or filter.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: mL/min, g/dL per h, mmHg per min.
- Incoming: Trajectory BCSO:0022, Consumption BCSO:0055 and Perturbation BCSO:0061 change at rate (BCSOR:073); Trend BCSO:0223 has its slope here.

## 7. Domain profile bindings
Not warranted: a rate is a derived quantity whose code depends on the quantity it differentiates, so no neutral external code applies.

## 8. Physiological exemplar
The rate of blood loss, not only the volume, governs the response: the same volume lost quickly overwhelms compensation that a slow loss allows time to mobilise, including transcapillary refill over hours [S1, high]. Haemoglobin concentration is a poor early measure of the rate of bleeding, because it falls only as haemodilution proceeds over hours [S2, high].

## 9. Failure and pathophysiology
Reasoning fails when a slow-reacting marker's rate is read as the rate of the underlying process (stable haemoglobin early in brisk bleeding), when finite differences on noisy, sparse samples are taken as true derivatives, and when rates in incompatible units are compared [S2, high] [authoring judgment].

## 10. Observables and measurement
Estimated from repeated measurements or direct flow measurement: drain output (mL/h), infusion and urine output rates (mL/kg/h), vital sign slopes. Accuracy falls as sampling becomes sparse relative to the dynamics; differentiation amplifies noise. [authoring judgment]

## 11. Temporal behaviour
Defined at an instant in a model or over an interval in data; varies over a response and changes sign at extrema. [authoring judgment]

## 12. Clinical reasoning use
Question: how fast is this changing, and is the speed outrunning the response? Rapid drain output after surgery, or a fast-rising shock index, triggers escalation even before thresholds are crossed [authoring judgment]. The error from ignoring rate is waiting for a threshold that a fast process will cross too late to act.

## 13. Intervention and pharmacological evidence
Not warranted: interventions alter the rate of the underlying process, and their evidence belongs to those process and intervention records rather than to the rate as such.

## 14. Non-biological realization
Request rate or error rate per second in a web service, computed over a sliding window with a declared estimator. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Model: r(t) = dx/dt. Data: r̂ = (x(t₂) − x(t₁)) / (t₂ − t₁), or the regression slope over a window. With measurement error σ_x and spacing Δt, the endpoint estimate has error about √2·σ_x / Δt. [authoring judgment]

## 16. Parameters and ranges
Not warranted: plausible rates depend entirely on the quantity being differentiated, so no neutral range applies to the class.

## 17. Computational realization
A `RateOfChange` value {quantity_ref, value, unit, interval or model, estimator, uncertainty}. RT05 computes it and checks units (A43); RT04 uses it to project time to a resource floor; RT07 flags rates whose uncertainty exceeds their magnitude. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Rate of change in its release source basis or takes a rate as a named argument.

## 19. Executable check
`validate_rate(r)` requires a unit of the form quantity per time, an interval or model, and an estimator. It refuses comparison of rates with incompatible units (A43), refuses an endpoint rate from samples spaced closer than the measurement error allows, and refuses to use haemoglobin slope alone as the rate of bleeding in the first hours.

## 20. Falsifier
If haemoglobin slope in the first hour after injury tracked measured blood loss rate closely across a validated cohort, the record's caution about lagging markers would be wrong for that profile.

## 21. Competency questions
- How fast is this quantity changing, in what unit, over what interval?
- Is the estimated rate larger than its uncertainty?
- Is the marker fast enough to reflect the rate of the underlying process?

## 22. Axiom bindings
- A03 Observation-state separation: the rate of a marker is not the rate of the state it reflects.
- A34 Semantic determinacy: a rate needs declared units and value domain.
- A43 Unit compatibility: rates must have compatible units before comparison.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; circulatory shock and capillary fluid exchange (chapter/page not verified); verified 2026-12-18.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
The parent Quality fits the true derivative, but every computed instance is an estimate (an information artifact); the RC-2.2 core, carried into RC-3.0 does not distinguish the two. Estimator choice and minimum sampling are left to profiles.
Source check 2026-12-18: the drain-output and shock-index escalation example in field 12 is not supported by ATLS (S2) and is now marked authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
