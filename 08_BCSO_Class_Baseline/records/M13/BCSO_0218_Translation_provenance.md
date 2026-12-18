---
id: BCSO:0218
label: Translation provenance
module: M13
parent: Provenance record
constraints: A13, A26, A35
predicates: P013, P014
links:
  - BCSOR:054 BCSO:0172 | performed by: the mapping and each transformation were performed by a named mapper agent, human or automated
  - BCSOR:060 BCSO:0182 | recorded in: provenance entries are written into the governed audit trail
---
# BCSO:0218 Translation provenance

## 1. Identity
ID BCSO:0218, label Translation provenance, module M13 Translation, RC-3.0 parent Provenance record.
RC-3.0 definition: "Record of source concepts, target concepts, mapper, evidence, transformations, version, and validation history for a translation mapping."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a provenance record specialized to translation mappings. Parent Provenance record BCSO:0109 fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the full history of one translation mapping: source and target concepts with versions, who mapped it, on what evidence, by what transformations, and every validation event since.
- Provenance record BCSO:0109: the general class for any information. This class requires the seven translation-specific elements of the release definition.
- Audit trail BCSO:0182: the record of governed decisions and actions across the system. Translation provenance feeds it; an audit trail entry may cite a mapping's provenance.
- Clinical-to-administrative trace BCSO:0204: provenance from clinical evidence to administrative artifacts within healthcare; translation provenance covers bioclinical to neutral or target-domain mappings.
- Translation mapping BCSO:0205: the claim; provenance is the history of the claim.

## 4. Necessary conditions
- Identified source and target concepts, with versions.
- An identified mapper.
- The evidence and transformations used.
- A version and a validation history (possibly empty, explicitly).
- Remove any of these and the record cannot reconstruct how the mapping came to be.

## 5. Required attributes
- `mapping_ref`, `source_concepts[]` with versions, `target_concepts[]` with versions, `mapper` (agent and role), `method` (manual curation, lexical matching, model-derived), `evidence_refs[]`, `transformations[]` (each with tool and version), `mapping_version`, `validation_history[]` (obligation, result, date), `created_at` and `updated_at` (A02), integrity hash.

## 6. Connections
- is_a Provenance record (release parent, BCSO:0109 in M07).
- performed by (BCSOR:054) BCSO:0172 Agent: the curator, or the automated matcher with its version.
- recorded in (BCSOR:060) BCSO:0182 Audit trail: provenance entries become part of the governed audit record.
- Incoming: Translation mapping BCSO:0205 and Domain realization BCSO:0210 have provenance (BCSOR:031); Mapping type BCSO:0206, Validation obligation BCSO:0211, Translation loss BCSO:0214 and Semantic drift BCSO:0215 are recorded in it (BCSOR:060).

## 7. Domain profile bindings
In a terminology-interoperability profile, PROV-O supplies the general pattern (entity, activity, agent; wasDerivedFrom, wasGeneratedBy, wasAttributedTo) [S2, high], and SSSOM supplies mapping-level metadata such as author, mapping date, mapping tool and mapping justification [S3, high]. Together they are a close match; neither requires a validation history. [authoring judgment]

## 8. Physiological exemplar
Not warranted: translation provenance records the history of a mapping and has no physiological structure or value.

## 9. Failure and pathophysiology
Provenance fails by being thin (a mapping with no recorded mapper or evidence), by losing versions (the mapping text survives but the source class version it referred to cannot be resolved, breaking A35), by recording outputs without transformations, and by being mutable without trace, so a mapping's history can be rewritten [S1, high]. The practical consequence is that a decision that relied on a mapping cannot be replayed (P013) or shown version-closed (P014). [authoring judgment]

## 10. Observables and measurement
Completeness is observable: the presence or absence of each required element, resolvability of every version reference, and integrity (hash match) of the stored record [S1, high]. [authoring judgment]

## 11. Temporal behaviour
Append-only. Each change to the mapping, each validation event and each counterexample adds a dated entry; nothing is overwritten. The record persists after the mapping is retired. [authoring judgment]

## 12. Clinical reasoning use
The question it answers: "Who said this clinical construct corresponds to that target construct, on what basis, and has anyone checked since?" Ignoring it leaves an inherited crosswalk or rule unchallengeable because no one can say where it came from. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: translation provenance is a history record, and no drug or clinical intervention acts on it.

## 14. Non-biological realization
Not warranted: the class is domain-neutral, and every instance already records a target-domain mapping.

## 15. Mathematical representation
An append-only sequence π = ⟨e_1, …, e_n⟩ of entries e_i = ⟨time, agent, activity, inputs, outputs, versions, hash(e_{i−1})⟩, forming a hash chain. Reconstructability: for any decision at time t that used mapping m, the prefix of π up to t determines m's state at t. [authoring judgment]

## 16. Parameters and ranges
Not warranted: provenance has required elements but no numeric parameters with meaningful ranges for an executable check.

## 17. Computational realization
A `TranslationProvenance` stream in RT06 (event-sourced state store), linked to the mapping and to the audit trail. RT05 (semantic validator) refuses a mapping whose provenance lacks a required element. RT12 uses it to replay decisions (P013) and RT03 (ontology and profile resolver) resolves its version references (P014). [authoring judgment]

## 18. Predicate roles
- P013 ReplayValid(trace, tolerance): RC-3.0 names this class in P013's source basis [S4, high]. What the class contributes is the pinned mapping version and the transformations applied under it: replay reproduces the material normative output within tolerance only if the mapping state at the time of the decision can be reconstructed from the provenance prefix, so a thin or mutable provenance makes P013 UNKNOWN rather than TRUE [S4, high].
- P014 VersionClosed(decision_context): RC-3.0 names this class in P014's source basis [S4, high]. What the class contributes is resolvability: every source-concept, target-concept and mapping version reference material to the decision must resolve, and an unresolvable reference makes P014 FALSE however complete the rest of the record [S4, high].
P012 MappingEntitled reads validation history, which this record holds, so the class is also an indirect input to P012 [S1, high].

## 19. Executable check
`check_provenance(pi)` refuses a record missing source, target, mapper, evidence, transformation, version or validation history (an empty history must be explicit), refuses a version reference that does not resolve, and refuses an entry whose hash does not chain to its predecessor.

## 20. Falsifier
If decisions that relied on mappings with complete translation provenance could not be replayed or version-closed any more reliably than decisions relying on mappings without it, the record's required elements would be the wrong ones.

## 21. Competency questions
- Who made this mapping, from which evidence, and by what transformations?
- Which source and target versions did it refer to at the time of a given decision?
- What validation events and counterexamples have been recorded since?

## 22. Axiom bindings
- A13 Provenance requirement: evidence used for high-consequence inference, including a mapping, carries provenance to reconstruct origin, method, time and transformation.
- A26 Audit reconstructability: material decisions can be reconstructed; mapping provenance is part of that.
- A35 Version provenance: mapping versions used in a decision stay identifiable after later revisions.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv (A13, A26, A35) and UBSRL_predicates_v3.0.csv (P012, P013, P014).
- S2: Lebo T, Sahoo S and McGuinness D (editors), 2013, PROV-O: The PROV Ontology, W3C Recommendation.
- S3: Matentzoglu N et al., 2022, A Simple Standard for Sharing Ontological Mappings (SSSOM), Database (Oxford) 2022:baac035.
- S4: BCSO-UBSRL RC-3.0 release, UBSRL_predicates_v3.0.csv, source bases of P013 and P014.

## 24. Known gaps and limitations
RC-3.0 C013 added BCSO:0218 to the source basis of both P013 and P014, so the mapping versions they check are now bound to this class rather than reached only through Audit trail BCSO:0182. "Validation history" in the definition overlaps Validation obligation BCSO:0211 status; the record keeps obligation status as the authority and the history as its log.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
