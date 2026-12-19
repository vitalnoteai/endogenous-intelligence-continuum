---
id: BCSO:0119
label: Diagnostic test
module: M08
parent: Planned process
constraints: A13, A41, A44
predicates: none
links:
  - BCSOR:035 BCSO:0115 | discriminates among: the test is chosen to separate members of the differential
  - BCSOR:040 BCSO:0118 | justified by: the diagnostic question the test is meant to answer
  - BCSOR:074 BCSO:0239 | observes: the observable property the test reads
  - BCSOR:076 BCSO:0244 | uses procedure: the declared measurement procedure
  - BCSOR:075 BCSO:0120 | has result: the diagnostic result it produces
  - BCSOR:098 BCSO:0288 | has hazard: the test itself can carry risk to the patient
---
# BCSO:0119 Diagnostic test

## 1. Identity
ID BCSO:0119, label Diagnostic test, module M08 Diagnostic Reasoning, RC-3.0 parent Planned process.
RC-3.0 definition: "An observation-producing process selected to discriminate among relevant hypotheses or characterize severity/state without deliberately changing the system."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A planned process: an observation act chosen for a diagnostic purpose. It is the act, not the result (A41). Parent Planned process fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a performed or planned observation with a declared purpose: FAST in a hypotensive trauma patient, a chest radiograph, an arterial blood gas for lactate and base deficit, a CT of the abdomen in a stable patient.
- Observation act BCSO:0236: any act that produces an observation. A diagnostic test is selected for its power to discriminate hypotheses or characterize state. Routine monitoring not tied to a question is an observation act, not a diagnostic test.
- Diagnostic result BCSO:0120: what the test produces.
- Diagnostic intervention BCSO:0137: an intervention done for diagnostic purpose that deliberately changes the system state to generate discriminating evidence (diagnostic peritoneal lavage, exploratory laparotomy). Test: does the act deliberately change the state of the system it is reading? If it does, it is a diagnostic intervention; a diagnostic test only reads. An invasive act whose instrumentation is incidental to reading (venepuncture for a blood gas) is still a test.
- Measurement procedure BCSO:0244: the plan the test follows.

## 4. Necessary conditions
- It produces an observation.
- It is selected for a purpose: to discriminate among named hypotheses or to characterize severity or state. Remove the purpose and it is a generic observation act.
- It follows a declared procedure (A44).
- It does not deliberately change the system it observes. Incidental disturbance (the pressure of the probe, the blood drawn) does not disqualify it; a deliberate change made to produce the evidence moves the act to Diagnostic intervention BCSO:0137.

## 5. Required attributes
- `purpose` (discriminate | characterize), `question_ref`, `hypotheses_targeted[]`, `procedure_ref`, `observable_property`, `operator` or device, `start_time`, `end_time`, `performance` (sensitivity, specificity or likelihood ratios in a named population), `hazards[]`, `result_ref`.

## 6. Connections
- is_a Planned process (release parent, upper level).
- discriminates among (BCSOR:035) BCSO:0115 Differential set.
- justified by (BCSOR:040) BCSO:0118 Diagnostic question.
- observes (BCSOR:074) BCSO:0239 Observable property: for example, presence of free fluid.
- uses procedure (BCSOR:076) BCSO:0244 Measurement procedure.
- has result (BCSOR:075) BCSO:0120 Diagnostic result.
- has hazard (BCSOR:098) BCSO:0288 Hazard: transporting an unstable patient to CT, contrast, radiation.
- Incoming: Diagnostic question BCSO:0118 precedes it.

## 7. Domain profile bindings
HL7 FHIR R4: a planned test is a ServiceRequest, and a performed test whose output is a report is represented by the DiagnosticReport and its linked Observation resources [S5, high]. Mapping is structural: FHIR does not carry the discriminative purpose or the targeted hypotheses. [authoring judgment]

## 8. Physiological exemplar
FAST in hypotensive blunt trauma: bedside ultrasound of the pericardium, hepatorenal, splenorenal and pelvic windows for free fluid, done during the primary survey [S1, high]. In a Cochrane review of point-of-care ultrasound in blunt thoracoabdominal trauma, pooled sensitivity was about 0.74 and specificity about 0.96 against reference standards [S2, moderate]; a negative FAST does not exclude bleeding, and retroperitoneal and pelvic bleeding are poorly seen. CT is more informative but is not appropriate for a haemodynamically unstable patient [S1, high].

## 9. Failure and pathophysiology
A test fails analytically (wrong window, operator error, poor image), spectrally (performance measured in one population and applied to another) or decisionally (ordered without a question). Spectrum effects make sensitivity and specificity population-dependent [S3, high]. The decisional error in haemorrhage is relying on a single haemoglobin to rule out major bleeding, when early concentration is often near normal [S1, high].

## 10. Observables and measurement
Each test declares its observable and unit: free fluid present or absent (FAST), lactate (mmol/L), base deficit (mmol/L), haemoglobin (g/L or g/dL), plus its diagnostic accuracy in a named population (sensitivity, specificity, likelihood ratios) reported to a standard such as STARD [S4, high].

## 11. Temporal behaviour
FAST takes minutes at the bedside; a blood gas returns in minutes; CT requires transfer and tens of minutes [S1, high]. A test's value decays if its result arrives after the decision horizon. [authoring judgment]

## 12. Clinical reasoning use
Question: which test, done now, best separates the hypotheses that would change management, at acceptable risk and delay? The error from ignoring the class is sending an unstable patient to CT, or treating a negative FAST as excluding intra-abdominal bleeding [S1, high] [S2, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: a diagnostic test produces observations and does not itself treat; invasive diagnostic procedures belong to Diagnostic intervention BCSO:0137.

## 14. Non-biological realization
A synthetic transaction probe sent through a payment pipeline to discriminate between "gateway down" and "database slow", with known false-negative behaviour under partial outage. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A test T with result space R and conditional distributions P(r | h_i) for each hypothesis h_i in the differential. For a binary test, sensitivity Se = P(T+ | D), specificity Sp = P(T− | ¬D), LR+ = Se / (1 − Sp), LR− = (1 − Se) / Sp [S3, high].

## 16. Parameters and ranges
- FAST pooled sensitivity, blunt thoracoabdominal trauma | Se_FAST | about 0.74 | dimensionless | [S2, moderate]
- FAST pooled specificity, blunt thoracoabdominal trauma | Sp_FAST | about 0.96 | dimensionless | [S2, moderate]
- implied positive likelihood ratio from those values | LR+_FAST | about 18 | dimensionless | [authoring judgment]
- implied negative likelihood ratio from those values | LR-_FAST | about 0.27 | dimensionless | [authoring judgment]

## 17. Computational realization
A `DiagnosticTest` process record with purpose, question, procedure, performance characteristics bound to a population profile, hazards and a result pointer. RT05 (semantic validator) checks that a test is justified by a question and that its performance data apply to the patient's profile; RT09 (assurance kernel) weighs its hazards; RT06 (event-sourced state store) records who performed it and when. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0119 in its source basis; P006 EvidenceSufficient acts on the evidence the test produces.

## 19. Executable check
`validate_test(t)` requires a purpose, a procedure, an observable, a time and performance data tied to a population. It refuses a test with no linked question or targeted hypotheses, refuses an act whose declared method includes a deliberate change of system state (that act is a Diagnostic intervention BCSO:0137), refuses to treat the test act as identical to its result (A41), and refuses performance data that do not name the population in which they were measured.

## 20. Falsifier
If FAST results did not change the probability of intra-abdominal haemorrhage in hypotensive blunt-trauma patients (likelihood ratios near 1 in a well-conducted accuracy study in this population), its use here as a discriminating test would be wrong.

## 21. Competency questions
- Which hypotheses does this test separate, and how well, in this population?
- What hazards and delays does it carry?
- Which result was produced, by whom, using which procedure?

## 22. Axiom bindings
- A13 Provenance requirement: the test's operator, device, procedure and time are recorded so its result can be trusted for high-consequence inference.
- A41 Observation act/result separation: the test is the act; the result is a separate object.
- A44 Procedure dependence: the procedure is kept because it changes the result (for example, FAST operator and windows).

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, initial assessment, shock and abdominal trauma chapters (chapter numbers and pages not verified); verified 2026-12-18.
- S2: Stengel D et al., 2018, Point-of-care ultrasonography for diagnosing thoracoabdominal injuries in patients with blunt trauma, Cochrane Database of Systematic Reviews 2018(12):CD012669, doi:10.1002/14651858.CD012669.pub2; 34 studies, 8635 participants of all ages, target condition any thoracoabdominal injury, pooled sensitivity 0.74 (95% CI 0.65 to 0.81) and specificity 0.96 (95% CI 0.94 to 0.98); children-only pooled sensitivity 0.62 and specificity 0.91; verified 2026-12-18.
- S3: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell, ISBN 978-0-470-65866-6, chapter 5 (Measuring the Accuracy of Diagnostic Information, from p. 93); verified 2026-12-18.
- S4: Bossuyt PM et al., 2015, STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies, BMJ 351:h5527.
- S5: HL7 International, FHIR Release 4 (4.0.1), 2019, ServiceRequest, DiagnosticReport and Observation resources.

## 24. Known gaps and limitations
RC-3.0 C072 drew the line between Diagnostic test BCSO:0119 (Planned process) and Diagnostic intervention BCSO:0137 (Intervention) at deliberate change of the system state, so an act such as diagnostic peritoneal lavage is now placed by the release rather than by the profile. What the change does not settle is the mixed act, where one procedure both reads and deliberately changes (lavage that also decompresses): the release gives no rule for splitting it into two objects. The RC-3.0 definition also allows tests that "characterize severity/state" without discriminating hypotheses, so the decision-relevance requirement of Diagnostic question BCSO:0118 is not inherited.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
