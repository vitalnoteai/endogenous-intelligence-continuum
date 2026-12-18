---
id: BCSO:0189
label: Sign
module: M12
parent: Finding
constraints: A03, A09, A41, A45
predicates: none
links:
  - BCSOR:010 BCSO:0236 | sensed by: a sign is identified through an observation act by an examiner or instrument
  - BCSOR:082 BCSO:0247 | has reference interval: a measured sign is interpreted against a declared reference region
  - BCSOR:035 BCSO:0115 | discriminates among: a sign separates competing hypotheses in the differential
  - BCSOR:034 BCSO:0124 | updates belief in: a sign revises the belief in a diagnosis
  - BCSOR:060 BCSO:0196 | recorded in: signs are documented in the clinical record
---
# BCSO:0189 Sign

## 1. Identity
ID BCSO:0189, label Sign, module M12 Healthcare Lifecycle, RC-3.0 parent Finding.
RC-3.0 definition: "Observable or measurable manifestation identified by an examiner, instrument, or validated process."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An interpreted observation of a manifestation, identified from outside the patient's experience. Parent Finding fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a manifestation, an identifying examiner, instrument or validated process, and a time. Heart rate 128 beats/min by monitor, capillary refill 4 s by examiner, and pallor are signs.
- Symptom BCSO:0190: experienced and reported by the patient or a proxy. Test: who identifies it? Dizziness is a symptom; a postural fall in blood pressure is a sign.
- Biomarker BCSO:0191: a measured characteristic used as an indicator with a declared context of use; lactate is both a measured sign and a biomarker, depending on use.
- Manifestation BCSO:0095: the underlying feature; the sign is the identified finding of it.
- Measurement record BCSO:0097: the stored value; the sign is its clinical interpretation as a manifestation.

## 4. Necessary conditions
- A manifestation present in the patient.
- Identification by an examiner, instrument or validated process, not only by patient report.
- Clinical interpretation as a manifestation, not only a raw value.

## 5. Required attributes
- `patient_ref`, `observable` (code), `value` or `present/absent`, `unit` where quantitative, `method` (examiner, device, procedure), `body_site` where relevant, `time`, `reference_interval_ref`, `interpretation`.

## 6. Connections
- is_a Finding (release parent, BCSO:0098).
- sensed by (BCSOR:010) BCSO:0236 Observation act: palpation, auscultation, monitor acquisition.
- has reference interval (BCSOR:082) BCSO:0247 Reference interval: adult resting heart rate 60 to 100 beats/min.
- discriminates among (BCSOR:035) BCSO:0115 Differential set: distended neck veins point toward tension pneumothorax or tamponade and away from pure hypovolaemia.
- updates belief in (BCSOR:034) BCSO:0124 Diagnosis: positive FAST raises belief in intraperitoneal haemorrhage.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.
- Incoming: Clinical condition BCSO:0188 manifests as it; Decompensation BCSO:0074 manifests as it.

## 7. Domain profile bindings
LOINC codes vital-sign observables (for example 8867-4 Heart rate, 8480-6 Systolic blood pressure) and SNOMED CT codes examination findings; HL7 FHIR R4 Observation with the vital-signs profile carries them [S1, high].

## 8. Physiological exemplar
In haemorrhage the signs track compensation: tachycardia, narrowed pulse pressure from raised diastolic pressure and reduced stroke volume, cool pale skin, delayed capillary refill, and oliguria; systolic hypotension usually appears only in class III [S2, high]. Near 30 percent loss a vasovagal-like phase II can produce relative bradycardia with falling pressure [S3, moderate] [S4, moderate].

## 9. Failure and pathophysiology
Signs fail as evidence when absent despite the condition: no tachycardia under beta-blockade, with a pacemaker, in athletes, or in the elderly [S2, high]. The known lesson from the case test: a falling heart rate in a bleeding patient may be phase II decompensation, not recovery; heart rate alone is not a valid measure of compensatory effort [S3, moderate]. Inter-observer variation in examination signs such as capillary refill is substantial [S5, moderate].

## 10. Observables and measurement
Heart rate (beats/min), blood pressure (mmHg), respiratory rate (breaths/min), capillary refill (s), urine output (mL/kg/h), skin temperature and colour, level of consciousness. Device signs depend on method: non-invasive cuff pressures diverge from arterial line values in shock [S2, high].

## 11. Temporal behaviour
Signs change on a scale of seconds (heart rate) to hours (urine output); single values mislead, trends inform. A sign is valid only at its observation time. [authoring judgment]

## 12. Clinical reasoning use
Question: what does the examiner or instrument see that supports or weakens each hypothesis? The error from ignoring sign provenance is reading a "normal" pressure from a mis-sized cuff, or a falling heart rate, as reassurance. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a sign is a finding that guides intervention; interventions act on the underlying state, and suppressing a sign is not treatment.

## 14. Non-biological realization
An alarm or gauge reading interpreted by an operator as evidence of a fault, such as rising bearing temperature in a turbine. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Sign s = ⟨observable o, value y, unit u, method m, t⟩ with interpretation I(y | RI_ctx) ∈ {low, normal, high, abnormal}; its diagnostic weight is a likelihood ratio LR = P(s | H) / P(s | ¬H).

## 16. Parameters and ranges
- adult resting heart rate reference interval | HR_ref | 60 to 100 | beats/min | [S2, high]
- normal capillary refill time, adult | CRT_norm | 2 or less | s | [S5, moderate]
- blood loss near which phase II relative bradycardia can appear | L_phaseII | about 30 | percent of blood volume | [S3, moderate]

## 17. Computational realization
A typed observation in RT06 (event-sourced state store) with method and unit; RT04 (type and unit checker) enforces units; RT05 (semantic validator) keeps the sign as evidence separate from the state it indicates and refuses to compute a compensatory-effort proxy from heart rate alone; RT11 (monitor) treats a falling heart rate with falling pressure as a possible decompensation event. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Sign; signs are evidence inputs to P002 and P004 through their conjuncts but the class is not a predicate argument.

## 19. Executable check
`sign_valid(s)` refuses a quantitative sign with no unit or method, refuses interpretation against a reference interval whose population does not match the patient, and refuses to read a heart-rate fall as relief when blood pressure or perfusion signs are also falling.

## 20. Falsifier
If in a haemorrhage cohort a falling heart rate with falling pressure were followed by improvement as often as by deterioration, the warning attached to heart-rate falls in this record would be wrong.

## 21. Competency questions
- Which signs support compensation, and which suggest decompensation?
- Was this blood pressure measured by cuff or arterial line, and when?

## 22. Axiom bindings
- A03 Observation-state separation: a sign is evidence about the state, not the state.
- A09 Many-to-many manifestation: tachycardia arises from haemorrhage, sepsis, pain or anxiety.
- A41 Observation act/result separation: the examination is distinct from the recorded sign.
- A45 Reference contextuality: reference intervals for signs differ by age, pregnancy and conditioning.

## 23. Source register
- S1: Regenstrief Institute, LOINC vital signs codes; HL7 International, FHIR Release 4 (4.0.1), 2019, Observation vital-signs profile.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; chapter 3, Shock (page not verified); verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: Barcroft H, Edholm OG, McMichael J and Sharpey-Schafer EP, 1944, Posthaemorrhagic fainting: study by cardiac output and forearm flow, Lancet 1944, vol. I, 489 to 491 (volume and pages confirmed from citing literature; DOI not verified); verified 2026-12-18.
- S5: Pickard A, Karlen W and Ansermino JM, 2011, Capillary refill time: is it still a useful clinical sign?, Anesthesia and Analgesia 113(1):120 to 123.

## 24. Known gaps and limitations
The release definition includes "validated process", which blurs signs and biomarkers; the distinction here rests on context of use. No release relation expresses "identified by method" apart from sensed by. Reference intervals for heart rate in trained athletes and older adults are wider than the adult default.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
