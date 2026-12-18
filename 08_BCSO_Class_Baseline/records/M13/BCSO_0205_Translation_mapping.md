---
id: BCSO:0205
label: Translation mapping
module: M13
parent: Information content entity
constraints: A28, A31, A35, A59
predicates: P012, P015
links:
  - BCSOR:065 BCSO:0206 | has mapping type: every mapping declares one semantic strength from the frozen mapping kinds
  - BCSOR:018 BCSO:0207 | constrained by: the claim holds only over its declared scope
  - BCSOR:066 BCSO:0213 | has boundary condition: known validity limits are attached to the mapping
  - BCSOR:032 BCSO:0208 | has uncertainty: the degree of support is carried as mapping confidence
  - BCSOR:068 BCSO:0209 | valid in domain profile: the profile in which the mapping has been validated
  - BCSOR:064 BCSO:0210 | maps to: the target-domain entity, variable or rule the source construct is mapped onto
  - BCSOR:067 BCSO:0212 | has counterexample: recorded cases in which the mapping fails
  - BCSOR:059 BCSO:0211 | governed by: obligations that must be met before the mapping receives a confidence or permission level
  - BCSOR:031 BCSO:0218 | has provenance: who mapped what, from which evidence, in which version
---
# BCSO:0205 Translation mapping

## 1. Identity
ID BCSO:0205, label Translation mapping, module M13 Translation, RC-3.0 parent Information content entity.
RC-3.0 definition: "Explicit assertion relating a source construct (bioclinical or domain-neutral) to a construct in another domain or in domain-neutral form."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: an assertion, not the similarity it asserts. It can be true, false, weak, strong, scoped or stale. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance has a named source construct, bioclinical or domain-neutral, a named target construct in another domain or in domain-neutral form, a declared mapping type and a declared scope. "Baroreflex control of mean arterial pressure maps, as a control mapping, to automatic generation control of grid frequency, at the level of one regulated variable over seconds to minutes" is one.
- Analogy BCSO:0216: a similarity statement with no entailment. A translation mapping with type heuristic records an analogy; once it claims structural, functional, control or causal correspondence it is no longer only an analogy (A28).
- Mechanism-preserving mapping BCSO:0217: the subclass that claims preserved causal and intervention-response relations. Test: does the mapping license predicting the target's response to an intervention? If yes, it must meet BCSO:0217's burden.
- Domain realization BCSO:0210: the target thing itself. The mapping is the assertion linking source to it.
- Domain profile BCSO:0209: the binding document that collects realizations, units and thresholds; it contains or references many mappings.
- Translation provenance BCSO:0218: the record of how the mapping was made; the mapping is what was made.
- Coding assertion BCSO:0198: assigns a code to a clinical record inside one domain; a translation mapping crosses out of its source domain, from a bioclinical or domain-neutral construct to a construct in another domain or in domain-neutral form.

## 4. Necessary conditions
- A source construct that is either bioclinical (a BCSO class bound in a clinical or physiological reading) or domain-neutral.
- A target construct that belongs to a declared target domain other than the source's, or is in domain-neutral form.
- An explicit assertion: an implicit resemblance used in reasoning without being written down is not an instance.
- A declared mapping type and scope; without them the frozen axiom A28 is violated and the assertion is incomplete, not merely weak.

## 5. Required attributes
- `source_ref`, `target_ref`, `mapping_type` (one of the eight release kinds), `scope_ref`, `boundary_conditions[]`, `tm_level` (TM0 to TM5), `confidence`, `validation_obligations[]`, `counterexamples[]`, `profile_ref`, `provenance_ref`, `version`, `governance_state`, `consequence_class`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has mapping type (BCSOR:065) BCSO:0206 Mapping type: identity/reuse, equivalence, subclass, structural, functional, control, causal/mechanistic or heuristic.
- constrained by (BCSOR:018) BCSO:0207 Mapping scope: level of organization, time horizon and context over which the claim is meant to hold.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: for the baroreflex-to-grid example, small perturbations around the operating point, not saturation or phase II sympathoinhibition.
- has uncertainty (BCSOR:032) BCSO:0208 Mapping confidence: the graded support for the claim.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: the profile in which the mapping has passed its obligations.
- maps to (BCSOR:064) BCSO:0210 Domain realization: the target variable or rule, such as grid frequency in Hz.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: cases in which the mapping is known to fail.
- governed by (BCSOR:059) BCSO:0211 Validation obligation: what must be shown before the mapping reaches a confidence or permission level.
- has provenance (BCSOR:031) BCSO:0218 Translation provenance: mapper, evidence, transformations, version.
- Incoming: Mechanism-preserving mapping BCSO:0217 is a release subclass; Counterexample BCSO:0212 is evidence against it; records in other modules (for example M04) already state "valid in domain profile" BCSO:0209 for their own mappings.

## 7. Domain profile bindings
In a terminology-interoperability profile, a single translation mapping corresponds closely to one row of an SSSOM mapping set (subject_id, predicate_id, object_id, mapping_justification) [S3, high] or one element-target pair of an HL7 FHIR ConceptMap [S4, high]. These are close matches, not identity: neither standard requires a declared scope with boundary conditions. [authoring judgment]

## 8. Physiological exemplar
Source: the arterial baroreflex, in which carotid sinus and aortic arch stretch receptors signal pressure to the brainstem, which adjusts heart rate, contractility and vascular tone to hold mean arterial pressure within seconds [S5, high]. Target: grid frequency control, where governor droop and automatic generation control restore frequency toward 50 or 60 Hz after a loss of generation [S6, moderate]. A control-type mapping between them is defensible for small disturbances; it is not a mechanism-preserving mapping, because the target has no counterpart of the phase II sympathoinhibition that appears near 30 percent blood loss, when heart rate falls while pressure collapses [S7, moderate].

## 9. Failure and pathophysiology
Mappings fail by type inflation (an analogy treated as a causal mapping), by scope creep (a mapping validated at one scale or horizon used at another), by silent translation loss (a target that cannot express a source distinction, which then disappears), and by staleness (source or target meaning drifts after validation) [S1, high]. The hemorrhage test found a concrete instance: mapping "control effort" to heart rate alone carried a monotone assumption that the source physiology does not satisfy [S7, moderate].

## 10. Observables and measurement
Not warranted: a translation mapping is an assertion whose properties are read from its declared fields, not measured as a quantity.

## 11. Temporal behaviour
A mapping is valid as of its version. It is not timeless: it must be re-checked when the source class, the target system or the profile changes, and its provenance must make the version in force at any decision recoverable (A35) [S1, high]. [authoring judgment]

## 12. Clinical reasoning use
The question it answers: "When a clinical construct is used to configure, monitor or explain a non-clinical system, or a neutral construct is used to reason about a patient, what exactly is being claimed, and how strongly?" The error from ignoring it is borrowing the authority of the physiology without its conditions, for example treating a data-centre autoscaler as "compensated" in the clinical sense and expecting decompensation warnings that only hold for the circulation. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a translation mapping is an information artifact, and no drug or clinical intervention acts on it.

## 14. Non-biological realization
The class is itself the bridge to non-biological domains. A worked instance: Compensation BCSO:0065 mapped to a RAID array serving reads from parity after a disk failure, mapping kind control, TM0, because no target-domain validation has been recorded [authoring judgment].

## 15. Mathematical representation
A tuple m = ⟨s, t, k, σ, B, τ, c, O, X, π, v⟩: source construct s, target construct t, mapping kind k ∈ K (the eight release kinds), scope σ, boundary conditions B, TM level τ ∈ {0, …, 5}, confidence c, validation obligations O, counterexamples X, provenance π, version v. Permitted use is a monotone function of (k, τ, c, O satisfied, X) bounded above by the TM ceiling of τ (A59). [authoring judgment]

## 16. Parameters and ranges
- translation maturity level | τ | TM0 to TM5 | ordinal level | [S1, high]
- mapping kinds available | k | 8 release kinds, identity/reuse to heuristic | categorical | [S1, high]
- default TM level when no target validation exists | τ_0 | TM0 | ordinal level | [authoring judgment]

## 17. Computational realization
A versioned `TranslationMapping` object held in RT06 (event-sourced state store) and resolved by RT03 (ontology and profile resolver). RT05 (semantic validator) refuses mappings without a type and scope and evaluates P012 MappingEntitled for each proposed use; RT09 (assurance kernel) blocks consequence-bearing use when P012 is FALSE or UNKNOWN. Compilers and adapters (RT13, RT14 in the P015 cross-reference) must mark each construct preserved, weakened, external or unsupported when they compile through a mapping (P015). [authoring judgment]

## 18. Predicate roles
- P012 MappingEntitled(mapping, use, Profile): this class is the `mapping` argument; P012 checks its kind, TM level, validation vector, boundary conditions, evidence, counterexamples, governance state and consequence class against the profile contract. P012 names BCSO:0205 in its release source [S2, high].
- P015 NoSilentSemanticLoss(compilation): a compilation consists of applied translation mappings; P015 refuses any mapping marked preserved when the target semantics do not support it. P015 names BCSO:0205 in its release source [S2, high].

## 19. Executable check
`validate_mapping(m, profile)` refuses any mapping without a mapping type or a scope (A28), refuses a heuristic or structural mapping used to justify an intervention, refuses a use whose consequence class exceeds the TM ceiling, and returns UNKNOWN, not TRUE, for P012 when obligations are unresolved.

## 20. Falsifier
If mappings that pass P012 for a declared use failed in that use as often as mappings that did not pass (in a blinded comparison of the kind A40 requires), the class's fields would not be carrying the information that makes translation safe, and the record would be wrong.

## 21. Competency questions
- What does this mapping claim, of which type, over which scope, and at which TM level?
- Is this mapping entitled for this use in this profile, and if not, which obligation is open?
- Which counterexamples are recorded against it?

## 22. Axiom bindings
- A28 Typed mapping: every mapping declares type and scope; analogy is not upgraded without evidence.
- A31 Boundary-condition obligation: the mapping carries known validity limits; none recorded does not mean universal.
- A35 Version provenance: the mapping version used in a decision stays identifiable after later revisions.
- A59 Maturity-gated use: permitted consequence is bounded by TM level, target evidence, governance and counterexamples.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, Mapping_kinds_v3.0.csv, TM_levels_v3.0.csv and A_constraints_v3.0.csv (A28, A31, A35, A59).
- S2: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P012 and P015.
- S3: Matentzoglu N et al., 2022, A Simple Standard for Sharing Ontological Mappings (SSSOM), Database (Oxford) 2022:baac035.
- S4: HL7 International, 2023, FHIR Release 5 (5.0.0), ConceptMap resource, group.element.target (section number not verified); verified 2026-12-18.
- S5: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia, ISBN 978-0-323-59712-8; chapter 18, Nervous Regulation of the Circulation and Rapid Control of Arterial Pressure (page not verified); verified 2026-12-18.
- S6: Kundur P, 1994, Power System Stability and Control, McGraw-Hill, New York, ISBN 978-0-07-035958-1; chapter Control of Active Power and Reactive Power, frequency and automatic generation control (page not verified); verified 2026-12-18.
- S7: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).

## 24. Known gaps and limitations
RC-3.0 C040 widened the source construct to bioclinical or domain-neutral, so the domain-neutral to non-biological mappings that records in M01 to M05 state in field 14 now fall inside the definition rather than outside it. The release set still has no relation for "has TM level" or "has consequence class", both of which P012 reads; they live only as attributes here. Linking a mapping to its confidence uses "has uncertainty" (BCSOR:032), which fits but is not exact.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
