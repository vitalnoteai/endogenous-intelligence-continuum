---
id: BCSO:0248
label: Calibration state
module: M15
parent: System state
constraints: A02, A13, A44
predicates: P006
links:
  - BCSOR:070 BCSO:0222 | calibration validity persists for a declared duration before re-verification is due
  - BCSOR:060 BCSO:0182 | calibration, zeroing and quality-control events are recorded in an audit trail
  - BCSOR:019 BCSO:0061 | the calibration state is perturbed by drift, shocks, reagent lot change or repositioning
---
# BCSO:0248 Calibration state

## 1. Identity
ID BCSO:0248, label Calibration state, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent System state.
RC-3.0 definition: "The state of an instrument, model, or measurement process with respect to a declared calibration reference and validity interval."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A time-indexed state of a measuring system (instrument, transducer, analyser, or predictive model). Parent System state BCSO:0016 fits: the measuring system is itself a system with states. [authoring judgment]

## 3. Scope and distinctions
An instance is "arterial transducer zeroed to atmosphere and levelled at the phlebostatic axis at 10:30, valid until moved", "blood gas analyser calibrated at 10:00, last QC within limits", "sepsis risk model calibrated on 2024 data, calibration slope 0.92 on local validation".
- Measurement procedure BCSO:0244: specifies calibration requirements; the calibration state is whether they are currently met.
- Measurement uncertainty BCSO:0245: grows as calibration drifts; the state is the condition, uncertainty is its consequence for results.
- Measurement validity BCSO:0250: broader; a perfectly calibrated device can still be invalid for a use (pulse oximetry in carbon monoxide poisoning).
- Model calibration in the statistical sense (agreement of predicted with observed risk) is included under "model" in the release definition.

## 4. Necessary conditions
- A declared calibration reference (atmospheric zero, reference standard, reference dataset).
- A time index (A02) and a validity interval or invalidating events.
- A status that can be checked: in calibration, out of calibration, unknown.

## 5. Required attributes
- `device_or_model_ref`, `reference`, `last_calibration_time`, `valid_until` or `invalidating_events[]`, `status` (valid, expired, failed, unknown), `qc_results_ref`, `performed_by`.

## 6. Connections
- is_a System state (release parent, BCSO:0016).
- persists for (BCSOR:070) BCSO:0222 Duration: analyser calibration intervals; a transducer level persists only until the patient or bed is moved.
- recorded in (BCSOR:060) BCSO:0182 Audit trail: zeroing, calibration and QC events with time and operator.
- perturbed by (BCSOR:019) BCSO:0061 Perturbation: transducer drift, bed height change, reagent lot change, case-mix shift for a model.
- Incoming: Sensor BCSO:0029 and Measurement procedure BCSO:0244 have calibration state (BCSOR:083).

## 7. Domain profile bindings
VIM defines calibration as the operation establishing the relation between quantity values with measurement uncertainties provided by standards and corresponding indications [S1, high]. ISO 15189 requires laboratories to calibrate equipment with metrological traceability and to run quality control [S2, high].

## 8. Physiological exemplar
In the haemorrhage case, the arterial line is the key pressure source. A transducer levelled 10 cm below the phlebostatic axis reads about 7.4 mmHg too high, enough to hide a mean arterial pressure below 65 mmHg [S3, high]. Its dynamic response, checked with a fast-flush (square-wave) test, must be adequate or the systolic value is distorted by over- or underdamping [S4, high]. Pulse oximeters are calibrated empirically against arterial oxygen saturation in controlled desaturation studies [S5, moderate], and their stated accuracy applies only over the calibrated range, commonly quoted as about 70 to 100 percent [authoring judgment].

## 9. Failure and pathophysiology
Calibration fails by drift over time, by repositioning (transducer level), by mechanical shock, by reagent or electrode ageing, and for models by population shift, where a model that was calibrated becomes systematically over- or under-predicting [authoring judgment]. Reasoning fails when values from an expired or unknown calibration state are trusted as if valid (A12). [authoring judgment]

## 10. Observables and measurement
Zero and level checks at the bedside, square-wave tests, QC material results against control limits, and for models the calibration slope and intercept on local data [S4, high] [S2, high].

## 11. Temporal behaviour
Analyser calibrations recur on schedules from hours to days; transducer zero is stable but level is lost on any patient or bed movement; model calibration decays over months to years with practice and population change [authoring judgment].

## 12. Clinical reasoning use
Question: can I trust this device's value right now? Ignoring it leads to treating a pressure from a transducer left at the wrong height after transfer as real, and to escalating or withholding vasopressors on an artefact. [authoring judgment]

## 13. Intervention and pharmacological evidence
Re-levelling and re-zeroing the transducer after patient movement, and flushing to restore dynamic response, correct pressure readings without any change in the patient [Evidence: mechanistic] [S3, high]. Checking the arterial trace against a cuff reading before acting on an unexpected change is standard practice [Evidence: expert consensus] [S4, moderate].

## 14. Non-biological realization
A machine-learning model in production whose calibration is monitored on incoming labelled data, or an industrial pressure gauge with a calibration certificate and due date [S1, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
c(t) = (ref, t_cal, I_valid, s), with status s(t) = valid if t ∈ I_valid and no invalidating event has occurred since t_cal, expired if t ∉ I_valid, failed if QC is out of limits, else unknown. A linear calibration maps indication y to value x̂ = (y − b)/a; drift is modelled as a(t), b(t).

## 16. Parameters and ranges
- pressure offset per 10 cm transducer height error | e_level | about 7.4 | mmHg per 10 cm | [S3, high]
- calibrated arterial saturation range for pulse oximeter accuracy claims | SaO2_cal | about 70 to 100 | percent | [authoring judgment]

## 17. Computational realization
A `CalibrationState` per device or model in RT06 (event-sourced state store), updated by calibration and QC events and invalidated by movement events. RT05 (semantic validator) flags or refuses results produced while the state was expired, failed or unknown. RT11 (monitor) opens an obligation when calibration is due or invalidated. RT12 can replay which calibration state applied to each result. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient(E, Use, Profile): evidence from a device whose calibration state is expired, failed or unknown fails the profile's integrity and freshness policy for consequence-bearing use. Bound here as an input; the release source basis of P006 names BCSO:0101, not this class [S6, high].

## 19. Executable check
`calibration_ok(device, t)` returns valid, expired, failed or unknown. The check refuses to mark a result trusted when the state at its time is not valid, refuses a state with no reference or validity interval, and refuses to infer "valid" from absence of a recorded failure.

## 20. Falsifier
If results produced in expired or unknown calibration states showed no greater error than those in valid states, across the profile's devices, tracking calibration state would add nothing to interpretation.

## 21. Competency questions
- Was the arterial transducer levelled and zeroed since the patient was last moved?
- Was the analyser in calibration when this lactate was measured?
- Is this risk model still calibrated on local data?

## 22. Axiom bindings
- A02 State-time binding: calibration state is indexed to time and a validity interval.
- A13 Provenance requirement: high-consequence results carry the calibration state of their source.
- A44 Procedure dependence: calibration is part of the procedure's conditions that change results.

## 23. Source register
- S1: JCGM 200:2012, International vocabulary of metrology, basic and general concepts and associated terms (VIM), 3rd edition, entry 2.39 calibration. Verified 2026-12-18.
- S2: ISO 15189:2022, Medical laboratories, requirements for quality and competence, 4th edition, clauses 6.5 equipment calibration and metrological traceability and 7.3.7 ensuring the validity of examination results (7.3.7.2 internal quality control). Verified 2026-12-18.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (ISBN 978-0-323-59712-8), pressure measurement (1 mmHg ≈ 1.36 cmH2O); chapter/page not verified. Verified 2026-12-18.
- S4: Gardner RM, 1981, Direct blood pressure measurement: dynamic response requirements, Anesthesiology 54(3):227 to 236.
- S5: ISO 80601-2-61:2017, Medical electrical equipment, Part 2-61: Particular requirements for basic safety and essential performance of pulse oximeter equipment, 2nd edition, Annex EE guideline for a controlled desaturation study for the calibration of pulse oximeter equipment; accuracy clause number not verified. Verified 2026-12-18.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006.

## 24. Known gaps and limitations
The release definition covers both metrological calibration of instruments and statistical calibration of models, which use the word differently; profiles should type which is meant. P006 is bound as an input though its release source basis does not name this class. The relation set has no "invalidated by" relation, so movement events reach the class only through BCSOR:019 perturbed by.
Source check 2026-12-18: the 70 to 100 percent pulse oximeter calibration range could not be checked in the text of ISO 80601-2-61 (S5) and is now marked authoring judgment; S5 still supports controlled desaturation calibration.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
