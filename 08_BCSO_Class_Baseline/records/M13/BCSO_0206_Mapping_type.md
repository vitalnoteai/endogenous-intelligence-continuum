---
id: BCSO:0206
label: Mapping type
module: M13
parent: Information content entity
constraints: A28, A59
predicates: none
links:
  - BCSOR:018 BCSO:0207 | constrained by: a declared type means nothing without the scope it is declared over (A28)
  - BCSOR:060 BCSO:0218 | recorded in: the type, and any change to it, is recorded in translation provenance
---
# BCSO:0206 Mapping type

## 1. Identity
ID BCSO:0206, label Mapping type, module M13 Translation, RC-3.0 parent Information content entity.
RC-3.0 definition: "Declared semantic category of a translation mapping: identity/reuse, equivalence, subclass, structural, functional, control, causal/mechanistic, or heuristic."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a categorical value declared about a mapping. It states what kind of correspondence is claimed, not whether the claim is true. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one declared value from the frozen mapping-kind list, attached to one translation mapping.
- Mapping confidence BCSO:0208: how well supported the claim is. Type is what is claimed. A causal mapping can have low confidence; an equivalence can have high confidence.
- TM level (the release's TM0 to TM5, no class of its own): how far the claim has been validated in the target domain. Test: type is declared by the mapper; TM level is earned by evidence. A mapping typed control sits at TM0 until control behaviour is demonstrated.
- Analogy BCSO:0216: the content a heuristic-typed mapping records; the type is the label on it.
- Mapping scope BCSO:0207: where the claim holds; type says what holds there.

## 4. Necessary conditions
- Exactly one value from the frozen kind list (identity/reuse, equivalence, subclass, structural, functional, control, causal/mechanistic, heuristic).
- Attachment to a translation mapping; a free-floating label is not an instance.

## 5. Required attributes
- `mapping_ref`, `kind`, `declared_by`, `declared_at` (A02 applies to the declaration), `rationale`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0207 Mapping scope: a control-type claim between baroreflex and grid frequency is only a claim over a declared range of disturbances and time scales.
- recorded in (BCSOR:060) BCSO:0218 Translation provenance: the declaration and any later upgrade or downgrade.
- Incoming: Translation mapping BCSO:0205, Analogy BCSO:0216 and Mechanism-preserving mapping BCSO:0217 each have a mapping type (BCSOR:065); Translation loss BCSO:0214 is moderated by it.

## 7. Domain profile bindings
In a terminology-interoperability profile, the kinds partly correspond to SKOS mapping properties (exactMatch, closeMatch, broadMatch, narrowMatch, relatedMatch) [S2, high] and to FHIR ConceptMap relationship codes (equivalent, source-is-narrower-than-target, source-is-broader-than-target, related-to, not-related-to) [S3, high]. Those vocabularies cover identity, equivalence, subclass and loose relatedness; they have no counterpart for structural, functional, control or causal/mechanistic, so the match is partial. [authoring judgment]

## 8. Physiological exemplar
Not warranted: a mapping type is a declared category on an assertion, with no physiological structure or value of its own.

## 9. Failure and pathophysiology
The characteristic failure is type inflation: a mapping created as heuristic is later cited as if it were control or causal, without new evidence, which A28 forbids [S1, high]. The opposite failure, type deflation, labels a validated control mapping as heuristic and throws away usable support. A third failure is using a terminology vocabulary such as SKOS closeMatch to stand in for a control or causal claim it cannot express. [authoring judgment]

## 10. Observables and measurement
Not warranted: the type is a declared categorical value read from the record, not a measured observable.

## 11. Temporal behaviour
Not warranted: a type is fixed per mapping version, and a change in type creates a new version recorded in provenance.

## 12. Clinical reasoning use
The question it answers: "Is this borrowed construct telling me the same thing, a similar arrangement, a similar role, similar regulation, or the same cause?" Ignoring it lets a heuristic picture of a system ("the kidney is a filter") stand in for a mechanistic claim about how it will respond to treatment. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: mapping type is a classification on an information artifact, and no intervention acts on it.

## 14. Non-biological realization
The kinds are themselves domain-neutral. In practice, the ICD-9-CM to ICD-10-CM General Equivalence Mappings carry an "approximate" flag that separates near-equivalence from identity, a working, coarser type system [S4, moderate]. Mapping kind: equivalence (between the GEM flag and BCSO's equivalence versus identity distinction); TM0. [authoring judgment]

## 15. Mathematical representation
A categorical variable k ∈ K = {identity/reuse, equivalence, subclass, structural, functional, control, causal/mechanistic, heuristic}. K is only partially ordered by strength: identity/reuse entails equivalence; causal/mechanistic claims are expected to rest on control or functional evidence; heuristic entails nothing. The permitted-use ceiling is min(ceiling(k), ceiling(TM level)). [authoring judgment]

## 16. Parameters and ranges
- number of frozen mapping kinds | n_K | 8 | count | [S1, high]
- permitted use of heuristic kind | u_heur | no decision authority | categorical | [S1, high]

## 17. Computational realization
An enumerated field on `TranslationMapping`. RT04 (type and unit checker) rejects values outside the frozen list. RT05 (semantic validator) refuses a type upgrade unless new evidence and a new provenance entry accompany it, and compares the type with the TM level: a causal type at TM0 is legal but flagged as an unearned claim. [authoring judgment]

## 18. Predicate roles
No release predicate names Mapping type. P012 MappingEntitled reads the mapping kind as one of its inputs, so this class is an indirect input to P012 [S1, high].

## 19. Executable check
`check_type(m)` refuses a missing or unlisted type, refuses a change from heuristic or structural to control or causal without a new evidence entry, and refuses a SKOS or FHIR relationship code passed off as a control or causal type.

## 20. Falsifier
If independent mappers given the same source and target and the same definitions of the eight kinds agreed on the type no better than chance, the categories would not be usable as declared semantics and the record would need revision.

## 21. Competency questions
- What kind of correspondence does this mapping claim?
- Has its type ever been changed, and on what evidence?
- Does the declared type exceed what the TM level supports?

## 22. Axiom bindings
- A28 Typed mapping: every translation declares a type; analogy (heuristic) is not upgraded to causal without additional evidence.
- A59 Maturity-gated use: the type alone does not license consequence; use is bounded by maturity, evidence, governance and counterexamples.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, Mapping_kinds_v3.0.csv and A_constraints_v3.0.csv (A28, A59).
- S2: Miles A and Bechhofer S (editors), 2009, SKOS Simple Knowledge Organization System Reference, W3C Recommendation, section on mapping properties.
- S3: HL7 International, 2023, FHIR Release 5 (5.0.0), ConceptMapRelationship value set and code system concept-map-relationship (section 4.3.2.6): related-to, equivalent, source-is-narrower-than-target, source-is-broader-than-target, not-related-to; verified 2026-12-18.
- S4: National Center for Health Statistics and Centers for Medicare and Medicaid Services, 2018, Diagnosis Code Set General Equivalence Mappings: ICD-10-CM to ICD-9-CM and ICD-9-CM to ICD-10-CM, Documentation and User's Guide, 2018 release, approximate flag (page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C041 rewrote the definition to spell the kinds exactly as the mapping kinds file does, so the class and the machine-readable value list now agree on identity/reuse and causal/mechanistic and this record no longer has to read two spellings as one value. The release set has no "has TM level" relation, so the type-versus-maturity comparison lives only in attributes. The partial order of kinds is authoring judgment, not stated in the release.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
