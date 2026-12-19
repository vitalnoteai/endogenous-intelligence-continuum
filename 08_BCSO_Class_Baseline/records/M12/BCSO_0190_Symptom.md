---
id: BCSO:0190
label: Symptom
module: M12
parent: Finding
constraints: A03, A12, A13
predicates: none
links:
  - BCSOR:034 BCSO:0124 | updates belief in: a symptom revises the belief in a diagnosis
  - BCSOR:080 BCSO:0243 | has scale: symptom intensity is reported on a declared scale
  - BCSOR:031 BCSO:0109 | has provenance: who reported the symptom, directly or by proxy, and how
  - BCSOR:060 BCSO:0196 | recorded in: symptoms are documented in the clinical record
---
# BCSO:0190 Symptom

## 1. Identity
ID BCSO:0190, label Symptom, module M12 Healthcare Lifecycle, RC-3.0 parent Finding.
RC-3.0 definition: "Patient-experienced manifestation communicated directly or through a proxy/reporting process."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A finding whose source is the patient's experience, carried by a report. Parent Finding fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a patient experience, a communication path (direct or proxy), and a time. Thirst, light-headedness on standing, abdominal pain rated 7 of 10, and dyspnoea are symptoms.
- Sign BCSO:0189: identified by examiner or instrument. Test: could it be recorded without the patient's report?
- Observation record BCSO:0096: the stored report; the symptom is the interpreted manifestation.
- Manifestation BCSO:0095: the underlying feature; the symptom is its experienced and reported form.

## 4. Necessary conditions
- A manifestation experienced by the patient.
- A communication: patient report, proxy report, or a validated reporting instrument.
- Attribution to the patient, not to the reporter.

## 5. Required attributes
- `patient_ref`, `symptom_code`, `severity` with `scale_ref`, `onset`, `duration`, `reporter` (patient or proxy, and relation), `instrument_ref` where used, `time`, `language` or interpreter used.

## 6. Connections
- is_a Finding (release parent, BCSO:0098).
- updates belief in (BCSOR:034) BCSO:0124 Diagnosis: left shoulder-tip pain (Kehr's sign as reported pain) raises belief in splenic injury.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: 0 to 10 numeric rating scale for pain.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: patient, family member or paramedic as source.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.
- Incoming: Clinical condition BCSO:0188 manifests as it.

## 7. Domain profile bindings
SNOMED CT clinical findings code symptoms; validated patient-reported outcome instruments are coded as LOINC panels; HL7 FHIR R4 Observation or QuestionnaireResponse carries them [S1, high].

## 8. Physiological exemplar
In haemorrhage, reduced cerebral perfusion and volume loss produce light-headedness, thirst, nausea and anxiety; as loss increases, anxiety progresses to confusion and lethargy, which become signs as the patient loses the ability to report [S2, high]. Thirst follows hypovolaemia through angiotensin II and baroreceptor unloading [S3, high].

## 9. Failure and pathophysiology
Symptoms fail as evidence when the patient cannot report (intoxication, head injury, intubation), when a proxy misreports, or when language barriers distort the report [S4, moderate]. A missing symptom report is not an absent symptom (A12). Distracting injuries can mask abdominal pain in multiply injured patients [S2, high].

## 10. Observables and measurement
Pain intensity on a 0 to 10 numeric rating scale, dyspnoea scales, validated questionnaires. Patient-reported outcome measures require evidence of content validity, reliability and ability to detect change [S4, high].

## 11. Temporal behaviour
Symptoms are reported at a time and may describe a recall period ("in the last 24 hours"); the recall period is part of the measurement [S4, high]. Acute symptoms such as thirst change over minutes; recall reports smooth them. [authoring judgment]

## 12. Clinical reasoning use
Question: what does the patient experience that the examination cannot show? Ignoring symptoms misses early haemorrhage clues such as postural light-headedness before vital signs change. [authoring judgment]

## 13. Intervention and pharmacological evidence
In adults with acute abdominal pain (not specifically trauma), a Cochrane review of randomised trials found that opioid analgesia did not increase the risk of diagnostic error or of error in treatment decisions [Evidence: RCT] [S5, moderate]. Treating a symptom does not treat its condition; analgesia does not stop the haemorrhage. [authoring judgment]

## 14. Non-biological realization
An operator's report of "the controls feel sluggish" in an aircraft, an experience-based report that instruments may not yet show. Mapping kind: heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
Symptom σ = ⟨patient, c, severity on scale S, reporter r, t, recall window w⟩; as evidence, LR(σ, H) weighted by reporter reliability ρ(r) ∈ [0, 1].

## 16. Parameters and ranges
- numeric rating scale for pain | NRS | 0 to 10 | points | [S4, high]

## 17. Computational realization
A reported observation in RT06 (event-sourced state store) with reporter provenance; RT05 (semantic validator) refuses to merge proxy and patient reports without marking the source, and carries "not able to report" as UNKNOWN rather than absent; RT07 inference adapters may weight symptoms by reporter reliability. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Symptom; symptom reports enter P006 as evidence items but the class itself is not a predicate argument.

## 19. Executable check
`symptom_valid(s)` refuses a symptom with no reporter, refuses a severity value without its scale, and refuses to record "denies pain" when the patient was unable to report; that case is stored as UNKNOWN.

## 20. Falsifier
If recording reporter provenance and inability-to-report explicitly did not reduce the rate at which unreported symptoms were treated as absent, the provenance requirements in this record would be unsupported.

## 21. Competency questions
- Who reported this symptom, and could the patient report at that time?
- Which symptoms preceded the first abnormal vital sign?

## 22. Axiom bindings
- A03 Observation-state separation: the report is evidence about experience and state, not the state.
- A12 Uncertainty explicitness: inability to report is not absence of the symptom.
- A13 Provenance requirement: proxy and patient reports must be distinguishable for high-consequence use.

## 23. Source register
- S1: SNOMED International, SNOMED CT clinical finding hierarchy; HL7 International, FHIR Release 4 (4.0.1), 2019, Observation and QuestionnaireResponse resources.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; chapter 3, Shock, and abdominal and pelvic trauma chapter (abdominal chapter number and pages not verified); verified 2026-12-18.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia, ISBN 978-0-323-59712-8; chapter 29, Urine Concentration and Dilution; Regulation of Extracellular Fluid Osmolarity and Sodium Concentration, thirst (page not verified); verified 2026-12-18.
- S4: US Food and Drug Administration, 2009, Guidance for Industry: Patient-Reported Outcome Measures: Use in Medical Product Development to Support Labeling Claims.
- S5: Manterola C, Vial M, Moraga J and Astudillo P, 2011, Analgesia in patients with acute abdominal pain, Cochrane Database of Systematic Reviews 2011, issue 1, CD005660, doi:10.1002/14651858.CD005660.pub3; verified 2026-12-18.

## 24. Known gaps and limitations
The release definition allows a proxy, but does not say whether a proxy-reported symptom keeps full evidential weight; a profile must declare it. A patient's report of confusion versus an examiner's observation of confusion moves the same manifestation across the sign/symptom line. The Cochrane review covers acute abdominal pain broadly, not trauma specifically, so the analgesia claim is graded moderate.
S5 corrected 2026-12-18: the Cochrane review (CD005660.pub3) covers adults with acute abdominal pain, not trauma, and makes no recommendation; the field 13 claim was rewritten to its finding.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
