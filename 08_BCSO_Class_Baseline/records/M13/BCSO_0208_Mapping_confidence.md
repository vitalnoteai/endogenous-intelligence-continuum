---
id: BCSO:0208
label: Mapping confidence
module: M13
parent: Quality
constraints: A12, A59
predicates: none
links:
  - BCSOR:018 BCSO:0211 | constrained by: confidence cannot exceed the level whose validation obligations are met
  - BCSOR:027 BCSO:0102 | moderated by: the quality of the supporting evidence raises or lowers confidence
---
# BCSO:0208 Mapping confidence

## 1. Identity
ID BCSO:0208, label Mapping confidence, module M13 Translation, RC-3.0 parent Quality.
RC-3.0 definition: "Degree of support for a translation claim under a declared evidence and validation framework; it grades support for the claim and does not substitute for the mapping's declared TM level, which states the validation maturity reached."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a translation claim, graded relative to a named framework. It is not a probability that the mapping is true unless the framework says so. Parent Quality fits, with the caveat that it inheres in an information artifact rather than a material bearer. [authoring judgment]

## 3. Scope and distinctions
An instance is one graded value, attached to one translation claim, under one declared framework (for example a four-level grade from very low to high, or a 0 to 1 score).
- TM level (the release's TM0 to TM5): an ordinal of validation achieved, with a permitted-use ceiling. Confidence grades support within that level. Test: a TM2 mapping can carry high confidence that the functional claim holds; that does not make it TM3.
- Evidence quality BCSO:0102: a quality of the evidence. Mapping confidence is a quality of the claim the evidence supports.
- Evidence sufficiency BCSO:0103: whether evidence is enough for a use. Confidence is a degree; sufficiency is a threshold decision against it.
- Diagnostic confidence BCSO:0125: confidence in a diagnosis about a patient; mapping confidence is about a cross-domain claim.

## 4. Necessary conditions
- A declared evidence and validation framework. A confidence value with no framework is uninterpretable.
- A translation claim it grades.
- A value within the framework's declared range, or an explicit UNKNOWN.

## 5. Required attributes
- `mapping_ref`, `framework` (name and version), `value`, `value_range`, `evidence_refs[]`, `assessed_by`, `assessed_at` (A02), `counterexamples_considered[]`.

## 6. Connections
- is_a Quality (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0211 Validation obligation: a mapping cannot be graded above the level whose obligations are satisfied.
- moderated by (BCSOR:027) BCSO:0102 Evidence quality: confidence is raised by direct, consistent, precise target-domain evidence and lowered by indirect or biased evidence.
- Incoming: Translation mapping BCSO:0205 has uncertainty represented by it; Counterexample BCSO:0212 updates belief in it.

## 7. Domain profile bindings
In a terminology-interoperability profile, SSSOM provides a `confidence` slot scored 0 to 1 for each mapping [S2, high]. It is a close match for the value but not for the class: SSSOM does not require the framework that gives the number its meaning. [authoring judgment]

## 8. Physiological exemplar
Not warranted: mapping confidence grades a cross-domain claim, and it has no physiological structure or value of its own.

## 9. Failure and pathophysiology
Confidence fails by being unframed (a number with no stated framework), by being inherited (the source physiology is certain, so the mapping is treated as certain), by ignoring counterexamples, and by collapse: UNKNOWN recorded as low or zero, or as high by default, which A12 forbids [S1, high]. A further failure is conflating confidence with permission; A59 bounds permitted consequence by TM level and governance as well [S1, high].

## 10. Observables and measurement
Read from the declared framework. Under a GRADE-style framework the observable is an ordinal grade (high, moderate, low, very low) reached by downgrading for risk of bias, inconsistency, indirectness, imprecision and publication bias [S3, high]. Cross-domain translation is a case of indirectness, so evidence from the source domain alone should be downgraded for the target. [authoring judgment]

## 11. Temporal behaviour
Not static: confidence is revised when target-domain evidence or counterexamples arrive and when the source or target drifts. Each revision is a new dated value with provenance. [authoring judgment]

## 12. Clinical reasoning use
The question it answers: "How much should this borrowed construct be trusted here, and by what standard?" Ignoring it treats a well-established physiological fact (the baroreflex holds MAP) as if it gave equal confidence to its engineering analogue. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: mapping confidence is a graded quality of an assertion, and no intervention acts on it.

## 14. Non-biological realization
Not warranted: the class is domain-neutral by construction, and every instance already grades a target-domain claim.

## 15. Mathematical representation
c ∈ V_F ∪ {UNKNOWN}, where V_F is the value set of framework F (ordinal or [0, 1]). Constraint: c ≤ c_max(O_met), the highest value whose validation obligations are met. A recorded unresolved counterexample within scope caps c below the framework's top value. [authoring judgment]

## 16. Parameters and ranges
- SSSOM confidence score | c_SSSOM | 0 to 1 | dimensionless | [S2, high]
- GRADE certainty levels | c_GRADE | high, moderate, low, very low | ordinal level | [S3, high]

## 17. Computational realization
A typed value on `TranslationMapping` with a mandatory framework tag. RT04 (type and unit checker) checks the value against the framework range. RT05 (semantic validator) refuses values above the obligation ceiling and preserves UNKNOWN. RT09 (assurance kernel) reads it, with TM level and governance state, when deciding whether consequence-bearing use is entitled. [authoring judgment]

## 18. Predicate roles
No release predicate names Mapping confidence. P012 MappingEntitled reads evidence and counterexamples, which confidence summarizes, and P006 EvidenceSufficient applies a profile threshold to support, so this class is an indirect input to both [S1, high].

## 19. Executable check
`check_confidence(m)` refuses a value without a framework, refuses a value outside the framework's range, refuses a value above the ceiling set by unmet validation obligations, refuses a use that reads the confidence value in place of the mapping's declared TM level, and refuses to convert UNKNOWN to a number.

## 20. Falsifier
If mappings graded high under a declared framework failed in target-domain tests as often as those graded low, the confidence values would carry no information and the record's claim that confidence tracks support would be wrong.

## 21. Competency questions
- How strongly supported is this mapping, under which framework?
- What would raise or lower the grade?
- Is the grade capped by an unmet obligation or an open counterexample?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unknown or low confidence is not collapsed into false or normal.
- A59 Maturity-gated use: confidence alone does not set permitted consequence; TM level, target evidence, governance and counterexamples bound it.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv (A12, A59) and UBSRL_predicates_v3.0.csv (P006, P012).
- S2: Matentzoglu N et al., 2022, A Simple Standard for Sharing Ontological Mappings (SSSOM), Database (Oxford) 2022:baac035.
- S3: Guyatt GH et al., 2008, GRADE: an emerging consensus on rating quality of evidence and strength of recommendations, BMJ 336:924 to 926.

## 24. Known gaps and limitations
RC-3.0 C069 added to the definition that confidence grades support for the claim and does not substitute for the declared TM level, and P012 now names the TM level among its inputs, so the relation between the two is stated in the release rather than left to this record. The parent Quality is defined for bearers of qualities, while this class inheres in an assertion. The link to its mapping uses "has uncertainty" (BCSOR:032), which treats confidence as an uncertainty representation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
