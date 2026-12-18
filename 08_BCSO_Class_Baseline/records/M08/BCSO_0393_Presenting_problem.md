---
id: BCSO:0393
label: Presenting problem
module: M08
parent: Information content entity
constraints: A02, A03, A12, A13
predicates: none
links:
  - BCSOR:105 BCSO:0187 | triggers: opens an assessment episode
  - BCSOR:044 BCSO:0118 | precedes: frames the first diagnostic question
  - BCSOR:103 BCSO:0095 | is about: the concern, complaint or detected anomaly as first reported
  - BCSOR:060 BCSO:0196 | recorded in: clinical documentation (chief complaint, referral reason, alert text)
  - BCSOR:025 BCSO:0380 | contributes to: triage, as the complaint that selects the triage pathway
---
# BCSO:0393 Presenting problem

## 1. Identity
ID BCSO:0393, label Presenting problem, module M08 Diagnostic Reasoning, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity stating the concern, complaint, or detected anomaly that initiates an assessment episode and frames its first diagnostic question."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: the statement that opens an episode, in the patient's or referrer's words or as an alert text. It is not the manifestation itself and not the diagnosis. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: "dizzy and fell" (chief complaint in the ED); "abnormal haemoglobin on routine bloods" (referral reason); an automated alert "lactate 4.2 mmol/L"; a patient's own words "I just don't feel right".
- Manifestation BCSO:0095 and Symptom BCSO:0190: what the patient has; the presenting problem is the statement of the concern that brings the case in, often only one of several manifestations later found.
- Diagnostic question BCSO:0118: formulated from the presenting problem to distinguish states; the presenting problem frames but does not equal it.
- Alert BCSO:0373: an information artifact from a detection rule; an alert can be a presenting problem when it opens an episode.
- Red flag BCSO:0379: a finding with a mandate; a presenting problem may contain one.

## 4. Necessary conditions
- A concern, complaint or detected anomaly stated by someone or something (patient, referrer, monitor).
- It opens an assessment episode.
- It frames the first diagnostic question. A finding discovered later in the episode is not the presenting problem.

## 5. Required attributes
- `text` (verbatim where possible), `source` (patient, carer, referrer, device, alert rule), `received_at` (A02), `coded_form` (optional, from a chief-complaint vocabulary), `episode_ref`, `reporter_reliability` (for example intoxicated, non-native speaker, interpreter used).

## 6. Connections
- is_a Information content entity (release parent).
- triggers (BCSOR:105) BCSO:0187 Assessment.
- precedes (BCSOR:044) BCSO:0118 Diagnostic question.
- is about (BCSOR:103) BCSO:0095 Manifestation.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.
- contributes to (BCSOR:025) BCSO:0380 Triage.

## 7. Domain profile bindings
Not warranted: chief-complaint vocabularies exist (local ED lists, some SNOMED CT findings), but none is a single standard for the class; a profile may bind the coded form.

## 8. Physiological exemplar
An older man presents with "dizzy, fell in the bathroom". Framed as a fall, the first diagnostic question is "injury?"; framed as dizziness, "arrhythmia or stroke?"; a blood count shows haemoglobin 78 g/L and melaena is found on examination: the problem was occult gastrointestinal bleeding with orthostatic hypotension [authoring judgment]. The NASEM conceptual model starts the diagnostic process when a patient experiences a health problem and engages with the health system; the first information gathered frames what follows [S1, high]. In classic studies, physicians generated diagnostic hypotheses within the first minutes from a few cues [S2, high].

## 9. Failure and pathophysiology
The presenting problem can mislead: framing effects carry the first label through the episode (diagnostic momentum), triage pathways are chosen by complaint, and atypical presentations (older adults with "weakness" in sepsis, women with non-chest-pain myocardial infarction) are misframed. Intoxication or language barriers distort it. [authoring judgment]

## 10. Observables and measurement
The verbatim text, its source and time. Quality is audited by agreement between the presenting problem and the final diagnosis category, and by rates of misframing in diagnostic error reviews. [authoring judgment]

## 11. Temporal behaviour
Fixed at the moment of presentation and kept verbatim; later reframing is a new diagnostic question, not an edit of the presenting problem. [authoring judgment]

## 12. Clinical reasoning use
Question: what brought this case in, in whose words, and what first question does it pose? It seeds the differential and selects the triage pathway. The error from ignoring its provenance is to treat a referrer's interpretation ("anxiety") as the complaint, or to let the first framing exclude alternatives. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: the presenting problem is the opening statement of an episode; no intervention or drug acts on it, though treatments may later change the manifestations it reports.

## 14. Non-biological realization
An incoming incident ticket, user query or anomaly alert that opens an investigation thread in an agent, kept verbatim with its source, and distinct from the root cause later found. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Presenting problem π = (text, source, t_0) with an induced initial distribution over hypotheses P_0(h | π) and an initial diagnostic question Q_0 = f(π). Framing is the dependence of the later posterior on π beyond the evidence it carries. [authoring judgment]

## 16. Parameters and ranges
Not warranted: the presenting problem is a text statement; it has no class-level numeric parameter a source states.

## 17. Computational realization
An immutable `PresentingProblem` record created in RT06 (event-sourced state store) when an episode opens, with source and time. RT07 (reasoning engine) uses it to seed the differential through the profile's complaint-to-hypothesis map; RT05 (semantic validator) refuses edits that overwrite the verbatim text and refuses a third-party interpretation stored as the patient's complaint without attribution. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0393 in its source basis; the presenting problem seeds the episode but is not an argument of a state predicate.

## 19. Executable check
`validate_presenting_problem(p)` requires text, source and time. It refuses an overwrite of the original text, refuses a presenting problem with no source, and refuses an episode without a presenting problem.

## 20. Falsifier
If the initial framing of a case had no effect on which hypotheses were generated or tested once the same evidence was available, the presenting problem would not frame the first diagnostic question as the definition claims.

## 21. Competency questions
- What brought this case in, from whom, and when?
- Which first diagnostic question and hypotheses did it seed?
- Did the final diagnosis fit the presenting problem, or was the case misframed?

## 22. Axiom bindings
- A02 State-time binding: the presenting problem is time-stamped at episode start.
- A03 Observation-state separation: the complaint is a report, not the underlying state.
- A12 Uncertainty explicitness: an unclear complaint is recorded as such, not normalized.
- A13 Provenance requirement: the source and reliability of the report are kept.

## 23. Source register
- S1: National Academies of Sciences, Engineering, and Medicine, 2015, Improving Diagnosis in Health Care, National Academies Press, Washington DC, doi:10.17226/21794; chapter 2 conceptual model.
- S2: Elstein AS, Shulman LS and Sprafka SA, 1978, Medical Problem Solving: An Analysis of Clinical Reasoning, Harvard University Press, Cambridge MA; page to confirm.

## 24. Known gaps and limitations
Release finding: the definition folds machine-detected anomalies into a class worded for clinical complaints; for alerts, the overlap with Alert BCSO:0373 is large and the boundary is the role (opening an episode), not the artifact. Triggers BCSOR:105 from an information artifact is a stretch of its domain (event, state, response or criterion). The haemorrhage exemplar is constructed, not a published case.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
