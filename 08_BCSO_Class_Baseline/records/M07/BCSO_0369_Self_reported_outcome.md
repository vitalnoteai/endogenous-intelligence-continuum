---
id: BCSO:0369
label: Self-reported outcome
module: M07
parent: BCSO:0097
constraints: A03, A13, A42, A46
predicates: none
links:
  - BCSOR:104 BCSO:0233 | assesses: the self-report assesses the realized outcome as experienced by the subject
  - BCSOR:103 BCSO:0190 | is about: self-reports are the reference measurement of symptoms
  - BCSOR:080 BCSO:0243 | the value is recorded on a declared scale (numeric rating, Likert, visual analogue)
  - BCSOR:031 BCSO:0109 | the record carries provenance stating that the subject, not a proxy or clinician, reported it
---
# BCSO:0369 Self-reported outcome

## 1. Identity
ID BCSO:0369, label Self-reported outcome, module M07 Observation & Evidence, release parent BCSO:0097 Measurement record, tier 2.
Release definition (RC-3.0 draft): "An outcome assessment whose value is reported directly by the subject about its own state or function, without interpretation by another observer."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact: a measurement record whose observer is the subject. The release parent Measurement record fits the artifact; the definition calls it an outcome assessment, which is a sibling class (BCSO:0234), so parent and definition pull different ways (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the subject, the instrument and scale, the construct, the time and the recall period: "pain 8 of 10 on a numeric rating scale reported by a patient with a femoral fracture, at rest, now".
- Symptom BCSO:0190: the subjective experience; the self-report is a measurement of it (A03).
- Sign BCSO:0189: observed by another; a clinician-rated scale is not self-reported.
- Measurement record BCSO:0097: the parent; here the observer and the subject coincide.
- Outcome assessment BCSO:0234: the assessment of a realized outcome; a self-report used as an endpoint is one.
- Proxy report: someone else reports about the subject (parent for a child); excluded by the definition.

## 4. Necessary conditions
- The subject is the reporter.
- The value is not amended or interpreted by another observer before recording.
- A declared instrument or question, scale and recall period.

## 5. Required attributes
- `subject_ref`, `instrument_ref` (version, language), `construct`, `scale` and anchors, `value`, `recall_period`, `mode` (interview, paper, electronic), `time`, `reporter` = subject (provenance; A13), `assistance` (none, read aloud).

## 6. Connections
- is_a BCSO:0097 Measurement record (release parent).
- assesses (BCSOR:104) BCSO:0233 Outcome realization.
- is about (BCSOR:103) BCSO:0190 Symptom.
- has scale (BCSOR:080) BCSO:0243 Measurement scale.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.

## 7. Domain profile bindings
Clinical profile: LOINC holds codes for standard patient-reported instruments and items (for example PROMIS short forms); bind to the specific instrument code, not to this class (codes to confirm per instrument) [authoring judgment].

## 8. Physiological exemplar
A trauma patient with haemorrhage and a long-bone fracture reports pain on an 11-point numeric rating scale; on that scale a reduction of about 2 points or about 30% corresponds to a clinically important improvement in chronic pain studies [S1, moderate]. The FDA defines a patient-reported outcome as a report coming directly from the patient about the status of their health condition, without amendment or interpretation by a clinician or anyone else [S2, high]. Thirst and breathlessness in haemorrhage are also only accessible by self-report [authoring judgment].

## 9. Failure and pathophysiology
Self-report fails when the subject cannot report (reduced consciousness in decompensated shock, sedation, intubation), when language or literacy limits the instrument, under recall bias over long recall periods, and under social desirability. Ignoring it fails too: function and quality of life cannot be inferred from physiology [S2, high] [authoring judgment].

## 10. Observables and measurement
Validated instruments with known reliability, validity and responsiveness, a declared recall period and mode; minimal important differences are instrument- and population-specific [S1, moderate] [S2, high].

## 11. Temporal behaviour
Momentary reports (pain now) change within minutes with analgesia; recall-based reports (past 7 days) smooth over fluctuations. Repeated reports form a trajectory [authoring judgment].

## 12. Clinical reasoning use
Question: how does the patient say they are? For symptoms, function and quality of life, the self-report is the reference standard; overriding it with observer impressions underestimates pain and distress. [authoring judgment]

## 13. Intervention and pharmacological evidence
Analgesic efficacy is established against self-reported pain intensity, and labelling claims for symptom benefit rest on validated patient-reported outcome instruments [Evidence: guideline] [S2, high].

## 14. Non-biological realization
An agent's introspective self-report or self-assessed confidence, which must be calibrated against external measurement before it is used as an outcome [authoring judgment]. Mapping kind: heuristic (there is no subjective experience claim); TM0.

## 15. Mathematical representation
Reported value r = q(s, recall, instrument) + e_report, where s is the subject's experienced state, q the response function of the instrument and e_report response error. Change is judged against the minimal important difference: improvement if (r_before − r_after) ≥ MID. [authoring judgment]

## 16. Parameters and ranges
- clinically important reduction on an 11-point pain NRS, absolute | MID_NRS_abs | about 2 | points | [S1, moderate]
- clinically important reduction on an 11-point pain NRS, relative | MID_NRS_rel | about 30 | % | [S1, moderate]

## 17. Computational realization
A `SelfReport` record extending the measurement record with `instrument`, `recall_period`, `mode`, `reporter = subject`. RT05 (semantic validator) refuses a record labelled self-reported whose reporter is not the subject, and refuses comparison across instruments or recall periods without a crosswalk; RT11 (monitor) tracks trajectories against the minimal important difference. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Self-reported outcome; such records can feed recovery criteria assessed under P009 Recovered, but are not its arguments.

## 19. Executable check
`record_self_report(subject, instrument, value)` refuses a value entered by another person as self-report (proxy must be declared as proxy), refuses a value outside the scale range, and refuses when the instrument version or recall period is missing.

## 20. Falsifier
If observer ratings predicted subjects' functional outcomes and treatment decisions as well as self-reports did for symptoms and quality of life, the class would not need its separate standing.

## 21. Competency questions
- Did the patient report this themselves, on which instrument and recall period?
- Is the change larger than the minimal important difference?
- Could the patient report at that time, or is a proxy needed?

## 22. Axiom bindings
- A03 Observation-state separation: the report measures the experienced state but is not it.
- A13 Provenance requirement: who reported is central to the meaning.
- A42 Measurement determinacy: instrument, scale and recall period are declared.
- A46 Outcome realization distinction: the report assesses an outcome realization; it is not the outcome itself.

## 23. Source register
- S1: Farrar JT, Young JP Jr, LaMoreaux L, Werth JL and Poole RM, 2001, Clinical importance of changes in chronic pain intensity measured on an 11-point numerical pain rating scale, Pain 94(2):149 to 158.
- S2: US Food and Drug Administration, 2009, Guidance for industry. Patient-reported outcome measures: use in medical product development to support labeling claims, FDA (December 2009).

## 24. Known gaps and limitations
Release finding: the definition calls the class "an outcome assessment", but the parent is Measurement record BCSO:0097 rather than Outcome assessment BCSO:0234; self-reports are also used for diagnosis and monitoring, not only outcomes. Suggest either parent BCSO:0234 with the current definition, or keep BCSO:0097 and define it as "a measurement record whose value is reported directly by the subject". The pain MID in S1 was derived in chronic pain trials; acute trauma pain may differ.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
