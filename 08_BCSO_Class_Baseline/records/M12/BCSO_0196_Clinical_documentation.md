---
id: BCSO:0196
label: Clinical documentation
module: M12
parent: Information content entity
constraints: A13, A26, A33, A35
predicates: none
links:
  - BCSOR:031 BCSO:0109 | has provenance: each entry carries author, time, source and amendment history
  - BCSOR:054 BCSO:0172 | performed by: documentation is authored by identified clinicians or devices
  - BCSOR:055 BCSO:0175 | reviewed by: entries can be co-signed or attested through human review
  - BCSOR:061 BCSO:0198 | supports code: documented diagnoses and procedures are the source for coding assertions
  - BCSOR:062 BCSO:0199 | supports claim: documentation substantiates the services billed on a claim
  - BCSOR:029 BCSO:0197 | evidence for: documentation is the evidence for a medical necessity assertion
---
# BCSO:0196 Clinical documentation

## 1. Identity
ID BCSO:0196, label Clinical documentation, module M12 Healthcare Lifecycle, RC-3.0 parent Information content entity.
RC-3.0 definition: "Authoritative or supporting record of clinical observations, reasoning, decisions, services, and outcomes."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact, typically composed of entries with authors and times. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs content about observations, reasoning, decisions, services or outcomes, an identified author or source, and a time. The ED trauma record, the operative note for splenectomy, the transfusion record and the discharge summary are instances.
- Observation record BCSO:0096: one stored observation; documentation can aggregate many and adds reasoning and decisions.
- Audit trail BCSO:0182: the record of system actions on data; documentation is the clinical content itself.
- Provenance record BCSO:0109: metadata about origin; documentation carries provenance but is not provenance.
- Coding assertion BCSO:0198: derived from documentation; it must not add facts the documentation lacks.

## 4. Necessary conditions
- Clinical content: observation, reasoning, decision, service or outcome.
- An identified author, device or source.
- A time of authorship, and the time the content refers to where different.

## 5. Required attributes
- `patient_ref`, `encounter_ref`, `type` (note, report, summary, record), `author`, `authored_at`, `refers_to_time`, `sections[]`, `status` (preliminary, final, amended, entered-in-error), `attester`, `version`, `amends_ref`, `authority_status` (authoritative or supporting).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has provenance (BCSOR:031) BCSO:0109 Provenance record: author, device, time, amendment chain.
- performed by (BCSOR:054) BCSO:0172 Agent: the trauma team leader, the scribe nurse, the anaesthetist.
- reviewed by (BCSOR:055) BCSO:0175 Human review: attending co-signature of a resident note.
- supports code (BCSOR:061) BCSO:0198 Coding assertion: "haemorrhagic shock" in the physician note supports the shock code.
- supports claim (BCSOR:062) BCSO:0199 Claim: the critical care time statement supports a critical care service line.
- evidence for (BCSOR:029) BCSO:0197 Medical necessity assertion.
- Incoming: most M12 classes are recorded in it.

## 7. Domain profile bindings
HL7 FHIR R4 Composition and DocumentReference, and HL7 CDA R2, are clean matches for structured and unstructured documents; LOINC Document Ontology codes document types [S1, high].

## 8. Physiological exemplar
A trauma flow sheet records vital signs every 5 to 15 minutes, products given with times, tranexamic acid time, and FAST result; the narrative records the reasoning "class III haemorrhage, abdominal source, MTP activated". Critical care billing requires documented time spent, which for CPT 99291 is the first 30 to 74 minutes [S2, moderate].

## 9. Failure and pathophysiology
Documentation fails through omission, copy-forward of stale content, contradiction between entries, late entries without marking, and back-filled times. Copied text propagates errors and obscures what was actually assessed [S3, moderate]. An unmarked amendment destroys reconstructability (A26). [authoring judgment]

## 10. Observables and measurement
Completeness against a required element set, timeliness (authored minus refers-to time), proportion of copied text, and amendment rate [S3, moderate].

## 11. Temporal behaviour
Contemporaneous entries are written within minutes; summaries within days. Entries persist for the legal retention period; amendments append, never overwrite. [authoring judgment]

## 12. Clinical reasoning use
Question: what was observed, thought, decided and done, by whom and when? Ignoring the class's authority and provenance attributes lets a preliminary or copied entry be taken as the current authoritative state. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: documentation records interventions and their effects but is not itself a target of clinical treatment.

## 14. Non-biological realization
An engineering log book for an aircraft, with signed entries, defects, actions and release to service, governed by regulatory retention rules. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Doc = ⟨patient, {e_i}⟩, each entry e_i = ⟨content, author, t_auth, t_ref, status, version, prev⟩ forming an append-only chain; current(Doc) = latest non-retracted versions; authoritative(e_i) a declared Boolean.

## 16. Parameters and ranges
- time band for first critical care code | CC_first | 30 to 74 | min | [S2, moderate]

## 17. Computational realization
Append-only entries in RT06 (event-sourced state store) with provenance; RT05 (semantic validator) checks author, time and status and distinguishes authoritative from supporting entries; amendments create new versions with a link to the old (A33, A35); RT12 replays what the record said at any decision time. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Clinical documentation; documentation supplies evidence items to P006 and inputs to P013 replay, but is not a predicate argument.

## 19. Executable check
`doc_entry_valid(e)` refuses an entry with no author or authoring time, refuses in-place edits of a final entry (amendments must append), and refuses to treat a preliminary or entered-in-error entry as authoritative.

## 20. Falsifier
If documentation with enforced provenance and append-only amendment did not improve the ability to reconstruct who decided what and when in audit reviews, the requirements attached to this class would be unsupported.

## 21. Competency questions
- What did the record say at 14:40, before the late entry was added?
- Which entry supports the haemorrhagic shock code, and who wrote it?

## 22. Axiom bindings
- A13 Provenance requirement: documentation used for high-consequence inference carries origin, method, time and transformation.
- A26 Audit reconstructability: entries, amendments, actors and times are reconstructable.
- A33 No hidden semantic mutation: automated tools may propose text but may not silently change authoritative entries.
- A35 Version provenance: the version of each entry used in a decision remains identifiable.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (4.0.1), 2019, Composition and DocumentReference resources; HL7 CDA Release 2; Regenstrief Institute, LOINC Document Ontology.
- S2: American Medical Association, CPT 2026 Professional Edition, AMA Press, Chicago, critical care services 99291 (first 30 to 74 minutes) and 99292 (each additional 30 minutes) (page not verified); verified 2026-12-18.
- S3: Tsou AY et al., 2017, Safe practices for copy and paste in the EHR: systematic review, recommendations, and novel model for health IT collaboration, Applied Clinical Informatics 8(1):12 to 34.

## 24. Known gaps and limitations
The release definition joins "authoritative or supporting" without saying who decides authority; this record makes it an explicit attribute. Many systems lack separate authored and refers-to times. CPT time rules change between editions and must be confirmed.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
