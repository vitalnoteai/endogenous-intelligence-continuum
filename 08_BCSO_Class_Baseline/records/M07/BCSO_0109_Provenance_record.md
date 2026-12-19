---
id: BCSO:0109
label: Provenance record
module: M07
parent: Information content entity
constraints: A13, A26, A35
predicates: P006, P013, P014
links:
  - BCSOR:060 BCSO:0182 | provenance records are retained in the audit trail for governed decisions
  - BCSOR:059 BCSO:0179 | what provenance must be captured and kept is set by policy
---
# BCSO:0109 Provenance record

## 1. Identity
ID BCSO:0109, label Provenance record, module M07 Observation & Evidence, RC-3.0 parent Information content entity.
RC-3.0 definition: "Traceable record of the origin, transformation, custody, authorship, method, and time associated with information or evidence."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact about other information. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance describes how one piece of information came to be as it is: "lactate 4.1 mmol/L: arterial sample drawn by RN at 14:10, analysed on blood gas analyser serial X at 14:12, transmitted via interface engine, unit converted none, filed 14:13".
- Audit trail BCSO:0182: the subclass that records actions and decisions for governance. RC-3.0 C043 made tamper-evidence a requirement of that subclass and sent a merely reconstructable but mutable log back to this parent class, so integrity, not subject matter, is now the line between them; a provenance record may also be about data alone.
- Translation provenance BCSO:0218 and Clinical-to-administrative trace BCSO:0204: release subclasses for mappings and billing traces.
- Observation record BCSO:0096: carries a result; its provenance record says where that result came from.
- Decision record BCSO:0184: records a decision; provenance records support it.

## 4. Necessary conditions
- A subject: the information or evidence it describes.
- At least origin, method and time; the definition also lists transformation, custody and authorship.
- Traceability: each step can be followed to the previous one. A free-text "from the lab" is not traceable.

## 5. Required attributes
- `subject_ref`, `origin` (source entity or device), `activities[]` (transformations, each with method, agent and time), `custody[]` (systems and agents that held it), `author`, `method`, `time` points (A02), `versions` of software, mappings and rules used (A35), `signature` or integrity hash where required.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- recorded in (BCSOR:060) BCSO:0182 Audit trail: provenance for governed decisions is retained for reconstruction (A26).
- governed by (BCSOR:059) BCSO:0179 Policy: an institutional data-integrity policy sets what is captured.
- Incoming: has provenance (BCSOR:031) from System boundary BCSO:0004, System context BCSO:0011, Target range BCSO:0019, Observation record BCSO:0096, Finding BCSO:0098, Evidence item BCSO:0100, Evidence set BCSO:0101, Uncertainty BCSO:0104, Missingness BCSO:0105 and Evidence conflict BCSO:0106. Audit trail BCSO:0182, Clinical-to-administrative trace BCSO:0204 and Translation provenance BCSO:0218 are subclasses.

## 7. Domain profile bindings
W3C PROV-O (entities, activities, agents; wasGeneratedBy, wasDerivedFrom, wasAttributedTo) is a clean match in a provenance profile [S1, high]; in an HL7 FHIR R4 profile, the Provenance resource [S2, high].

## 8. Physiological exemplar
A point-of-care lactate of 4.1 mmol/L drives massive transfusion activation. Its provenance shows arterial sampling, analyser identity, time of analysis and transmission path; if the sample had been venous or analysed after a long delay, the provenance would reveal it, since delay in analysis raises lactate [S3, moderate].

## 9. Failure and pathophysiology
Provenance fails when values are transcribed by hand without source, when interface engines alter units or codes without trace, when copy-forward creates apparent new observations, and when software versions are not recorded so a past output cannot be reproduced [authoring judgment]. Regulatory data-integrity expectations (attributable, legible, contemporaneous, original, accurate) exist to prevent these failures [S4, moderate].

## 10. Observables and measurement
Provenance completeness can be audited: fraction of material data elements with traceable origin, method, agent and time [authoring judgment].

## 11. Temporal behaviour
Provenance accumulates: each transformation appends a step. It must outlast the data's use for as long as a decision based on it might need reconstruction. [authoring judgment]

## 12. Clinical reasoning use
Question: where did this value come from, and can I trust the path? The error from ignoring the class is acting on a transcribed, converted or stale value as if it were the original measurement. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a provenance record is metadata about information, and no clinical intervention acts on it.

## 14. Non-biological realization
A software supply-chain attestation recording source commit, build system, build steps and signer for a deployed artefact. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A directed acyclic graph G = (V, E) over entities, activities and agents, with edges labelled generated-by, used, derived-from, attributed-to and associated-with, and time stamps consistent with edge direction [S1, high].

## 16. Parameters and ranges
Not warranted: a provenance record has structural requirements set by policy, not physiological or numeric parameters.

## 17. Computational realization
Provenance graphs in RT06 (event-sourced state store), appended for every transformation. RT05 (semantic validator) refuses high-consequence evidence without required provenance (A13). RT12 uses provenance and pinned versions for replay (P013, P014). RT09 (assurance kernel) reads provenance as part of P006. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient(E, Use, Profile): provenance is one of the named policy terms; this class supplies it [S5, high]. RC-3.0 C006 added this class to the predicate's source basis, which had named only BCSO:0101, so the binding is no longer by role alone [S6, high].
- P013 ReplayValid(trace, tolerance): the predicate replays a trace of pinned versioned inputs, mappings, rules, policies, authorities and deterministic adapters and asks whether they reproduce the material normative output within declared tolerance; this class supplies that trace, since the origin, transformation, custody, authorship, method and time of each element, with the versions used, are what a provenance record holds. Without it the replay has nothing to pin, so RC-3.0 C013 added this class to the predicate's source basis [S6, high].
- P014 VersionClosed(decision_context): requires that evidence transformations and versions material to a decision are resolvable and reconstructable; provenance records carry them [S5, high], and C013 added this class to its source basis for the same reason [S6, high].

## 19. Executable check
`validate_provenance(p, use)` refuses a record with no origin, method or time, refuses a chain with a gap between steps, refuses time stamps that run backwards along derivation edges, and refuses to mark evidence fit for high-consequence use when required provenance is missing.

## 20. Falsifier
If independent reviewers given a provenance record could not reconstruct the origin, transformations and timing of the value it describes, the record does not meet the definition.

## 21. Competency questions
- Where did this value originate, and what was done to it on the way?
- Which software, mapping and rule versions touched it?
- Who had custody of it at each step?

## 22. Axiom bindings
- A13 Provenance requirement: high-consequence evidence carries origin, method, time and transformation.
- A26 Audit reconstructability: provenance makes material evidence reconstructable.
- A35 Version provenance: versions used in a decision remain identifiable.

## 23. Source register
- S1: W3C, PROV-O: The PROV Ontology, W3C Recommendation, 30 April 2013.
- S2: HL7 International, FHIR Release 4 (v4.0.1), 2019, Provenance resource.
- S3: Burtis CA and Bruns DE (eds), 2014, Tietz Fundamentals of Clinical Chemistry and Molecular Diagnostics, 7th edition, Elsevier Saunders, St Louis; pre-analytical variables and lactate (chapter/page not verified); verified 2026-12-18.
- S4: US Food and Drug Administration, 2018, Data Integrity and Compliance With Drug CGMP: Questions and Answers, Guidance for Industry.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006, P013 and P014.
- S6: BCSO-UBSRL RC-3.0 release, UBSRL_predicates_v3.0.csv, P006, P013 and P014, whose source_basis names BCSO:0109; changes C006 and C013 in CHANGES_FROM_RC2.2.csv.

## 24. Known gaps and limitations
RC-3.0 C013 added this class to the source basis of P013 ReplayValid and P014 VersionClosed, which had named only BCSO:0182 Audit trail, and C006 added it to P006 EvidenceSufficient, which had named only the evidence set, so all three now bind the class that holds the provenance they read. The relation set lacks "derived from" and "generated by" relations, so the internal structure of provenance (PROV edges) cannot be expressed with BCSOR links.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
