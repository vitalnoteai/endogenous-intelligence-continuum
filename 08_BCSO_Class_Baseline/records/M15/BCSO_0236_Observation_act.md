---
id: BCSO:0236
label: Observation act
module: M15
parent: Process
constraints: A02, A03, A41, A44
predicates: none
links:
  - BCSOR:074 BCSO:0238 | observes: an observation act is directed at a feature of interest
  - BCSOR:074 BCSO:0239 | observes: an observation act targets one observable property of that feature
  - BCSOR:075 BCSO:0096 | has result: the act produces an observation record, a separate information artifact
  - BCSOR:076 BCSO:0244 | uses procedure: the act follows a declared procedure
  - BCSOR:054 BCSO:0172 | performed by: a clinician, device or software agent carries out the act
  - BCSOR:069 BCSO:0230 | starts at: the act starts and ends inside a declared observation window
---
# BCSO:0236 Observation act

## 1. Identity
ID BCSO:0236, label Observation act, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Process.
RC-3.0 definition: "An act or process that observes a feature of interest and an observable property using a declared procedure and produces an observation result."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process (an occurrent with a start and an end), not an information artifact. Parent Process fits. Its output, the observation record, is an information content entity and belongs to a different class (A41). [authoring judgment]

## 3. Scope and distinctions
An instance is one occasion of observing: the nurse counting a radial pulse for 30 seconds, one oscillometric cuff cycle, a clinician scoring the Glasgow Coma Scale at the bedside, a triage nurse noting "cool, mottled peripheries".
- Measurement act BCSO:0237: the subclass that yields a value or category against a defined quantity, scale and calibration. Test: is there a declared quantity kind and scale with calibration? If no (a free-text impression of pallor), it is an observation act but not a measurement act.
- Observation record BCSO:0096: the artifact the act produces. Test: does it have a duration and a performer (act) or a content and a storage location (record)?
- Sensor BCSO:0029: the component that transduces; the act is the occurrence in which a sensor or person takes part.
- Sampling process BCSO:0249: selects which entities or time points get observed; it does not itself observe a property.
- Diagnostic test BCSO:0119: a test with a diagnostic purpose; it usually contains one or more observation acts plus interpretation.

## 4. Necessary conditions
- A declared feature of interest. Observing "something" with no target is not an instance.
- A declared observable property. Observing the patient in general without a property is an encounter, not an observation act.
- A declared or inheritable procedure (A44). Remove it and the result cannot be interpreted or reproduced.
- A time or interval (A02).
- It yields a result, even if the result is "not obtainable".

## 5. Required attributes
- `feature_of_interest_ref`, `observable_property_ref`, `procedure_ref`, `performer_ref` (agent or device), `start_time`, `end_time` or `phenomenon_time` (A02), `result_ref`, `status` (completed, cancelled, failed).

## 6. Connections
- is_a Process (release parent, BCSO:0014).
- observes (BCSOR:074) BCSO:0238 Feature of interest: the bleeding patient's arterial circulation.
- observes (BCSOR:074) BCSO:0239 Observable property: systolic arterial pressure of that circulation.
- has result (BCSOR:075) BCSO:0096 Observation record: the charted value with its time and method; kept apart from the act (A41).
- uses procedure (BCSOR:076) BCSO:0244 Measurement procedure: oscillometric cuff on the upper arm, or invasive arterial line.
- performed by (BCSOR:054) BCSO:0172 Agent: the triage nurse, or the monitor acting as an automated agent.
- starts at (BCSOR:069) BCSO:0230 Observation window: the act lies inside a declared window, which matters when values are compared across time.
- Incoming: Measurement act BCSO:0237 is a subclass; Feature of interest BCSO:0238 participates in it.

## 7. Domain profile bindings
ISO 19156 and the W3C/OGC SOSA ontology define Observation as the act of carrying out a procedure to estimate or calculate a value of a property of a feature of interest; this matches the class closely and is the natural alignment target under A27 [S1, high] [S2, high]. HL7 FHIR Observation is a record of the result, not the act, and maps to BCSO:0096 rather than here [S3, high].

## 8. Physiological exemplar
In the emergency department a patient with a pelvic fracture arrives; the nurse performs a manual pulse count and an automated cuff measurement within the first minute. Heart rate 118 per minute and systolic pressure 104 mmHg together give a shock index of about 1.1, which places the patient in a higher-transfusion-need group in a large trauma registry [S4, moderate]. Each of the two readings is a separate observation act with its own procedure and performer. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning fails when the act is collapsed into the state: a charted pressure of 104 mmHg is read as "the patient's pressure" without asking how and when it was observed (A03) [authoring judgment]. Oscillometric cuffs tend to read higher than arterial lines during hypotension, so the act can hide a lower true pressure [S5, moderate]. A failed act (cuff unable to obtain a reading in a vasoconstricted arm) is itself informative and must not be stored as a missing normal (A12). [authoring judgment]

## 10. Observables and measurement
The act is not measured; it is documented: start and end time, performer, device identifier, procedure code, and completion status [S1, high]. For a bedside heart rate count the counting interval (15, 30 or 60 seconds) is part of the act and changes resolution. [authoring judgment]

## 11. Temporal behaviour
Acts are discrete and short: one cuff cycle takes tens of seconds; a GCS assessment takes a minute or two; an arterial line produces a continuous stream that a profile may slice into acts per beat or per averaging window [authoring judgment]. The phenomenon time (when the property held) can differ from the result time (when the value became available), as for a laboratory lactate [S1, high].

## 12. Clinical reasoning use
Question: how, when and by whom was this value obtained? Ignoring the act leads to comparing an oscillometric pressure with an arterial-line pressure as if they were the same series, or to treating a result time as the phenomenon time when a lactate drawn at arrival is reported 40 minutes later. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an observation act is an epistemic occurrence and is not itself the target of a drug or treatment.

## 14. Non-biological realization
A weather station reading air temperature, or a log collector sampling CPU load on a server; both are SOSA observations [S2, high]. Mapping kind: identity/reuse (the same domain-neutral concept); TM0, no translated decision authority. [authoring judgment]

## 15. Mathematical representation
An observation act is a tuple o = (f, p, π, a, [t_s, t_e], r), with feature f, property p, procedure π, agent a, interval [t_s, t_e] and result r. The result is modelled as r = h_π(x_p(t)) + e, where x_p(t) is the true property value and e the observation error; r ≠ x_p(t) in general (A03).

## 16. Parameters and ranges
- shock index groups used to estimate transfusion need | SI | below 0.6, 0.6 to under 1.0, 1.0 to under 1.4, 1.4 or more | dimensionless ratio of heart rate to systolic pressure | [S4, moderate]
- manual pulse counting interval | T_count | 15 to 60 | s | [authoring judgment]

## 17. Computational realization
An append-only `ObservationAct` event in RT06 (event-sourced state store) with the attributes of field 5, linked to its result record. RT05 (semantic validator) refuses a result with no act or procedure behind it and enforces A41 by keeping act and record as distinct objects. RT04 (type and unit checker) checks the result against the property's quantity kind. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes an observation act as an argument; acts feed predicates only through the records and evidence they produce.

## 19. Executable check
`validate_observation_act(o)` refuses an act with no feature of interest or no observable property, refuses an act with no procedure unless the profile declares a default procedure for that property, refuses an act whose end time precedes its start time, and refuses to store a failed act as a numeric result.

## 20. Falsifier
If two observation acts with the same feature, property, procedure and time yielded systematically different results only because of who performed them, and the class had no place for the performer, the record's claim that performer and procedure suffice to interpret the act would be wrong.

## 21. Competency questions
- Which procedure and device produced this blood pressure, and when?
- Is this charted value from a completed act or a failed one?
- Were these two values observed with the same procedure, so that their difference can be read as change in the patient?

## 22. Axiom bindings
- A02 State-time binding: every act carries a time or interval.
- A03 Observation-state separation: the act and its result are not the state observed.
- A41 Observation act/result separation: act and record are distinct objects.
- A44 Procedure dependence: the procedure is part of the act because cuff and arterial line give different values.

## 23. Source register
- S1: ISO 19156:2023, Geographic information, Observations, measurements and samples, 2nd edition, ISO/TC 211 (clause numbers not verified). Verified 2026-12-18.
- S2: W3C and OGC, 2017, Semantic Sensor Network Ontology (SOSA/SSN), W3C Recommendation 19 October 2017.
- S3: HL7 International, FHIR Release 4 (v4.0.1, 2019), Observation resource, hl7.org/fhir/R4/observation.html. Verified 2026-12-18.
- S4: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S5: Wax DB, Lin HM and Leibowitz AB, 2011, Invasive and concomitant noninvasive intraoperative blood pressure monitoring: observed differences in measurements and associated therapeutic interventions, Anesthesiology 115(5):973 to 978.

## 24. Known gaps and limitations
The release definition requires a "declared procedure", but much bedside observation (general appearance, skin mottling) has only an implicit procedure; profiles must decide whether a default procedure may be inherited. Continuous streams (arterial line) have no natural act boundary, so the act grain is a profile choice. The parent Process is generic; the RC-2.2 core, carried into RC-3.0 has no Planned process parent for this class even though BCSO:0265 uses one.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
