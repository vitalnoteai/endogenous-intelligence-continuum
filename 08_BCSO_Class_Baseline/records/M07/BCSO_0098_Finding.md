---
id: BCSO:0098
label: Finding
module: M07
parent: BCSO:0096
constraints: A03, A10
predicates: none
links:
  - BCSOR:029 BCSO:0113 | a finding is offered as support for a hypothesis
  - BCSOR:034 BCSO:0115 | a finding revises belief across the differential
  - BCSOR:060 BCSO:0196 | a finding is written into the clinical documentation
  - BCSOR:031 BCSO:0109 | has provenance: the finding traces back to the records it interprets and to who interpreted them
---
# BCSO:0098 Finding

## 1. Identity
ID BCSO:0098, label Finding, module M07 Observation & Evidence, RC-3.0 parent Observation record (BCSO:0096).
RC-3.0 definition: "An interpreted observation judged relevant to assessment, diagnosis, monitoring, or decision-making."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: an interpretation plus a relevance judgement attached to one or more observations. The RC-3.0 parent Observation record (BCSO:0096) is itself an information artifact, so the type is settled: a finding is a record, not the act of observing (BCSO:0236). [authoring judgment]

## 3. Scope and distinctions
An instance says what an observation means and that it matters for a task: "postural pulse increment of 32 beats/min, consistent with large-volume blood loss". The raw value alone is not a finding.
- Observation record BCSO:0096: the parent, which carries the result; a finding adds interpretation and relevance. Test: could the statement be wrong without the recorded value being wrong? If yes, it is a finding.
- Manifestation BCSO:0095: the feature in the patient; the finding is a judgement about it.
- Indicator BCSO:0099: a variable or pattern used as evidence in general; a finding is a particular interpreted instance.
- Evidence item BCSO:0100: a finding becomes an evidence item when offered for or against a named proposition.
- Sign BCSO:0189 and Symptom BCSO:0190: subclasses, observed by the clinician or reported by the patient.
- Diagnosis BCSO:0124: the conclusion that findings support; a finding is not a diagnosis.

## 4. Necessary conditions
- At least one underlying observation (record) that it interprets.
- An interpretation that could be disputed independently of the value.
- A judged relevance to a named task: assessment, diagnosis, monitoring or decision. An unremarkable value that nobody judged relevant is not a finding.

## 5. Required attributes
- `observations[]` (record references), `interpretation`, `relevance_to` (task or question, BCSO:0118 where diagnostic), `presence` (present, absent, uncertain; a pertinent negative is a finding), `interpreter`, `time` (A02), `provenance_ref`.

## 6. Connections
- is_a BCSO:0096 Observation record (RC-3.0 parent): the finding is the interpreted, relevance-judged form of what the record carries.
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: a postural pulse rise supports the hypothesis of significant hypovolaemia.
- updates belief in (BCSOR:034) BCSO:0115 Differential set: a positive FAST examination shifts belief toward intra-abdominal haemorrhage and away from other causes of shock.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation: findings enter the note and handoff.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: which records were interpreted, by whom, when.
- Incoming: Sign BCSO:0189 and Symptom BCSO:0190 are subclasses (release parents).

## 7. Domain profile bindings
In a SNOMED CT profile the top concept 404684003 |Clinical finding (finding)| and its descendants cover clinical findings, for example 3424008 |Tachycardia (finding)| [S1, high].

## 8. Physiological exemplar
In suspected blood loss, a postural pulse increment of 30 beats/min or more, or severe postural dizziness, was the most useful bedside finding for large-volume loss, whereas supine tachycardia and supine hypotension were often absent [S2, moderate]. In the trauma bay, a positive FAST scan with a systolic pressure of 85 mmHg is a finding relevant to the decision to go to theatre [S3, high].

## 9. Failure and pathophysiology
Reasoning about findings fails when interpretation is mistaken for observation (A03), when pertinent negatives are not recorded and their absence is read as normal (A12), when findings that share a source are counted as independent, and when one striking finding anchors the differential [authoring judgment]. Supine vital signs can be normal in moderate blood loss, so their normality is a weak negative finding [S2, moderate].

## 10. Observables and measurement
A finding is not measured directly; its diagnostic value is measured by sensitivity, specificity and likelihood ratios against a reference standard [S2, moderate]. Inter-observer agreement (kappa) measures the reliability of the interpretation [authoring judgment].

## 11. Temporal behaviour
A finding is anchored to the time of the observations it interprets. It can be superseded when new observations change the interpretation, and its relevance changes as the question changes. [authoring judgment]

## 12. Clinical reasoning use
Question: which observations matter for this decision, and what do they mean? The error from ignoring the class is either drowning in uninterpreted data or treating an interpretation as if it were a direct observation. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a finding is an interpreted information artifact; interventions are justified by findings but do not act on them.

## 14. Non-biological realization
An alert in a security operations centre that a log pattern matches a known intrusion signature, judged relevant to incident triage. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A finding is a tuple (O, φ, q, ρ) where O is a set of observation records, φ an interpretation function mapping O to a proposition, q the task, and ρ a relevance judgement. Its effect on a hypothesis H is summarised by a likelihood ratio LR = P(finding | H) / P(finding | not H). [S2, moderate]

## 16. Parameters and ranges
- postural pulse increment treated as positive | ΔHR_post | 30 or more | beats/min | [S2, moderate]
- systolic pressure threshold used in ATLS-style triage of shock | SBP_low | 90 | mmHg | [S3, high]

## 17. Computational realization
A `Finding` assertion in RT06 (event-sourced state store) that cites its observation records and interpreter. RT05 (semantic validator) refuses a finding with no cited observation, and keeps the finding separate from the hypothesis it supports (A10). RT08 (planner) reads findings with their likelihood ratios to rank diagnostic actions. [authoring judgment]

## 18. Predicate roles
No release predicate names Finding. P017 ReassessmentRequired reopens the differential on "material new evidence", which often arrives as a finding, so the class is an indirect input. [authoring judgment]

## 19. Executable check
`validate_finding(f)` refuses a finding with no cited observation record, refuses one with no relevance target, and refuses to record an absent finding by omission: an absent finding must be stated as presence = absent, otherwise it stays UNKNOWN (A12).

## 20. Falsifier
If a finding's interpretation is contradicted by a reference standard at a rate no better than chance across a representative sample (likelihood ratio indistinguishable from 1), it is not a finding relevant to that question.

## 21. Competency questions
- Which observation records does this finding interpret, and who interpreted them?
- Which hypotheses does the finding support or weaken, and how strongly?
- Which pertinent negatives have been recorded, and which are simply missing?

## 22. Axiom bindings
- A03 Observation-state separation: the finding is an interpretation, distinct from the state.
- A10 Mechanism/evidence distinction: a finding supports a mechanism hypothesis but is represented separately from it.

## 23. Source register
- S1: SNOMED International, SNOMED CT International Edition, release 2026-07-01, concepts 404684003 |Clinical finding (finding)| and 3424008 |Tachycardia (finding)|, both active (checked on the HL7 terminology server tx.fhir.org); verified 2026-12-18.
- S2: McGee S, Abernethy WB and Simel DL, 1999, Is this patient hypovolemic? Journal of the American Medical Association 281(11):1022 to 1029.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock and abdominal trauma chapters (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C025 replaced the parent "Observation", which was not a BCSO class and could be read either as the record or as the act, with Observation record (BCSO:0096), and did the same for Observed response BCSO:0148, so the type ambiguity this record worked around is resolved in the release. The relation set has no "interprets" or "derived from" relation from a finding to its observation records, so this record uses has provenance as the nearest link. BCSOR:029 and BCSOR:030 take a proposition or hypothesis as target, which fits; but a finding that is relevant to monitoring rather than diagnosis has no clean target.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
