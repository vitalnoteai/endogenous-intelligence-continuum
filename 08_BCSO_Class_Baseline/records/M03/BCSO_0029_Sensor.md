---
id: BCSO:0029
label: Sensor
module: M03
parent: Functional entity
constraints: A03, A44
predicates: none
links:
  - BCSOR:014 BCSO:0031 | feeds back to: a sensor sends state information to a controller
  - BCSOR:083 BCSO:0248 | has calibration state: a sensor has a calibration state
  - BCSOR:074 BCSO:0239 | observes: a sensor observes an observable property
  - BCSOR:072 BCSO:0223 | has trend: sensor output drifts as receptors reset
---
# BCSO:0029 Sensor

## 1. Identity
ID BCSO:0029, label Sensor, module M03 Regulation & Control, RC-3.0 parent Functional entity.
RC-3.0 definition: "An entity or process that acquires information about system or environmental state for regulation or decision-making."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A functional entity defined by what it does (acquire state information), whether a receptor, a monitor or a clinician's examination. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Estimator BCSO:0030: infers latent state from observations; a sensor acquires observations.
- Observation act BCSO:0236: one act of observing; the sensor is the entity performing acts.
- Indicator BCSO:0099: the variable read; the sensor reads it.

## 4. Necessary conditions
- Acquires information about state.
- Delivers it for regulation or decision-making.

## 5. Required attributes
- `observed_property`, `range`, `threshold`, `saturation`, `adaptation`, `calibration_state`, `latency`.

## 6. Connections
- is_a Functional entity (release parent, upper level).
- feeds back to (BCSOR:014) BCSO:0031 Controller: baroreceptor afferents reach the nucleus tractus solitarius.
- has calibration state (BCSOR:083) BCSO:0248 Calibration state: a zeroed and levelled arterial transducer.
- observes (BCSOR:074) BCSO:0239 Observable property: arterial wall stretch as a proxy for pressure.
- has trend (BCSOR:072) BCSO:0223 Trend: baroreceptors reset toward a sustained pressure over hours to days, so the sensor's output drifts; resetting is adaptation (BCSO:0064), not tolerance.

## 7. Domain profile bindings
Not warranted: Sensor is a neutral role; biological receptors and medical devices carry codes in their own domain profiles.

## 8. Physiological exemplar
Arterial baroreceptors: stretch-sensitive nerve endings in the carotid sinus (afferents via the glossopharyngeal nerve) and aortic arch (via the vagus). Their firing rises with pressure over roughly 60 to 180 mmHg, with greatest sensitivity near normal pressure [S1, high]. Cardiopulmonary (low-pressure) receptors in the atria and great veins sense filling and respond earlier in haemorrhage than arterial receptors [S2, moderate].

## 9. Failure and pathophysiology
Sensor failure removes the input: carotid sinus denervation or baroreceptor dysfunction in autonomic failure leaves pressure poorly buffered [S1, high]. In monitoring, an under-damped or mislevelled arterial line gives false readings that the regulator (the clinician) then acts on (A03). [authoring judgment]

## 10. Observables and measurement
Baroreceptor firing is measured experimentally by afferent nerve recording; clinically, the sensor of interest is the monitor, whose accuracy depends on calibration, levelling and damping [S3, moderate].

## 11. Temporal behaviour
Baroreceptors respond within milliseconds to changes in stretch, and reset toward sustained pressure over minutes to days [S2, moderate].

## 12. Clinical reasoning use
Every number has a sensor with limits. Before acting on a low pressure, check the transducer is levelled at the phlebostatic axis; before trusting a normal one in shock, remember cuff readings can over-read at low pressures. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no established drug therapy targets baroreceptors in haemorrhage care; device-based baroreflex activation exists for resistant hypertension but is outside this class's neutral scope.

## 14. Non-biological realization
A phasor measurement unit on a transmission bus; identity/reuse. [authoring judgment]

## 15. Mathematical representation
An observation map z = h(x) + v, with noise v, range limits and a nonlinear (often sigmoid) transfer for biological receptors [S4, high].

## 16. Parameters and ranges
- carotid baroreceptor operating range | P_range | about 60 to 180 | mmHg | [S1, high]
- arterial transducer reference level | — | phlebostatic axis (fourth intercostal space, mid-axillary line) | anatomical reference (unitless) | [S3, moderate]

## 17. Computational realization
A `Sensor` record with observation model h, noise, range and calibration state. RT04 rejects readings outside the sensor's range as invalid rather than extreme; RT05 keeps sensor output as evidence, never as state (A03, A41); calibration state travels with every reading (A44). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Sensor as a source; sensor outputs reach P006 EvidenceSufficient as evidence items with provenance.

## 19. Executable check
`read_sensor(sensor, value)` refuses a value outside the sensor's range, a reading with no calibration state, or a sensor with no observed property.

## 20. Falsifier
If the declared sensor's output does not change when the observed property changes within its range, it is not sensing that property.

## 21. Competency questions
- Which sensor produced this value, and is it within its valid range?
- Has the sensor adapted so that a sustained change no longer registers?

## 22. Axiom bindings
- A03 Observation-state separation: sensor output is not the state.
- A44 Procedure dependence: the sensing procedure travels with its result.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; nervous regulation of the circulation (chapter/page not verified); verified 2026-12-18.
- S2: Kirchheim HR, 1976, Systemic arterial baroreceptor reflexes, Physiological Reviews 56(1).
- S3: Saugel B, Kouz K, Meidert AS, Schulte-Uentrop L and Romagnoli S, 2020, How to measure blood pressure using an arterial catheter: a systematic 5-step approach, Critical Care 24(1).
- S4: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
The release definition includes processes as sensors, so a clinician's examination is a sensor; the record allows this but the calibration attribute is awkward for human observation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
