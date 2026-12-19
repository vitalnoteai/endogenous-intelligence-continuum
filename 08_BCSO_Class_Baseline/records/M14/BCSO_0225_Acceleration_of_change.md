---
id: BCSO:0225
label: Acceleration of change
module: M14
parent: Quality
constraints: A12, A39, A56
predicates: none
links:
  - BCSOR:011 BCSO:0030 | estimated by: second derivatives from data need a declared estimator
  - BCSOR:018 BCSO:0230 | constrained by: at least three points in a declared window are needed
  - BCSOR:032 BCSO:0104 | has uncertainty: double differencing amplifies measurement noise
  - BCSOR:029 BCSO:0113 | evidence for: an accelerating fall supports a hypothesis of failing compensation
---
# BCSO:0225 Acceleration of change

## 1. Identity
ID BCSO:0225, label Acceleration of change, module M14 Temporal Semantics, RC-3.0 parent Quality.
RC-3.0 definition: "Change in rate of change over time, used where second-order dynamics are decision-relevant."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality: the second time derivative of a quantity. Parent Quality fits. The release definition adds a use condition ("where second-order dynamics are decision-relevant"), so an instance should only be minted when it changes a decision. [authoring judgment]

## 3. Scope and distinctions
An instance names a quantity, its acceleration with unit (quantity per time squared, or rate change per interval), the window, and the decision it informs. "Systolic pressure falling faster each 5 minutes after an hour of stability" is one.
- Rate of change BCSO:0224: first order; acceleration is the change in that rate.
- Trend BCSO:0223: direction and pattern; "accelerating" is one trend pattern, and acceleration is its quantity.
- Tipping point BCSO:0285 and Regime shift BCSO:0287: thresholds and transitions; acceleration can accompany them but does not define them.

## 4. Necessary conditions
- A rate of change that itself changes.
- Enough samples to estimate a second difference (at least three points).
- A decision whose choice depends on it (the release use condition).

## 5. Required attributes
- `quantity_ref`, `value`, `unit`, `window_ref`, `estimator`, `uncertainty`, `decision_ref`.

## 6. Connections
- is_a Quality (release parent, upper level).
- estimated by (BCSOR:011) BCSO:0030 Estimator: smoothing filter or quadratic fit, not raw double differences.
- constrained by (BCSOR:018) BCSO:0230 Observation window: a window too short gives noise; too long blurs the change.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the variance of a second difference is several times that of a single reading.
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: a pressure fall that steepens after a plateau supports exhausting compensation.

## 7. Domain profile bindings
Not warranted: second derivatives of physiological variables have no established external codes and are computed per profile.

## 8. Physiological exemplar
In progressive haemorrhage, arterial pressure is held near baseline while compensation works and then falls steeply once losses exceed roughly 30 percent of blood volume; the pressure-volume relation is nonlinear, so the rate of fall accelerates [S1, high] [S2, moderate]. That acceleration, not the absolute value, marks the end of the compensated plateau. [authoring judgment]

## 9. Failure and pathophysiology
The main failure is noise: double differencing of intermittent cuff pressures produces large spurious accelerations [authoring judgment]. A second failure is expecting acceleration to warn of every transition: critical transitions are often preceded by slower recovery from small perturbations and rising variance (critical slowing down) rather than by visible acceleration [S3, moderate].

## 10. Observables and measurement
Computed from dense, low-noise series: arterial line pressure, continuous cardiac output, end-tidal CO2. Needs smoothing before differencing; not reliable from 5-minute cuff readings. [authoring judgment]

## 11. Temporal behaviour
Transient by nature: large near inflections and transitions, near zero on plateaus and steady trends. [authoring judgment]

## 12. Clinical reasoning use
Question: is the deterioration speeding up, so that the time to a critical threshold is shorter than linear projection suggests? The error from ignoring it is a linear projection that predicts more time than remains [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: no intervention targets a second derivative; acceleration only informs the urgency of interventions recorded elsewhere.

## 14. Non-biological realization
Jerk and acceleration limits in motion control, and acceleration of error-rate growth used to trigger automatic rollback in a deployment pipeline. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
a(t) = d²x/dt². From equally spaced samples: â = (x_{i+1} − 2x_i + x_{i−1}) / Δt², with variance about 6σ_x² / Δt⁴; preferred estimate from the quadratic term of a local polynomial fit. Time to threshold θ with constant acceleration solves x + r·τ + ½a·τ² = θ. [authoring judgment]

## 16. Parameters and ranges
- blood loss beyond which arterial pressure typically falls steeply | L_fall | about 30 | percent of blood volume | [S1, high]

## 17. Computational realization
An `Acceleration` value {quantity_ref, value, unit, window_ref, estimator, uncertainty, decision_ref}. RT05 computes it only for variables with dense sampling and a declared decision use, and passes it to time-to-threshold projection. When uncertainty exceeds the value, it returns UNKNOWN, not zero (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Acceleration of change in its release source basis or takes a second derivative as an argument.

## 19. Executable check
`validate_acceleration(a)` requires at least three samples, a smoothing estimator, and a linked decision. It refuses an estimate from raw double differences of intermittent samples, refuses an instance with no decision reference (the release use condition), and returns UNKNOWN when the uncertainty bound includes zero.

## 20. Falsifier
If, in dense haemorrhage recordings, time-to-hypotension projections using acceleration were no more accurate than linear projections, the record's claim that second-order dynamics are decision-relevant here would fail.

## 21. Competency questions
- Is the rate of deterioration itself increasing?
- Is the acceleration estimate larger than its uncertainty?
- How much sooner is the threshold reached than a linear projection says?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a noisy acceleration is UNKNOWN, not zero.
- A39 Model-error allowance: second-order projections are model-bound and need an inadequacy term.
- A56 Regime awareness: acceleration near a regime boundary signals that local linear dynamics no longer hold.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage (chapter/page not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: Scheffer M et al., 2009, Early-warning signals for critical transitions, Nature 461(7260), 53 to 59.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the definition embeds a use condition ("used where ... decision-relevant") inside a Quality, mixing what the quality is with when it should be recorded; the record treats the use condition as an instantiation gate. No validated acceleration thresholds for haemorrhage exist that this record could cite.
Source check 2026-12-18: the linear-projection error in field 12 is not an ATLS (S1) statement; the S1 citation there was dropped.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
