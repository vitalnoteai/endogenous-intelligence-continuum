---
id: BCSO:0182
label: Audit trail
module: M11
parent: Provenance record
constraints: A02, A13, A26, A35
predicates: P013, P014
links:
  - BCSOR:001 BCSO:0184 | has part: decision records are entries of the audit trail
  - BCSOR:001 BCSO:0096 | has part: observation records used as evidence are retained or hash-referenced in the trail
  - BCSOR:018 BCSO:0219 | constrained by: entries must respect a declared temporal order
  - BCSOR:059 BCSO:0179 | retention, access and integrity of the trail are governed by policy
  - BCSOR:098 BCSO:0288 | an audit trail has the hazard of undetected alteration or loss
---
# BCSO:0182 Audit trail

## 1. Identity
ID BCSO:0182, label Audit trail, module M11 Governance & Workflow, RC-3.0 parent Provenance record.
RC-3.0 definition: "Ordered, tamper-evident record of relevant state, evidence, decisions, actions, actors, and timestamps. A reconstructable but mutable log is a Provenance record, not an Audit trail."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: an append-only, ordered sequence of entries about a governed system. The release parent Provenance record fits, since each entry records origin, actor, method and time. [authoring judgment]

## 3. Scope and distinctions
An instance is the trail for one governed scope (a patient episode, a system, a service): the electronic record's access and change log for a trauma admission; the blood bank's issue and transfusion trail; a decision-support service's log of inputs, model version and output.
- Provenance record BCSO:0109 (M07, parent): may describe one item's origin, and may be reconstructable while still mutable. An audit trail is ordered across many events, is tamper-evident, and must allow reconstruction of the whole governed sequence; a mutable log stays a Provenance record.
- Decision record BCSO:0184: one decision with alternatives and rationale; it is an entry in the trail.
- Clinical documentation BCSO:0196 (M12): written for clinical communication; may be edited with addenda. The trail records that it was written and changed.
- Clinical-to-administrative trace BCSO:0204 (M12): a provenance chain for billing, a narrower purpose.

## 4. Necessary conditions
- Order: entries carry timestamps and a sequence, so their order can be reconstructed.
- Tamper evidence: alteration or deletion of an entry must be detectable. A log that is reconstructable from backups but mutable is a Provenance record, not an Audit trail.
- Coverage of the governed elements: state, evidence, decisions, actions and actors relevant to the scope. A log that records only successful logins is not an audit trail for clinical decisions.

## 5. Required attributes
- `trail_id`, `scope_ref`, entries each with `seq`, `timestamp` with clock source, `actor_ref`, `event_type`, `object_ref`, `before` and `after` values or hashes, `version_refs` (model, policy, ontology), `prev_hash`.
- `retention_policy_ref`, `access_policy_ref`.

## 6. Connections
- is_a Provenance record (release parent, BCSO:0109).
- has part (BCSOR:001) BCSO:0184 Decision record: the massive transfusion activation decision.
- has part (BCSOR:001) BCSO:0096 Observation record: the lactate and blood pressure readings the decision relied on, by value or by hash.
- constrained by (BCSOR:018) BCSO:0219 Temporal order: products issued must not appear before the order that requested them.
- governed by (BCSOR:059) BCSO:0179 Policy: record retention and audit-control policy.
- has hazard (BCSOR:098) BCSO:0288 Hazard: undetected edit or deletion, clock drift that reorders events.
- Incoming: Authority BCSO:0174, Escalation BCSO:0177, Handoff BCSO:0178 and Permission gate BCSO:0183 are recorded in it.

## 7. Domain profile bindings
In a FHIR-based health information profile, the HL7 FHIR AuditEvent resource is a clean structural match for entries, and the FHIR Provenance resource covers origin of resources [S1, high]. Mapping kind: structural; FHIR AuditEvent does not itself guarantee tamper evidence.

## 8. Physiological exemplar
Not warranted: an audit trail is an information artifact; the physiological values it contains belong to the observation and state classes it references.

## 9. Failure and pathophysiology
Failures: gaps (events not logged), mutability (entries editable without trace), clock errors that reorder events, missing version references so the logic that produced an output cannot be identified, and logs too large or unstructured to be reviewed. Secure logging schemes use hash chaining so that altering or removing an entry breaks verification of later entries [S2, high] [S3, high].

## 10. Observables and measurement
Chain verification result (pass or fail), proportion of governed events with a log entry, proportion of entries with resolvable version references, and clock offset against the reference source are measurable [authoring judgment]. Regulations require computer-generated, time-stamped audit trails for electronic records that independently record operator entries and changes [S4, high].

## 11. Temporal behaviour
Append-only and monotone in time; entries are never edited, only followed by corrections. Retention runs for periods set by law and local policy, which differ by jurisdiction and record type. [S4, high]

## 12. Clinical reasoning use
Question: what was known, who decided what, with which logic, and when? After a massive transfusion event, review needs the time of activation, products issued and given, the readings the team saw, and any overrides. Without a reconstructable trail the review relies on memory. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an audit trail is a record and not an intervention; its value is in enabling review of interventions recorded elsewhere.

## 14. Non-biological realization
Certificate Transparency logs use Merkle trees so that any party can verify that entries were appended and not altered [S5, high]; financial transaction journals serve the same role. Mapping kind: identity/reuse for the record structure.

## 15. Mathematical representation
A trail is a sequence L = (e_1, …, e_n) with e_i = (i, t_i, actor_i, type_i, obj_i, Δ_i, V_i, h_i), where h_i = H(h_{i−1} ‖ content(e_i)) for a cryptographic hash H. Integrity holds if recomputing the chain reproduces h_n; order requires t_i ≤ t_{i+1} within declared clock tolerance. Reconstruction of state at time t is replay of Δ_1..Δ_k for the largest k with t_k ≤ t [S2, high].

## 16. Parameters and ranges
Not warranted: retention periods and clock tolerances are jurisdiction and profile settings, and no single numeric range is defensible across them.

## 17. Computational realization
The append-only event log of RT06 (event-sourced state store), with hash chaining. RT12 uses it to evaluate P013 ReplayValid and RT03, RT06 and RT12 jointly evaluate P014 VersionClosed from the version references in each entry [S6, high]. RT05 refuses events that lack actor or timestamp. [authoring judgment]

## 18. Predicate roles
- P013 ReplayValid(trace, tolerance): the audit trail is the trace argument; replay of its pinned inputs, mappings, rules, policies and authorities must reproduce the normative output; P013 names BCSO:0182 in its release source [S6, high].
- P014 VersionClosed(decision_context): the trail's version references must make every material ontology, profile, policy, model, adapter and dataset version resolvable; P014 names BCSO:0182 [S6, high].

## 19. Executable check
`verify_trail(L)` recomputes the hash chain and checks order and coverage. It refuses (reports failure for) a trail whose chain does not verify, an entry with no actor or timestamp, an entry whose timestamp precedes its predecessor beyond the declared clock tolerance, and a decision entry whose policy, model or ontology version cannot be resolved.

## 20. Falsifier
If replay from the trail of a sample of governed decisions failed to reproduce the recorded outputs within tolerance while the trail verified as intact, the trail does not capture all material inputs, and this record's claim that it supports reconstruction (A26) would be false for that system.

## 21. Competency questions
- Can the state, evidence and versions behind this decision be reconstructed?
- Has any entry been altered or removed?
- Who accessed or changed this record, and when?

## 22. Axiom bindings
- A02 State-time binding: every entry is time indexed.
- A13 Provenance requirement: evidence for high-consequence inference carries origin, method, time and transformation through the trail.
- A26 Audit reconstructability: the trail is the means of reconstructing evidence, decisions, actions, overrides, actors and times.
- A35 Version provenance: entries reference the class, rule, model and policy versions used.

## 23. Source register
- S1: HL7 International, 2019, Fast Healthcare Interoperability Resources (FHIR) Release 4 (version 4.0.1), AuditEvent and Provenance resources, hl7.org/fhir/R4; verified 2026-12-18.
- S2: Schneier B and Kelsey J, 1999, Secure audit logs to support computer forensics, ACM Transactions on Information and System Security 2(2):159 to 176.
- S3: Haber S and Stornetta WS, 1991, How to time-stamp a digital document, Journal of Cryptology 3(2):99 to 111.
- S4: US Code of Federal Regulations, 21 CFR Part 11, Electronic records; electronic signatures, section 11.10(e).
- S5: Laurie B, Langley A and Kasper E, 2013, Certificate Transparency, IETF RFC 6962.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P013, P014, including runtime_crossref.

## 24. Known gaps and limitations
RC-3.0 C043 removed "or otherwise reconstructable" and now requires tamper evidence, with a mutable log falling back to the parent class Provenance record, so the integrity P013 ReplayValid assumes is carried by the definition rather than left to the profile. P014 VersionClosed names this class, though version closure depends as much on a version registry as on the trail; the trail can only reference versions, not hold them. Field 11 cites 21 CFR Part 11 for the requirement that audit trails be retained, but retention periods vary and are not given here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
