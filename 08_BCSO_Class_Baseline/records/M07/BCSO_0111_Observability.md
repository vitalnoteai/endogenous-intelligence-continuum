---
id: BCSO:0111
label: Observability
module: M07
parent: System quality
constraints: A03, A39
predicates: none
links:
  - BCSOR:018 BCSO:0029 | observability is limited by which sensors are available
  - BCSOR:018 BCSO:0230 | observability is defined over a specified observation interval
  - BCSOR:027 BCSO:0107 | moderated by: noise reduces how well state can be inferred in practice
  - BCSOR:007 BCSO:0017 | observability concerns the state variables to be inferred
---
# BCSO:0111 Observability

## 1. Identity
ID BCSO:0111, label Observability, module M07 Observation & Evidence, RC-3.0 parent System quality.
RC-3.0 definition: "Degree to which relevant internal state can be inferred from available observations over a specified interval and model."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of the system together with its sensors and model. Parent System quality fits, provided the sensor set and model are part of the declared system. [authoring judgment]

## 3. Scope and distinctions
An instance names the state, the observations, the interval and the model: "circulating blood volume is weakly observable from heart rate, blood pressure and lactate over 30 minutes under a lumped circulatory model".
- Sensor BCSO:0029: one source of observations; observability is about what the whole set allows.
- Estimator BCSO:0030: the algorithm that infers state; observability is whether inference is possible at all.
- Uncertainty BCSO:0104: the residual uncertainty after estimation; low observability leaves it large.
- Measurement validity BCSO:0250: whether one measurement measures its property; observability concerns latent state.
- Identifiability (parameters): not a separate BCSO class; observability concerns state, identifiability concerns parameters.

## 4. Necessary conditions
- A declared internal state (state variables).
- A declared set of available observations and a model linking them to the state.
- A specified interval. Change any of the three and observability can change.

## 5. Required attributes
- `state_vars[]` (BCSO:0017), `observations[]` (sensor channels), `model_ref`, `interval` (BCSO:0230), `degree` (Boolean rank condition, or graded via estimation error covariance), `noise_model` (BCSO:0107), `regime` where valid (A39).

## 6. Connections
- is_a System quality (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0029 Sensor: adding an arterial line or cardiac output monitor raises observability of stroke volume.
- constrained by (BCSOR:018) BCSO:0230 Observation window: some states become observable only over time, from trends.
- moderated by (BCSOR:027) BCSO:0107 Noise: a state formally observable may be poorly estimated when noise is large.
- has state variable (BCSOR:007) BCSO:0017 State variable: blood volume, stroke volume, oxygen delivery.

## 7. Domain profile bindings
Not warranted: observability is a control-theoretic property, and no clinical terminology codes it for a patient-sensor-model combination.

## 8. Physiological exemplar
Circulating blood volume and tissue oxygen delivery are not directly measured in the emergency department; they are inferred from heart rate, pressure, shock index, lactate, urine output and the response to fluid [S1, high]. Because compensation holds pressure near normal in early haemorrhage, the volume deficit is poorly observable from pressure alone over a short interval; adding trends, lactate and a fluid challenge raises observability [S1, high] [authoring judgment].

## 9. Failure and pathophysiology
Reasoning fails when an unobservable state is treated as known (the estimator output is read as measurement), when observability shown under one model is assumed under another (A39), and when beta blockade or pacing removes the heart-rate channel without anyone noting that the deficit has become less observable [authoring judgment]. A heart-rate-only effort channel loses observability of compensation failure at phase II, where heart rate falls [S2, moderate].

## 10. Observables and measurement
For linear models, observability is tested by the rank of the observability matrix; in practice it is assessed from the estimator's error covariance or from simulation [S3, high].

## 11. Temporal behaviour
Observability grows with the interval for states that affect observations dynamically, and can fall abruptly when a sensor is lost or a compensatory mechanism masks a channel. [authoring judgment]

## 12. Clinical reasoning use
Question: can the observations we have actually tell us the state we care about, and if not, what would? The error from ignoring the class is false confidence in a hidden state, and failing to add the observation that would reveal it. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: observability changes with sensors and models, not with drugs; adding monitoring is a diagnostic choice recorded elsewhere.

## 14. Non-biological realization
State estimation in an electrical grid, where the placement of phasor measurement units decides which bus voltages are observable. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
For ẋ = Ax + Bu, y = Cx, the system is observable over an interval if rank O = n, where O = [C; CA; …; CA^(n−1)] and n is the state dimension [S3, high]. For stochastic and nonlinear systems, a graded measure such as the trace of the steady-state estimation error covariance is used [S4, high].

## 16. Parameters and ranges
- rank of observability matrix required for linear observability | rank_O | n (state dimension) | count | [S3, high]

## 17. Computational realization
An observability assessment attached to each estimated state in RT06 (event-sourced state store), computed offline for the profile's model and online from the estimator's covariance. RT05 (semantic validator) marks a state UNKNOWN when observability is below the profile floor, rather than presenting an estimate as known. RT08 (planner) can rank diagnostic actions by how much they raise observability. [authoring judgment]

## 18. Predicate roles
No release predicate names Observability. Every predicate that tests latent state (P001 Viable, P002 Compensated, P005 ReserveAdequate) depends on the state being observable enough; low observability drives their terms to UNKNOWN, so the class is an indirect input. [authoring judgment]

## 19. Executable check
`observable(model, sensors, interval)` refuses to certify observability without a declared model, refuses to transfer a result to a different sensor set or model, and refuses to present an estimate of a state below the observability floor as a measured value.

## 20. Falsifier
If a state declared observable from a sensor set could not be estimated to within the declared error by any estimator over the declared interval in practice, the observability claim is wrong for that model and noise level.

## 21. Competency questions
- Can the current observations determine the state that matters for this decision?
- Which additional observation would most raise observability?
- Has a drug, device or compensation removed an observation channel?

## 22. Axiom bindings
- A03 Observation-state separation: observability is the bridge between observations and state; it never makes them identical.
- A39 Model-error allowance: observability is relative to a model, so model inadequacy limits it.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S3: Åström KJ and Murray RM, Feedback Systems: An Introduction for Scientists and Engineers, 2nd edition, Princeton University Press (publisher-authorised text version 24 July 2020, fbswiki.org); chapter 8, Output Feedback, section Observability (page not verified); verified 2026-12-18.
- S4: Kalman RE, 1960, A new approach to linear filtering and prediction problems, Journal of Basic Engineering 82(1):35 to 45.

## 24. Known gaps and limitations
The RC-2.2 core, carried into RC-3.0 has no class for parameter identifiability, which is often the harder problem in physiological models. The parent System quality fits only if sensors and model are inside the declared system; the definition depends on "available observations", which belong to the observer. There is no release relation from observability to the model it is relative to; BCSOR:018 constrained by to Causal model BCSO:0117 would be a stretch for a state-space model.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
