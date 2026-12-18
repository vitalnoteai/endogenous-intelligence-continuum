---
id: BCSO:0223
label: Trend
module: M14
parent: Information content entity
constraints: A03, A12, A15
predicates: P003
links:
  - BCSOR:018 BCSO:0230 | constrained by: a trend is defined only over its observation window
  - BCSOR:073 BCSO:0224 | changes at rate: the slope of the trend is a rate of change
  - BCSOR:032 BCSO:0104 | has uncertainty: noise and sparse sampling can mimic or hide a trend
  - BCSOR:029 BCSO:0113 | evidence for: a sustained adverse trend supports a hypothesis of ongoing loss
---
# BCSO:0223 Trend

## 1. Identity
ID BCSO:0223, label Trend, module M14 Temporal Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "Direction and pattern of change in a variable or state over a specified interval."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a summary derived from a series of observations, not a quality of the patient. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a variable, an interval, a direction (rising, falling, flat) and a pattern (linear, accelerating, oscillating, step). "Lactate falling from 6.1 to 3.0 mmol/L over 4 hours" is one.
- Rate of change BCSO:0224: a quantity (units per time); trend is the qualitative direction and pattern, of which slope is one feature.
- Acceleration of change BCSO:0225: second-order change; one possible trend pattern.
- Trajectory BCSO:0022: the full multivariable path; a trend summarises one variable.
- Persistence BCSO:0226: whether a state stays present; a trend can persist or reverse.
- Tolerance BCSO:0076: a falling response with an established mechanism; without the mechanism it is only a trend.

## 4. Necessary conditions
- A variable observed at least twice (in practice three or more points to show a pattern).
- A specified interval.
- A direction that exceeds measurement noise; otherwise the trend is "indeterminate", not "flat".

## 5. Required attributes
- `variable_ref`, `window_ref`, `direction`, `pattern`, `slope` with unit, `n_points`, `noise_model`, `method` (endpoint difference, regression, smoothing).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0230 Observation window: the same lactate series can show a rise over one hour and a fall over six.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change: lactate clearance as percent per hour.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: two cuff pressures 5 mmHg apart are within measurement error.
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: a rising shock index over 20 minutes supports ongoing bleeding (a hypothesis, not a diagnosis).
- Incoming: Trajectory BCSO:0022, Safety margin BCSO:0060 and Tolerance BCSO:0076 have trends (BCSOR:072).

## 7. Domain profile bindings
Not warranted: trend is a derived summary of any variable and has no clean external code independent of the variable trended.

## 8. Physiological exemplar
Serial lactate after injury: in a trauma cohort, patients whose lactate normalised within 24 hours all survived, and survival fell steeply the longer normalisation took [S1, moderate]. In haemorrhage, a rising heart rate and narrowing pulse pressure trend precede a fall in systolic pressure [S2, high].

## 9. Failure and pathophysiology
The known lesson from the haemorrhage case test: a falling heart rate is a trend, not a recovery. At about 30 percent blood loss, phase II sympathoinhibition can make heart rate fall while pressure collapses [S3, moderate]. A trend must be read with the other variables, never alone. Other failures: trends drawn across a change of measurement method (cuff to arterial line), and regression to the mean after an extreme first value. [authoring judgment]

## 10. Observables and measurement
Any repeated observation: vital signs (beats/min, mmHg), lactate (mmol/L), haemoglobin (g/dL), shock index (dimensionless). Reliability depends on sampling interval, measurement noise, and whether the method is constant [authoring judgment].

## 11. Temporal behaviour
A trend exists only over its window; it is recomputed as data arrive and can reverse. Short windows are fast but noisy; long windows are stable but late. [authoring judgment]

## 12. Clinical reasoning use
Question: is this variable getting better or worse, and is the change real? The error from ignoring trend is reassurance from a single normal value while the series is deteriorating, or alarm from a single abnormal value in a stable series [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: a trend informs whether interventions are working but is not itself acted on by any drug or procedure.

## 14. Non-biological realization
Capacity-planning trend on disk usage or queue length, with a declared window and smoothing method. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For samples (t_i, x_i) in window W: slope β from least squares x_i = α + β t_i + ε_i; direction = sign(β) if |β| exceeds its confidence bound, else indeterminate. Pattern adds curvature (a quadratic term) or periodicity tests. [authoring judgment]

## 16. Parameters and ranges
- lactate normalisation horizon associated with survival in trauma | T_lac | 24 | h | [S1, moderate]

## 17. Computational realization
A `Trend` object {variable_ref, window_ref, direction, pattern, slope, n, method, uncertainty}. RT05 computes it and feeds it to P003's AdverseSustainabilityTrend term and to deterioration alerts. A falling heart-rate trend is passed to the decompensation check together with pressure and perfusion, never as relief on its own. [authoring judgment]

## 18. Predicate roles
- P003 StrainedCompensation(Z_t, Profile): input. Trend supplies the AdverseSustainabilityTrend disjunct, the direction and pattern of a declared sustainability variable over its window, which with Compensated and ControlEffortAboveBaseline makes the compensation strained [S4, high]. P003 names this class in its source basis. The predicate's definition also holds that control effort is assessed on profile-named channels rather than a single proxy, and that a fall in an effort proxy at a step where Decompensated is TRUE is not to be read as strain resolving, so a falling effort trend is passed to the predicate with the decompensation test, never on its own [S4, high].

## 19. Executable check
`validate_trend(tr)` requires a window, at least the declared minimum number of points, a method, and a constant measurement procedure across the window. It refuses a direction when the slope is within its uncertainty (returns indeterminate), refuses a trend spanning a method change without adjustment, and refuses to label a falling heart rate as improvement without concurrent pressure and perfusion data.

## 20. Falsifier
If, in a haemorrhage dataset, heart-rate trend alone classified recovery and decompensation as accurately as heart rate combined with pressure and perfusion, the record's multi-variable requirement would be unnecessary.

## 21. Competency questions
- Is this variable rising, falling, flat or indeterminate over the stated window?
- Is the trend larger than the measurement noise?
- Does a falling heart rate mean relief or phase II decompensation?

## 22. Axiom bindings
- A03 Observation-state separation: a trend summarises observations, not the underlying state.
- A12 Uncertainty explicitness: an indeterminate trend must not be reported as flat or normal.
- A15 Association non-equivalence: parallel trends in two variables do not entail causation.

## 23. Source register
- S1: Abramson D et al., 1993, Lactate clearance and survival following injury, Journal of Trauma 35(4), 584 to 589.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: BCSO-UBSRL RC-3.0 release, UBSRL_predicates_v3.0.csv, P003.

## 24. Known gaps and limitations
RC-3.0 C004 added BCSO:0223 to P003's source basis, so the class that supplies the AdverseSustainabilityTrend term is now formally bound and the gap this record recorded is closed. Minimum point counts and noise models are left to profiles.
Source check 2026-12-18: the trend-reliability statement in field 10 is not supported by ATLS (S2) and now rests on authoring judgment only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
