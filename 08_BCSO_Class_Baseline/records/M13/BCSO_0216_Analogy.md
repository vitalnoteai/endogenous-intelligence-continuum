---
id: BCSO:0216
label: Analogy
module: M13
parent: Information content entity
constraints: A28, A59
predicates: none
links:
  - BCSOR:065 BCSO:0206 | has mapping type: an analogy recorded as a mapping carries the heuristic type
  - BCSOR:018 BCSO:0211 | constrained by: an analogy is not upgraded to a stronger type until validation obligations are met (A28)
  - BCSOR:067 BCSO:0212 | has counterexample: the disanalogies, where the compared systems behave differently
---
# BCSO:0216 Analogy

## 1. Identity
ID BCSO:0216, label Analogy, module M13 Translation, RC-3.0 parent Information content entity.
RC-3.0 definition: "Similarity assertion used to compare systems without by itself entailing structural, functional, or causal equivalence; an analogy relied on in a decision must be recorded as a translation mapping of heuristic type, while an informal analogy need not be."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: an assertion of similarity. Its defining feature is what it does not entail. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names two systems and the respect in which they are said to be similar. "The baroreflex is like a thermostat" is one.
- Translation mapping BCSO:0205 with type heuristic: the required record of an analogy once it is relied on in a decision. An analogy used only informally, in teaching or design discussion, need not be recorded as a mapping. The test is reliance in a decision, not where the analogy was uttered or how carefully it was drawn.
- Translation mapping with type structural, functional, control or causal: makes an entailing claim; an analogy does not (A28). Test: would a discovered difference count against the assertion? For an analogy, differences are expected and do not refute it; for a typed mapping within scope, they do.
- Mechanism-preserving mapping BCSO:0217: the strongest claim; the furthest from analogy.
- Hypothesis BCSO:0113: a candidate explanation to be tested. An analogy often generates hypotheses but is not one.

## 4. Necessary conditions
- Two systems or constructs compared.
- An asserted similarity in some respect.
- No entailment of structural, functional or causal equivalence. Add an entailment and the assertion is a typed mapping that must meet that type's burden.
- If the analogy is relied on in a decision, a translation mapping record of heuristic type (BCSO:0205) exists for it. An analogy not relied on in a decision carries no such requirement.

## 5. Required attributes
- `source_ref`, `target_ref`, `respect` (what is similar), `known_disanalogies[]`, `purpose` (teaching, hypothesis generation, design exploration), `asserted_by`, `asserted_at` (A02).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has mapping type (BCSOR:065) BCSO:0206 Mapping type: heuristic, with no decision authority.
- constrained by (BCSOR:018) BCSO:0211 Validation obligation: upgrading the analogy to functional, control or causal type requires discharging the obligations for that type.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: known disanalogies are recorded so the analogy is not over-read.

## 7. Domain profile bindings
Not warranted: no external terminology codes analogy; SKOS relatedMatch is too weak to say what respect is similar.

## 8. Physiological exemplar
"The baroreflex is like a thermostat": both sense a variable and act to return it toward a set level. A household thermostat is usually on-off with a dead band, whereas the baroreflex is graded, with a roughly sigmoidal relation between pressure and reflex output, and resets over hours to days of sustained pressure change [S2, high]. The analogy is useful for teaching negative feedback and misleading if used to predict response size.

## 9. Failure and pathophysiology
The characteristic failure is promotion without evidence: an analogy that helped design or teach is later cited as if it established function, control or mechanism, which A28 forbids [S1, high]. Structure-mapping theory describes how good analogies map relational structure rather than surface features, and how surface similarity can mislead [S3, moderate].

## 10. Observables and measurement
Not warranted: an analogy is a similarity assertion with no measured quantity of its own.

## 11. Temporal behaviour
Not warranted: an analogy has no time behaviour beyond its recorded date and any later upgrade to a typed mapping.

## 12. Clinical reasoning use
The question it answers: "What can this comparison suggest, and what must it not be used to conclude?" Ignoring the class lets teaching metaphors, such as "the kidney is a filter", stand in for mechanistic reasoning about tubular reabsorption and secretion that the metaphor omits. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an analogy has no decision authority, so it may not justify an intervention by itself.

## 14. Non-biological realization
"An immune system for computer networks": intrusion-detection designs inspired by self-nonself discrimination. Useful for generating designs, not evidence of equivalent mechanism. Mapping kind: heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
An analogy is a partial correspondence a: R_s ⇀ R_t between relations of source and target, with a declared respect ρ, and no inference rule φ_s(x) ⇒ φ_t(a(x)). In structure-mapping terms, a one-to-one alignment of relational structure, preferring systems of connected relations [S3, moderate].

## 16. Parameters and ranges
Not warranted: an analogy has no executable numeric parameters; its only levels are the heuristic type and TM0 ceiling.

## 17. Computational realization
A `TranslationMapping` with type heuristic and TM0 wherever the analogy is relied on in a decision, or an informal `Analogy` note attached to a design artifact where it is not. RT05 (semantic validator) refuses any rule, alert or action whose justification chain rests on an analogy alone, and refuses a type upgrade without new evidence and provenance. [authoring judgment]

## 18. Predicate roles
No release predicate names Analogy. Under P012 MappingEntitled a heuristic mapping is entitled only to non-consequential uses (questions, hypotheses, design exploration), so this class always yields FALSE for consequence-bearing use [S1, high].

## 19. Executable check
`check_analogy(a)` refuses any use with decision authority, refuses an analogy relied on in a decision that has no heuristic translation mapping record, refuses promotion to functional, control or causal type without discharged obligations, and refuses an analogy with no stated respect of similarity.

## 20. Falsifier
If analogies used only to generate hypotheses were no more productive than random pairings at producing hypotheses that later passed target-domain tests, the class's claimed use would be empty and the record would need revision.

## 21. Competency questions
- In what respect are these systems said to be similar?
- What is the analogy permitted to support?
- Which disanalogies are known?

## 22. Axiom bindings
- A28 Typed mapping: an analogy is not upgraded to causal equivalence without additional evidence.
- A59 Maturity-gated use: an analogy sits at TM0 and carries no decision authority.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv (A28, A59), Mapping_kinds_v3.0.csv, TM_levels_v3.0.csv and UBSRL_predicates_v3.0.csv (P012).
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia, ISBN 978-0-323-59712-8; chapter 18, Nervous Regulation of the Circulation and Rapid Control of Arterial Pressure, baroreceptor reflex and resetting (page not verified); verified 2026-12-18.
- S3: Gentner D, 1983, Structure-mapping: a theoretical framework for analogy, Cognitive Science 7(2):155 to 170.

## 24. Known gaps and limitations
RC-3.0 C075 settled the boundary this record left open: an analogy relied on in a decision must be recorded as a translation mapping of heuristic type, and only then, so informal analogies stay outside the mapping register. What "relied on in a decision" covers is still read from the profile, not from the release. The release relations have no "disanalogous in" relation, so known disanalogies are recorded as counterexamples, which is close but not exact.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
