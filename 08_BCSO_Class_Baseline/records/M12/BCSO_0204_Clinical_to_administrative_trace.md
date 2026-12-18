---
id: BCSO:0204
label: Clinical-to-administrative trace
module: M12
parent: Provenance record
constraints: A13, A26, A35
predicates: P013, P014
links:
  - BCSOR:001 BCSO:0182 | part of: the trace is a component of the governed audit trail
  - BCSOR:059 BCSO:0179 | governed by: retention, access and integrity policy apply to the trace
  - BCSOR:055 BCSO:0175 | reviewed by: compliance and payer audits review the trace
  - BCSOR:095 BCSO:0277 | aggregated by: many clinical entries are rolled up into claim lines by a declared aggregation rule
---
# BCSO:0204 Clinical-to-administrative trace

## 1. Identity
ID BCSO:0204, label Clinical-to-administrative trace, module M12 Healthcare Lifecycle, RC-3.0 parent Provenance record.
RC-3.0 definition: "Trace linking source clinical evidence and decisions to documentation, coding, authorization, claim, and adjudication assertions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A provenance record: a directed chain of derivation links between information artifacts. Parent Provenance record (BCSO:0109) fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs at least one source clinical item (observation, decision, service), at least one administrative assertion (code, authorization, claim line, adjudication result), and the derivation links with agents and times between them. The chain from "4 units red cells transfused 14:25 to 14:55" in the transfusion record, to the ICD-10-PCS transfusion code, to the claim line, to the 835 line result is one.
- Provenance record BCSO:0109: general provenance of any artifact; this is the specific chain across the clinical-administrative boundary.
- Audit trail BCSO:0182: the record of system actions; the trace is a semantic derivation chain that the audit trail can contain.
- Translation provenance BCSO:0218: provenance of cross-domain mappings; this trace stays within healthcare.
- Clinical documentation BCSO:0196: a node in the chain, not the chain.

## 4. Necessary conditions
- A source clinical evidence or decision node.
- A downstream administrative assertion node.
- Derivation links with agent and time; without links it is two unrelated records.

## 5. Required attributes
- `nodes[]` (artifact ref, type, version), `edges[]` (from, to, derivation activity, agent, time, rule or guideline version), `root_clinical_refs[]`, `terminal_admin_refs[]`, `integrity_hash`, `created_at`.

## 6. Connections
- is_a Provenance record (release parent, BCSO:0109).
- part of (BCSOR:001) BCSO:0182 Audit trail.
- governed by (BCSOR:059) BCSO:0179 Policy: record retention, HIPAA access and integrity rules.
- reviewed by (BCSOR:055) BCSO:0175 Human review: compliance audit, payer audit, appeal reviewer.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: many minutes of documented critical care become one critical care code with units.
- Incoming: Coding assertion BCSO:0198, Claim BCSO:0199, Authorization BCSO:0201 and Payment outcome BCSO:0203 have provenance in it.

## 7. Domain profile bindings
W3C PROV-DM (entity, activity, agent; wasDerivedFrom, wasGeneratedBy, wasAttributedTo) is the general model; HL7 FHIR R4 Provenance carries target, agent, entity and activity; the Da Vinci Clinical Data Exchange guide uses it for payer-requested records [S1, high] [S2, high].

## 8. Physiological exemplar
Not warranted: the trace links information artifacts, and its honest example is the transfusion-to-remittance chain given in field 3 rather than a physiological instance.

## 9. Failure and pathophysiology
The trace fails when a link is missing (a code with no documentary source), when an intermediate artifact is edited without versioning, or when aggregation hides which entries produced a claim line (A54 applies in spirit). A broken trace makes audits and appeals unanswerable and permits unsupported billing. [authoring judgment]

## 10. Observables and measurement
Proportion of claim lines with a complete trace to source documentation, broken-link count, replay success rate [S1, high] [authoring judgment].

## 11. Temporal behaviour
Grows over days to months as an encounter moves from care through coding, claim, adjudication and appeal; must persist for the record retention period. [authoring judgment]

## 12. Clinical reasoning use
Question: which clinical evidence and decisions support this administrative assertion, and by what steps? Ignoring the class makes it impossible to show why a claim line exists or to fix the documentation gap behind a denial. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: the trace is a provenance structure over records and is not a target of clinical intervention.

## 14. Non-biological realization
A software supply-chain provenance attestation linking source commits, builds and released artifacts (for example SLSA provenance). Mapping kind: structural; TM1 is plausible because both use PROV-style derivation graphs, but no validation has been done here, so TM0. [authoring judgment]

## 15. Mathematical representation
A directed acyclic graph T = (V, E) with V artifacts (versioned) and E ⊆ V × V derivation edges labelled (activity, agent, t, rule_v); complete(a) for an administrative node a iff ∃ path from some clinical root r to a with every edge labelled; integrity via a hash chain over V and E.

## 16. Parameters and ranges
Not warranted: trace completeness is a structural property, and no general numeric threshold is defined for it.

## 17. Computational realization
A provenance graph in RT06 (event-sourced state store) written at each derivation step (documentation to code, code to claim line, claim to adjudication result); RT05 (semantic validator) checks completeness for every claim line; RT12 replays the derivation with pinned versions (P013), and version closure of the decision context is checked (P014). [authoring judgment]

## 18. Predicate roles
- P013 ReplayValid(trace, tolerance): this class is the trace argument for clinical-to-administrative decisions; replay with pinned inputs, rules and adapters must reproduce the codes, claim lines and adjudication result. The release source basis names Audit trail BCSO:0182, not this class; the binding is by role [authoring judgment].
- P014 VersionClosed(decision_context): the trace supplies the versions of documentation, code sets, coverage rules and fee schedules that must resolve for the adjudication context to be closed [authoring judgment].

## 19. Executable check
`trace_complete(claim_line)` refuses a claim line with no path to a clinical root, refuses an edge without agent, time or rule version, and refuses a trace whose integrity hash does not verify.

## 20. Falsifier
If complete traces did not let auditors resolve a higher proportion of documentation queries, or replay did not reproduce the recorded administrative outputs, the value claimed for this class would be unsupported.

## 21. Competency questions
- Which documented transfusion entries support this claim line?
- Can the adjudication result be reproduced from the pinned versions in the trace?

## 22. Axiom bindings
- A13 Provenance requirement: the trace is the provenance that high-consequence administrative inference requires.
- A26 Audit reconstructability: evidence, decisions, actors and times are reconstructable along the chain.
- A35 Version provenance: each node and rule is versioned so later revisions do not rewrite the chain.

## 23. Source register
- S1: W3C, 2013, PROV-DM: The PROV Data Model, W3C Recommendation; HL7 International, FHIR Release 4 (4.0.1), 2019, Provenance resource definition.
- S2: HL7 International Da Vinci Project, Clinical Data Exchange (CDex) implementation guide STU 2 (version 2.1.0, 2025), FHIR R4, Provenance guidance for direct query and task-based exchange; verified 2026-12-18.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): P013 and P014 name Audit trail BCSO:0182 but not this class, although this trace is the main replay target for administrative decisions; the binding here is by role. A54 Aggregation transparency is relevant to rolled-up claim lines but is not bound because the trace records aggregation rather than performing it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
