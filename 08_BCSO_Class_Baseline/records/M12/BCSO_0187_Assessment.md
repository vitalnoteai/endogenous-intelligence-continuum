---
id: BCSO:0187
label: Assessment
module: M12
parent: Process
constraints: A03, A11, A12, A41
predicates: none
links:
  - BCSOR:001 BCSO:0186 | part of: assessments take place within an encounter
  - BCSOR:074 BCSO:0238 | observes: an assessment is directed at the patient's features of interest
  - BCSOR:075 BCSO:0098 | has result: the assessment yields interpreted findings
  - BCSOR:036 BCSO:0188 | diagnoses: the interpretation characterizes a clinical condition
  - BCSOR:034 BCSO:0115 | updates belief in: findings re-weight the maintained differential
  - BCSOR:060 BCSO:0196 | recorded in: the assessment and its reasoning are documented
---
# BCSO:0187 Assessment

## 1. Identity
ID BCSO:0187, label Assessment, module M12 Healthcare Lifecycle, RC-3.0 parent Process.
RC-3.0 definition: "Structured acquisition and interpretation of information to characterize health state, function, risk, needs, or response."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process with two phases, acquisition and interpretation, producing information artifacts. Parent Process fits; it is narrower than Observation act BCSO:0236 because it includes interpretation. [authoring judgment]

## 3. Scope and distinctions
An instance needs a declared structure (protocol, checklist or tool), acquisition of information, and an interpretation that characterizes state, function, risk, needs or response. The ATLS primary survey (airway, breathing, circulation, disability, exposure) is one.
- Observation act BCSO:0236: acquisition only. Test: does the process end in an interpretive characterization?
- Diagnostic test BCSO:0119: a planned process answering a diagnostic question; an assessment may use several tests and also assess needs or function.
- Diagnosis BCSO:0124: the conclusion, an information artifact; the assessment is the process that can produce it.
- Diagnostic revision BCSO:0132: the change of a diagnosis; a repeat assessment can trigger it.

## 4. Necessary conditions
- A declared structure or method; unstructured glances are observations, not assessments.
- Acquired information from the patient, proxy, record or instrument.
- An interpretation that names what is characterized (state, function, risk, needs or response).

## 5. Required attributes
- `patient_ref`, `encounter_ref`, `method_ref` (tool, protocol, version), `performer`, `inputs[]`, `findings[]`, `interpretation`, `uncertainty`, `time`.

## 6. Connections
- is_a Process (release parent, upper level).
- part of (BCSOR:001) BCSO:0186 Encounter: the primary survey within the ED visit.
- observes (BCSOR:074) BCSO:0238 Feature of interest: the patient's circulation, the abdomen on FAST.
- has result (BCSOR:075) BCSO:0098 Finding: "pulse 128, cool peripheries, free fluid in Morison's pouch".
- diagnoses (BCSOR:036) BCSO:0188 Clinical condition: haemorrhagic shock.
- updates belief in (BCSOR:034) BCSO:0115 Differential set: haemorrhage versus tension pneumothorax versus tamponade versus neurogenic shock.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.

## 7. Domain profile bindings
HL7 FHIR R4 ClinicalImpression represents an assessment with its findings and summary; standardized instruments are coded in LOINC as panels [S1, high]. Clean match only when the profile uses ClinicalImpression; many systems record assessments as notes. [authoring judgment]

## 8. Physiological exemplar
In the ATLS primary survey of a haemorrhaging patient, circulation is assessed by level of consciousness, skin colour, pulse rate and character, and external bleeding, and a FAST examination looks for intraperitoneal fluid [S2, high]. Pulse 128, systolic 88 mmHg, anxious-confused, with positive FAST, characterizes class III haemorrhage with an abdominal source [S2, high].

## 9. Failure and pathophysiology
An assessment fails by acquisition error (missed sign, faulty instrument), by premature closure (one hypothesis kept, others dropped, A11), or by collapsing missing data into normal (A12). In haemorrhage, a normal heart rate in a beta-blocked or elderly patient, or bradycardia in phase II decompensation near 30 percent loss, can be misread as reassuring [S2, high] [S3, moderate].

## 10. Observables and measurement
Inputs are signs, symptoms, biomarkers and scores; outputs are findings and an interpretation with confidence. Structured instruments define scoring rules, for example the Glasgow Coma Scale from 3 to 15 [S4, high].

## 11. Temporal behaviour
Seconds (a rapid triage look) to hours (a comprehensive geriatric assessment). In trauma the primary survey is repeated after every intervention and on any deterioration, so assessment is iterative rather than single [S2, high].

## 12. Clinical reasoning use
Question: what is this patient's state, risk and need now, and what does it rule in or out? Ignoring the class leaves findings uninterpreted and lets the differential collapse without explicit reasoning. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an assessment informs interventions but is not itself treated, dosed or acted on by drugs.

## 14. Non-biological realization
A structured incident triage in a network operations centre: checklist-driven data gathering, then a severity characterization. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Assess: (I, M) → (F, C, U), where I is acquired information, M the declared method, F the findings, C the characterization, and U its uncertainty; for diagnostic characterization, C may be a posterior P(H_k | F) over the differential H.

## 16. Parameters and ranges
- Glasgow Coma Scale range | GCS | 3 to 15 | points | [S4, high]
- GCS at or below which airway protection is usually indicated in trauma | GCS_airway | 8 | points | [S2, high]

## 17. Computational realization
An assessment record created by RT05 (semantic validator) from observation events, with method version resolved by RT03 (ontology and profile resolver); findings go to RT06 (event-sourced state store) as evidence, never as state (A03); RT07 inference adapters may compute posteriors, and RT11 (monitor) schedules reassessment after interventions. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Assessment; its findings feed P006 and P017 as evidence, but the class itself is not an argument.

## 19. Executable check
`assessment_valid(a)` refuses an assessment with no method reference, refuses an interpretation with no linked findings, and refuses to record an unassessed element as normal; missing elements are carried as UNKNOWN (A12).

## 20. Falsifier
If repeated structured assessments after each intervention detected no more deteriorations, or no earlier, than unstructured observation in the same setting, the structuring requirement in this class would be unsupported.

## 21. Competency questions
- What does the primary survey say about circulation, and which findings support it?
- Which hypotheses in the differential has this assessment weakened, and which remain?

## 22. Axiom bindings
- A03 Observation-state separation: findings are evidence about the state, not the state.
- A11 Differential preservation: the interpretation keeps competing hypotheses until excluded.
- A12 Uncertainty explicitness: unassessed or missing elements are not recorded as normal.
- A41 Observation act/result separation: the assessment process is distinct from its findings record.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (4.0.1), 2019, ClinicalImpression resource definition; Regenstrief Institute, LOINC panels for assessment instruments.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; initial assessment chapter and chapter 3, Shock, Table 3.1 (initial assessment chapter number and pages not verified); verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: Teasdale G and Jennett B, 1974, Assessment of coma and impaired consciousness: a practical scale, Lancet 2(7872):81 to 84.

## 24. Known gaps and limitations
The release definition joins acquisition and interpretation in one process; systems that separate nursing data capture from physician interpretation will split one assessment across actors, and a profile must decide which counts. Overlap with Diagnostic test BCSO:0119 and Observation act BCSO:0236 is resolved only by the interpretation criterion.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
