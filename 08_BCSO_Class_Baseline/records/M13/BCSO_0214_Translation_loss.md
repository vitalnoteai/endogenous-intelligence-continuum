---
id: BCSO:0214
label: Translation loss
module: M13
parent: Quality
constraints: A28, A54, A12
predicates: P015
links:
  - BCSOR:060 BCSO:0218 | recorded in: declared loss is written into the mapping's provenance rather than left silent
  - BCSOR:025 BCSO:0215 | contributes to: content dropped in one translation lets meaning diverge in later reuse
  - BCSOR:027 BCSO:0206 | moderated by: the declared mapping type changes how much loss is expected and tolerable
---
# BCSO:0214 Translation loss

## 1. Identity
ID BCSO:0214, label Translation loss, module M13 Translation, RC-3.0 parent Quality.
RC-3.0 definition: "Information or causal content present in the source construct that is not preserved in the target representation."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a translation: the content dropped between source and target. It inheres in the source-target pair, not in either alone. Parent Quality fits, with the caveat that the bearer is a relation between two representations. [authoring judgment]

## 3. Scope and distinctions
An instance names the source construct, the target representation and the specific content not preserved. Coding "class III haemorrhage, MAP held by vasoconstriction, lactate rising over 30 minutes" as a single hypovolaemic shock code loses severity class, the compensated state and the trajectory [S3, moderate].
- Semantic drift BCSO:0215: change in meaning over time. Translation loss is content dropped at one act of translation. Test: loss is present at the moment of translation; drift appears later with no new translation.
- Mapping confidence BCSO:0208: support for the claim that correspondence holds. A mapping can be well supported and still lossy (a correct but coarser target).
- Analogy BCSO:0216: makes no preservation claim, so its loss is total by default and needs no itemization beyond the heuristic label.
- Missingness BCSO:0105: absent data. Translation loss is content present in the source but absent from the target.

## 4. Necessary conditions
- A source construct with content.
- A target representation.
- At least one item of source content (a distinction, a variable, a causal relation, a temporal property) that the target does not preserve.
- If nothing is lost, there is no instance; the mapping is lossless for its scope.

## 5. Required attributes
- `mapping_ref`, `lost_items[]` (each typed: distinction, variable, unit or precision, temporal, causal), `severity` for the declared use, `declared_by`, `declared_at` (A02), `compensating_external_ref` where the lost content is kept elsewhere.

## 6. Connections
- is_a Quality (release parent, upper level).
- recorded in (BCSOR:060) BCSO:0218 Translation provenance: the compiler's declaration of weakened or unsupported constructs.
- contributes to (BCSOR:025) BCSO:0215 Semantic drift: once a distinction is dropped, later users read the coarser target as the whole meaning.
- moderated by (BCSOR:027) BCSO:0206 Mapping type: a heuristic mapping is expected to lose most causal content; an equivalence claims to lose none within scope.

## 7. Domain profile bindings
Not warranted: no external terminology codes translation loss; mapping standards flag approximation but do not itemize what is lost.

## 8. Physiological exemplar
A domain-neutral control mapping of the baroreflex as a negative-feedback loop preserves the regulated variable, sensor and effectors but loses the phase II reversal near 30 percent blood loss, in which sympathetic outflow and heart rate fall while pressure collapses [S2, moderate]. A system built on the mapping alone would read the heart-rate fall as reduced effort at the moment compensation fails.

## 9. Failure and pathophysiology
The failure is silent loss: a compiler or adapter marks a construct preserved when the target cannot express it, so the target inherits the source's authority without its content, which P015 forbids [S1, high]. A second failure is loss compounding through chains of mappings (source to neutral to target), each step dropping a little. [authoring judgment]

## 10. Observables and measurement
Itemized, not scalar: a list of source distinctions with a preserved, weakened, external or unsupported mark for each [S1, high]. For code-system crosswalks, the General Equivalence Mappings flag approximate and combination entries, which identify where specificity changes between ICD-9-CM and ICD-10-CM [S4, moderate].

## 11. Temporal behaviour
Not warranted: loss is fixed at the act of translation for a given mapping version; later change in meaning belongs to semantic drift.

## 12. Clinical reasoning use
The question it answers: "What did the source know that this representation no longer says?" Ignoring it lets an administrative record or a dashboard stand in for the clinical picture, for example reading a single shock code as if it carried severity, trajectory and compensation state. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: translation loss is a quality of a representation, and no drug or clinical intervention acts on it.

## 14. Non-biological realization
Compressing a 500 Hz arterial waveform to one MAP value per minute in a monitoring store loses pulse pressure and waveform shape, which carry information about stroke volume and damping. Mapping kind: identity/reuse (the same class applied to a data pipeline); TM0. [authoring judgment]

## 15. Mathematical representation
For source content set C_s and target content set C_t with a mapping f, loss L = C_s \ f⁻¹(C_t), itemized and typed. Where an information measure is defined, a scalar summary is H(S) − I(S; T), the source entropy not recoverable from the target; this applies only to distributional content, not to causal structure. [authoring judgment]

## 16. Parameters and ranges
- approximate number of ICD-9-CM diagnosis codes | n_ICD9 | about 14,500 | codes | [S4, moderate]
- approximate number of ICD-10-CM diagnosis codes | n_ICD10 | about 70,000 | codes | [S4, moderate]

## 17. Computational realization
A `LossDeclaration` emitted by compilers and adapters (RT13, RT14 in the P015 cross-reference) for every construct not marked preserved, stored with the mapping in RT06 (event-sourced state store). RT05 (semantic validator) refuses a compiled artifact whose constructs are marked preserved without target support, and refuses downstream use that depends on a lost item. [authoring judgment]

## 18. Predicate roles
- P015 NoSilentSemanticLoss(compilation): this class is the declared content of the compilation P015 checks, and RC-3.0 names it in the predicate's source basis [S5, high]. What the class contributes is the itemized loss: P015 lets a compiler or adapter mark a construct preserved only where the target semantics support it, so every weakened, external or unsupported construct must appear as a loss declaration, and a construct marked preserved with an undeclared loss makes P015 FALSE and stops the target inheriting the source's authority [S5, high].

## 19. Executable check
`declare_loss(compilation)` refuses a compilation in which any source construct lacks a preserved, weakened, external or unsupported mark, and refuses to let a target construct marked weakened carry the source construct's evidence grade.

## 20. Falsifier
If decisions made from translated representations with declared loss were no better protected than those with undeclared loss (no difference in errors traceable to lost content), declaring loss would not be doing its job and the record would be wrong.

## 21. Competency questions
- What content of the source did this translation not preserve?
- Is any downstream rule using a lost item as if it were present?
- Was the loss declared at translation, or discovered later?

## 22. Axiom bindings
- A28 Typed mapping: type and scope bound what a mapping claims to preserve; loss is measured against that claim.
- A54 Aggregation transparency: where translation aggregates across scales, the rule preserves known loss rather than hiding it.
- A12 Uncertainty explicitness: lost content is not silently read as absent or normal.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv (P015) and A_constraints_v3.0.csv (A12, A28, A54).
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: Centers for Medicare and Medicaid Services and National Center for Health Statistics, ICD-10-CM FY2027 code release (effective 1 October 2026), chapter 18 (R00 to R99), category R57 Shock, including R57.1 Hypovolemic shock; verified 2026-12-18.
- S4: National Center for Health Statistics and Centers for Medicare and Medicaid Services, 2018, Diagnosis Code Set General Equivalence Mappings: ICD-10-CM to ICD-9-CM and ICD-9-CM to ICD-10-CM, Documentation and User's Guide, 2018 release, approximate and combination entries (pages not verified) and code set sizes, about 14,500 ICD-9-CM and about 70,000 ICD-10-CM codes (page 3); verified 2026-12-18.
- S5: BCSO-UBSRL RC-3.0 release, UBSRL_predicates_v3.0.csv, definitions and source bases of the predicates named above.

## 24. Known gaps and limitations
RC-3.0 C014 added BCSO:0214 to P015's source basis, so the predicate built for this class now requires this record to bind it. The parent Quality assumes a single bearer, while loss inheres in a source-target pair. The code counts are approximate and edition-dependent.
S4 corrected 2026-12-18: code set sizes changed from about 14,000 and about 68,000 to about 14,500 (ICD-9-CM) and about 70,000 (ICD-10-CM), per the 2018 GEMs user's guide, page 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
