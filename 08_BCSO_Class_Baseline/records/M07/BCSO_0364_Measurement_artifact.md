---
id: BCSO:0364
label: Measurement artifact
module: M07
parent: Quality
constraints: A03, A41, A44, A58
predicates: none
links:
  - BCSOR:117 BCSO:0096 | quality of: the artifact is a feature of the observation record, not of the patient
  - BCSOR:025 BCSO:0108 | a consistent artifact contributes systematic bias (an overdamped arterial line under-reads systolic pressure)
  - BCSOR:025 BCSO:0388 | misreading an artifact as a manifestation contributes to diagnostic error
  - BCSOR:027 BCSO:0248 | moderated by: calibration and set-up state (zeroing, levelling, damping, electrode placement) change whether and how much artifact appears
---
# BCSO:0364 Measurement artifact

## 1. Identity
ID BCSO:0364, label Measurement artifact, module M07 Observation & Evidence, release parent Quality (upper level), tier 2.
Release definition (RC-3.0 draft): "A structured feature of an observation record produced by the acquisition or processing procedure rather than by the feature of interest."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of an observation record: a structured feature whose cause lies in the procedure. Parent Quality fits. "Structured" is what separates it from noise. [authoring judgment]

## 3. Scope and distinctions
An instance names the record, the feature, and the procedural cause: "systolic overshoot and ringing on a radial arterial trace from an underdamped catheter-transducer system".
- Noise BCSO:0107: unstructured, stochastic variation. Test: does it have a reproducible shape tied to a procedural cause? Averaging reduces noise but not artifact.
- Bias BCSO:0108: systematic deviation of results; an artifact can produce bias, but artifacts also produce spurious events (lead reversal mimicking infarction) that are not a shift in value.
- Manifestation BCSO:0095: a real observable expression of the state; the confusion this class exists to prevent.
- Anomalous finding BCSO:0360: an unexpected finding; artifact is one explanation.
- Adversarial perturbation BCSO:0293: deliberately introduced; artifact is not adaptive (A58).

## 4. Necessary conditions
- An observation record and a declared feature of interest.
- A feature in the record with a structure (shape, timing, value pattern).
- A cause in acquisition or processing, not in the feature of interest: change the procedure and the feature changes or disappears.

## 5. Required attributes
- `record_ref`, `artifact_type` (damping, motion, lead reversal, haemolysis, saturation, pipeline duplication), `cause` (procedural element), `affected_variables[]`, `direction` of error where systematic, `detection_method`, `procedure_ref` (A44), `time`.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0096 Observation record.
- contributes to (BCSOR:025) BCSO:0108 Bias.
- contributes to (BCSOR:025) BCSO:0388 Diagnostic error.
- moderated by (BCSOR:027) BCSO:0248 Calibration state.

## 7. Domain profile bindings
Not warranted: no clean general code for artifact exists; device alarm codes and laboratory sample-quality flags (haemolysis index) are profile-specific, not this class.

## 8. Physiological exemplar
Arterial line damping artefact in a shocked patient on noradrenaline: the catheter-tubing-transducer system is a second-order system with a natural frequency and damping coefficient. An underdamped system overshoots and overestimates systolic pressure; an overdamped one (air bubble, clot, kinked or compliant tubing) underestimates systolic and overestimates diastolic, with mean arterial pressure relatively preserved; the fast-flush (square wave) test reveals which [S1, high]. Titrating noradrenaline to a MAP target is therefore more robust than titrating to systolic pressure [authoring judgment]. ECG limb lead reversal produces patterns that mimic ischaemia or ectopic rhythm [S2, moderate].

## 9. Failure and pathophysiology
Reasoning fails when an artifact is read as a manifestation (treating a falsely low systolic with more pressor; treating a haemolysed potassium), when a real change is dismissed as artifact, or when an automated pipeline propagates artifact into a trend or alert [S1, high] [authoring judgment].

## 10. Observables and measurement
Fast-flush test for arterial lines (number and spacing of oscillations gives natural frequency and damping) [S1, high]; comparison with a second method (cuff pressure); ECG lead-reversal checks such as a negative P and QRS in lead I [S2, moderate]; laboratory haemolysis index.

## 11. Temporal behaviour
Artifacts appear at procedural events (line flush, patient movement, set-up change) and persist until the cause is fixed; damping often worsens progressively as clots or bubbles form [authoring judgment].

## 12. Clinical reasoning use
Question: is this feature in the patient or in the measurement? Ignoring the class leads to treating the monitor. The check is a procedural test or a second independent measurement before acting on a surprising value. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: artifacts are removed by fixing the measurement procedure; no drug or patient-directed treatment targets them.

## 14. Non-biological realization
Logging and pipeline artifacts: a retry loop duplicates events and creates a false spike in errors; a sensor saturates and reports a flat line [authoring judgment]. Mapping kind: identity/reuse (same concept of procedure-generated structure); TM0.

## 15. Mathematical representation
Record y(t) = h(x(t)) + a(t; θ_proc) + v(t), where x is the feature of interest, v unstructured noise and a a structured term depending on procedure parameters θ_proc. For a catheter-transducer system, y = G(s) · p_true with G(s) = ω_n² / (s² + 2ζω_n s + ω_n²); artifact arises when ω_n is low relative to the pressure waveform's harmonics or ζ is far from its optimal band [S1, high].

## 16. Parameters and ranges
- natural frequency of the catheter-transducer system | omega_n | system-specific; measured by fast-flush test | Hz | [S1, high]
- damping coefficient of the catheter-transducer system | zeta | system-specific; adequacy depends jointly on omega_n | dimensionless | [S1, high]

## 17. Computational realization
An `Artifact` flag on observation records `{record_ref, type, cause, affected_variables, detection_method}`. RT05 (semantic validator) refuses to promote a flagged value to a manifestation or state estimate; RT11 (monitor) runs artifact detectors (flat line, square-wave test result, lead-reversal rule) before alerts; RT06 (event-sourced state store) keeps the raw value with the flag. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Measurement artifact; flagged records are excluded upstream from the state estimates that P001 Viable and P002 Compensated evaluate.

## 19. Executable check
`accept_reading(record)` refuses a value with an open artifact flag as input to state estimation, refuses to clear the flag without a recorded procedural check or second method, and refuses to label variation as artifact when no procedural cause is named.

## 20. Falsifier
If features flagged as artifacts persisted unchanged after the declared procedural cause was corrected, and matched an independent method, they were not artifacts.

## 21. Competency questions
- Is this waveform or value shape produced by the measurement system?
- What procedural check confirms or rules out artifact?
- Does the artifact bias the variable I am titrating to?

## 22. Axiom bindings
- A03 Observation-state separation: the artifact is in the record, not in the state.
- A41 Observation act/result separation: the cause lies in the act; the feature in the result.
- A44 Procedure dependence: the procedure must be kept to detect and explain artifacts.
- A58 Adversarial distinction: non-adaptive artifacts are modelled separately from adversarial tampering.

## 23. Source register
- S1: Gardner RM, 1981, Direct blood pressure measurement: dynamic response requirements, Anesthesiology 54(3):227 to 236.
- S2: Batchvarov VN, Malik M and Camm AJ, 2007, Incorrect electrode cable connection during electrocardiographic recording, Europace 9(11):1081 to 1090.

## 24. Known gaps and limitations
The record names no numeric adequacy region for ω_n and ζ, because Gardner's acceptable region is a joint curve, not two ranges; a profile would need to encode it. No release relation goes from an artifact to its procedural cause (caused by is in the wrong direction for a quality of a record); the cause is an attribute. Wished relation: "produced by" (record feature to procedure step).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
