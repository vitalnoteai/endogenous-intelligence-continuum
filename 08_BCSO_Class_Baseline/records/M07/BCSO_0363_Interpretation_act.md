---
id: BCSO:0363
label: Interpretation act
module: M07
parent: Process
constraints: A03, A13, A41, A44, A45
predicates: none
links:
  - BCSOR:044 BCSO:0236 | follows: interpretation follows the observation act that produced the record it reads
  - BCSOR:075 BCSO:0098 | the interpretation act has findings as its result
  - BCSOR:054 BCSO:0172 | performed by: a declared reader, human or algorithm
  - BCSOR:018 BCSO:0247 | the reading is constrained by the declared reference interval or reference criteria it applies
  - BCSOR:018 BCSO:0826 | the reading is constrained by a versioned knowledge base (criteria, atlas, model weights)
  - BCSOR:055 BCSO:0175 | an algorithmic or trainee reading may be reviewed by a human reader
---
# BCSO:0363 Interpretation act

## 1. Identity
ID BCSO:0363, label Interpretation act, module M07 Observation & Evidence, release parent Process (upper level), tier 2.
Release definition (RC-3.0 draft): "A process that converts an observation record into one or more findings by applying a declared knowledge base, reference and reader to the recorded data."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process with an information artifact as input and findings as output. Parent Process fits. It is distinct from acquisition: the same ECG can be read many times by different readers. [authoring judgment]

## 3. Scope and distinctions
An instance names the input record, the reader, the knowledge base and reference used, and the findings: "the emergency physician reads a 12-lead ECG against standard criteria and records sinus tachycardia 128 per minute, no ST elevation".
- Observation act BCSO:0236 and Measurement act BCSO:0237: acquire the record; interpretation reads it. Test: is new data acquired from the feature of interest?
- Assessment BCSO:0187: integrates many findings into a clinical judgment; interpretation turns one record into findings.
- Diagnosis BCSO:0124: a conclusion about the condition; an interpretation yields findings that are evidence for it.
- Finding BCSO:0098: the output.

## 4. Necessary conditions
- An existing observation record as input.
- A declared reader (person, team or algorithm with version).
- A declared knowledge base or criteria, and reference where relevant.
- One or more findings as output (including "no abnormality").

## 5. Required attributes
- `input_record_ref`, `reader_ref` (with role and qualification or model version), `knowledge_base_ref` (version), `reference_ref`, `findings[]`, `confidence` per finding, `time`, `blinding` (to clinical context or not), `review_ref`.

## 6. Connections
- is_a Process (release parent, upper level).
- follows (BCSOR:044) BCSO:0236 Observation act.
- has result (BCSOR:075) BCSO:0098 Finding.
- performed by (BCSOR:054) BCSO:0172 Agent.
- constrained by (BCSOR:018) BCSO:0247 Reference interval.
- constrained by (BCSOR:018) BCSO:0826 Knowledge base version.
- reviewed by (BCSOR:055) BCSO:0175 Human review.
- Incoming: Surveillance BCSO:0801 has it as a process.

## 7. Domain profile bindings
Not warranted: clinical profiles code the findings and the report type (LOINC report codes), not the reading process as a class.

## 8. Physiological exemplar
In a bleeding trauma patient, the bedside ultrasound (FAST) images are acquired once and then interpreted for free intraperitoneal fluid; the ECG is acquired by the machine and interpreted by both its algorithm and the physician. Computer ECG interpretation is useful but has a meaningful error rate, notably for arrhythmias, so physician over-reading is recommended [S1, moderate].

## 9. Failure and pathophysiology
Interpretation fails by reader variability, by applying the wrong reference (adult criteria to a child), by context bias (knowing the clinical question changes the reading), by satisfaction of search (stopping after the first abnormality), and by automation bias when a human accepts an algorithm's read without checking [S1, moderate] [authoring judgment].

## 10. Observables and measurement
Inter-reader and intra-reader agreement, measured by Cohen's kappa for categorical findings [S2, high]; discrepancy rates against a reference reading; time to interpretation.

## 11. Temporal behaviour
Interpretation latency matters: an unread record carries no findings. A record may be re-interpreted later with a newer knowledge base, producing a new interpretation act, not an overwrite. [authoring judgment]

## 12. Clinical reasoning use
Question: who read this, with what rules, and would another reader agree? Ignoring the class merges the data with one reader's opinion, hiding reader variability and making AI-read and human-read findings indistinguishable. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: interpretation is a reading process; drugs do not act on it, and reader training or decision support are process changes covered elsewhere.

## 14. Non-biological realization
An inference pass that turns raw telemetry or log lines into labelled incidents, with the model version and rule set recorded so the reading can be replayed [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
A function I: (record r, knowledge base K_v, reference ref, reader ρ) → set of findings F with confidences. Agreement between two readers on categorical findings: κ = (p_o − p_e)/(1 − p_e), with p_o observed agreement and p_e agreement expected by chance [S2, high].

## 16. Parameters and ranges
- inter-reader agreement on a categorical finding | kappa | −1 to 1 | dimensionless | [S2, high]

## 17. Computational realization
An `InterpretationAct` event in RT06 (event-sourced state store) `{input_record_ref, reader_ref, kb_version, reference_ref, findings[], t}`; each finding carries `derived_from` this act. RT03 (ontology and profile resolver) supplies the knowledge base and reference versions; RT05 (semantic validator) refuses findings without a declared reader and knowledge base version; RT09 (assurance kernel) requires human review of algorithmic reads where the profile says so. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Interpretation act; its findings feed P006 EvidenceSufficient, which checks their provenance rather than taking the act as an argument.

## 19. Executable check
`interpret(record, reader, kb, reference)` refuses a missing reader or knowledge base version, refuses a reference whose declared population excludes the subject, and refuses to overwrite a previous interpretation in place.

## 20. Falsifier
If findings were identical regardless of reader, knowledge base version and reference across a representative set of records, the act adds nothing beyond the record and could be collapsed into it.

## 21. Competency questions
- Who interpreted this record, with which criteria and version?
- Would an independent reader agree?
- Was this finding produced by an algorithm, and was it reviewed?

## 22. Axiom bindings
- A03 Observation-state separation: the record, the reading and the state are three different things.
- A13 Provenance requirement: findings must trace to reader and knowledge base.
- A41 Observation act/result separation: interpretation is a further act on a result.
- A44 Procedure dependence: the criteria used change the finding.
- A45 Reference contextuality: the reference applied must fit the subject.

## 23. Source register
- S1: Schläpfer J and Wellens HJ, 2017, Computer-interpreted electrocardiograms: benefits and limitations, Journal of the American College of Cardiology 70(9):1183 to 1192.
- S2: Cohen J, 1960, A coefficient of agreement for nominal scales, Educational and Psychological Measurement 20(1):37 to 46.

## 24. Known gaps and limitations
Release finding: BCSOR:075 has result is declared for observation acts; interpretation is used here as its subject, which stretches the domain. Either declare Interpretation act a kind of observation act or widen BCSOR:075. No relation reads "reads" or "has input" from the act to the observation record BCSO:0096; the input is an attribute. Wished relation: "has input / input to".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
