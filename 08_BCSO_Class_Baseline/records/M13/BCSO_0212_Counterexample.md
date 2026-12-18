---
id: BCSO:0212
label: Counterexample
module: M13
parent: Evidence item
constraints: A30, A40
predicates: P012
links:
  - BCSOR:030 BCSO:0205 | evidence against: a counterexample weakens the translation mapping it was raised against
  - BCSOR:034 BCSO:0208 | updates belief in: a recorded counterexample lowers or caps mapping confidence
  - BCSOR:066 BCSO:0213 | has boundary condition: a counterexample holds under the specified conditions in which the failure was observed
  - BCSOR:031 BCSO:0109 | has provenance: origin, method and time of the failing observation
---
# BCSO:0212 Counterexample

## 1. Identity
ID BCSO:0212, label Counterexample, module M13 Translation, RC-3.0 parent Evidence item.
RC-3.0 definition: "Observation or case demonstrating that a proposed mapping, axiom, or generalization fails under specified conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact of the evidence kind: an observation or case, with the conditions under which it shows failure. Parent Evidence item fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the generalization it is against, the observation or case, and the conditions. "In conscious mammals losing about 30 percent of blood volume, heart rate falls while pressure collapses" is a counterexample to the generalization "heart rate rises monotonically with compensatory effort" [S2, moderate].
- Evidence item BCSO:0100: any evidence. A counterexample is evidence of failure of a general claim under stated conditions.
- Boundary condition BCSO:0213: a declared limit on where a claim holds. A counterexample is the case that often reveals the limit; once the limit is declared, the case is explained rather than open.
- Evidence conflict BCSO:0106: inconsistency between evidence items. A counterexample is inconsistency between evidence and a general claim.
- Nonresponse BCSO:0150: a patient who did not respond. It becomes a counterexample only when it is used against a stated generalization.

## 4. Necessary conditions
- A named target claim (mapping, axiom or generalization).
- An observation or case in which that claim fails.
- The conditions of the failure. Without conditions the case cannot be placed against the claim's scope.

## 5. Required attributes
- `target_claim_ref`, `observation_ref` or case description, `conditions`, `failure_mode` (what the claim predicted versus what happened), `status` (open, explained by boundary condition, refuted), `provenance_ref`, `observed_at` (A02).

## 6. Connections
- is_a Evidence item (release parent, BCSO:0100 Evidence item in M07).
- evidence against (BCSOR:030) BCSO:0205 Translation mapping: the phase II observation is evidence against a control mapping that treats heart rate as effort.
- updates belief in (BCSOR:034) BCSO:0208 Mapping confidence: confidence is lowered or capped until the case is explained.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the case holds under its stated conditions (species, loss rate, anaesthesia).
- has provenance (BCSOR:031) BCSO:0109 Provenance record: who observed it, how, when.
- Incoming: Translation mapping BCSO:0205, Boundary condition BCSO:0213, Analogy BCSO:0216 and Mechanism-preserving mapping BCSO:0217 have counterexamples (BCSOR:067); Semantic drift BCSO:0215 manifests as counterexamples.

## 7. Domain profile bindings
Not warranted: no external terminology codes a counterexample; it is a role an evidence item plays against a claim.

## 8. Physiological exemplar
In acute haemorrhage the first phase is baroreflex-mediated tachycardia and vasoconstriction; near 30 percent blood loss a second phase appears with sympathoinhibition, bradycardia and hypotension [S2, moderate], first described in human posthaemorrhagic fainting [S3, moderate]. It is a counterexample to any mapping that reads heart rate as a monotone measure of compensatory effort.

## 9. Failure and pathophysiology
Counterexamples are mishandled by being ignored (the mapping keeps its confidence), by being dismissed as noise without testing, by being over-generalized (one case taken to refute a claim everywhere, outside its conditions), and by being explained away by a boundary condition added after the fact with no independent support. [authoring judgment]

## 10. Observables and measurement
Not warranted: the observables belong to the underlying observation, and this class adds only the relation to a claim.

## 11. Temporal behaviour
Open when recorded; later explained by a declared boundary condition, accepted as refuting the claim, or found to be an error. It is not deleted when explained. [authoring judgment]

## 12. Clinical reasoning use
The question it answers: "Where is this rule or model known to break?" Ignoring counterexamples sustained the belief that suppressing post-infarction ventricular ectopy would reduce death until a randomized trial showed the opposite [S4, high].

## 13. Intervention and pharmacological evidence
The Cardiac Arrhythmia Suppression Trial: encainide and flecainide suppressed ventricular ectopy after myocardial infarction, as the surrogate mechanism predicted, but increased mortality compared with placebo, and those arms were stopped early [Evidence: RCT] [S4, high]. It is a standard counterexample to "surrogate improvement entails outcome benefit", which P018 MechanismMatched also rejects [S1, high].

## 14. Non-biological realization
A proprietary sepsis prediction model, validated by its developer, showed much lower discrimination when externally validated at another hospital system, a counterexample to the transport of the model's reported performance [S5, moderate]. Mapping kind: identity/reuse (the same class, a counterexample, in a computational domain); TM0. [authoring judgment]

## 15. Mathematical representation
For a general claim ∀x ∈ S: φ(x) with scope S, a counterexample is a case x* with x* ∈ S (under the stated conditions) and ¬φ(x*). If x* ∉ S the case does not count against the claim as scoped; it may still motivate narrowing or widening the scope. [authoring judgment]

## 16. Parameters and ranges
- blood loss at which phase II sympathoinhibition typically appears | L_phaseII | about 30 | percent of blood volume | [S2, moderate]
- external AUC of a sepsis model, versus developer-reported 0.76 to 0.83 | AUC_ext | about 0.63 | dimensionless | [S5, moderate]

## 17. Computational realization
A `Counterexample` object linked to its target claim, held in RT06 (event-sourced state store). RT05 (semantic validator) caps the confidence of any claim with an open in-scope counterexample and refuses its use above TM0 until the case is resolved. RT09 (assurance kernel) reads counterexamples when evaluating P012. [authoring judgment]

## 18. Predicate roles
- P012 MappingEntitled(mapping, use, Profile): counterexamples are one of the inputs P012 reads, and RC-3.0 names this class in its source basis [S6, high]. What the class contributes is the record of where the mapping is known to fail: an open counterexample whose conditions lie inside the mapping's declared scope blocks entitlement for the proposed use until it is explained by a declared boundary condition or refuted, and a counterexample outside that scope does not count against entitlement [S6, high].
P018 MechanismMatched is not bound here: the CAST result in field 13 is a counterexample to surrogate reasoning, but the predicate reads the intervention and the mechanism hypothesis, not the counterexample [S6, high].

## 19. Executable check
`check_counterexample(x, claim)` refuses to record a counterexample without conditions, refuses to count it against a claim when its conditions fall outside the claim's scope, and refuses to close an open counterexample without either a declared boundary condition or a refutation.

## 20. Falsifier
If a recorded counterexample, reproduced under its stated conditions, showed the claim holding after all, it would be refuted as a counterexample; if counterexamples generally failed to replicate, the class would not be separating real failures from noise.

## 21. Competency questions
- What cases are known to break this mapping or generalization?
- Under which conditions did each failure occur?
- Is each counterexample open, explained by a boundary condition, or refuted?

## 22. Axiom bindings
- A30 Counterexample obligation: a general principle specifies observations that would count against it; this class is where they are recorded.
- A40 Falsifiability: claims of cross-domain usefulness are tested in ways capable of showing failure of transfer; the results that show failure are counterexamples.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv (A30, A40) and UBSRL_predicates_v3.0.csv (P012, P018).
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: Barcroft H, Edholm OG, McMichael J and Sharpey-Schafer EP, 1944, Posthaemorrhagic fainting: study by cardiac output and forearm flow, Lancet 1944, vol. I, 489 to 491 (volume and pages confirmed from citing literature; DOI not verified); verified 2026-12-18.
- S4: Echt DS et al., 1991, Mortality and morbidity in patients receiving encainide, flecainide, or placebo: the Cardiac Arrhythmia Suppression Trial, New England Journal of Medicine 324(12):781 to 788.
- S5: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S6: BCSO-UBSRL RC-3.0 release, UBSRL_predicates_v3.0.csv, definitions and source bases of the predicates named above.

## 24. Known gaps and limitations
RC-3.0 C012 added BCSO:0212 to P012's source basis, so the predicate that reads counterexamples directly now requires this record to bind it. The definition covers counterexamples to axioms as well as mappings, which reaches outside M13. The release relations have no "explained by" relation linking a counterexample to the boundary condition that resolves it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
