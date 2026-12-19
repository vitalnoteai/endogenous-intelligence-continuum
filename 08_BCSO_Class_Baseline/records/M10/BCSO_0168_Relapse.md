---
id: BCSO:0168
label: Relapse
module: M10
parent: Recurrence
constraints: A12, A14, A22
predicates: P011
links:
  - BCSOR:051 BCSO:0158 | recurs after: relapse follows a period meeting declared remission or recovery criteria
  - BCSOR:026 BCSO:0116 | mediated by: relapse runs through persistence or reactivation of the same modeled mechanism
  - BCSOR:027 BCSO:0086 | moderated by: maintaining factors still present make relapse more likely
  - BCSOR:028 BCSO:0095 | manifests as: relapse shows as the return of the condition's defined manifestations
---
# BCSO:0168 Relapse

## 1. Identity
ID BCSO:0168, label Relapse, module M10 Response, Recovery & Prevention, RC-3.0 parent Recurrence.
RC-3.0 definition: "Return of manifestations or dysfunction associated with persistence/reactivation of the same modeled condition after a period meeting declared recovery or remission criteria."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An event, a subclass of Recurrence BCSO:0162, distinguished by identity of the underlying condition. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the return of manifestations attributed to the same modeled condition persisting or reactivating: rebleeding from the same unhealed ulcer after initial haemostasis, or AML returning with 5 percent or more marrow blasts after complete remission.
- Recurrence BCSO:0162: the parent, which does not commit to same or different cause.
- Reinjury or repeat failure BCSO:0169: a new failure event in a recovered structure, not presuming the same mechanism. Test: is the same condition (same lesion, same disease clone) responsible?
- Progression BCSO:0090: worsening without an intervening improvement.

## 4. Necessary conditions
- A prior period meeting declared recovery or remission criteria, as both the definition and the parent now require; improvement that meets no declared criterion is not enough.
- Return of manifestations or dysfunction.
- Evidence or a declared model that the same condition persisted or reactivated. Without that, the event is recurrence of undetermined type.

## 5. Required attributes
- All of BCSO:0162, plus `condition_ref` (same as the prior episode), `identity_evidence` (same lesion at endoscopy, same clone by molecular markers), `identity_status` (established, presumed, unknown).

## 6. Connections
- is_a Recurrence BCSO:0162 (release parent, this module).
- recurs after (BCSOR:051) BCSO:0158 Remission: the prior period must meet declared remission or recovery criteria, not merely show improvement.
- mediated by (BCSOR:026) BCSO:0116 Mechanism: persistent ulcer, residual leukaemic clone.
- moderated by (BCSOR:027) BCSO:0086 Maintaining factor: H. pylori persistence, continued NSAID use; measurable residual disease.
- manifests as (BCSOR:028) BCSO:0095 Manifestation.

## 7. Domain profile bindings
In a haematological oncology profile, relapse after complete remission is defined by the European LeukemiaNet criteria (reappearance of 5 percent or more marrow blasts, circulating blasts, or extramedullary disease) [S1, high]. [authoring judgment]

## 8. Physiological exemplar
Peptic ulcer rebleeding after endoscopic haemostasis is usually from the same lesion, most often within the first days; second-look endoscopy shows the same ulcer bleeding again [S2, high]. AML relapse after complete remission is the clearest formal example, with measurable residual disease as a known predictor [S1, high].

## 9. Failure and pathophysiology
Relapse occurs because the mechanism was suppressed, not removed: clot without healed mucosa, a leukaemic clone below morphological detection [S1, high] [S2, high]. The reasoning failure is assuming identity without evidence: calling a bleed from a new lesion a relapse leads to repeating a therapy aimed at the wrong site (A14).

## 10. Observables and measurement
The condition's manifestations plus evidence of identity: endoscopic localisation, molecular or flow markers matching the original clone [S1, high] [S2, high].

## 11. Temporal behaviour
Often early after improvement for mechanically unstable lesions (days for ulcer rebleeding), later and with a long tail for chronic conditions (months to years in AML) [S1, high] [S2, high].

## 12. Clinical reasoning use
Question: is this the same disease coming back, and what kept it alive? Identifying relapse points to the maintaining factor and to inadequacy of the first treatment's depth [authoring judgment].

## 13. Intervention and pharmacological evidence
After rebleeding from a peptic ulcer, repeat endoscopic therapy is recommended, with transcatheter embolization or surgery if it fails [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A memory-leak outage that returns weeks after a restart cleared it, because the leaking code was never fixed [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Relapse(e) = Recurrence(e, S_prior, H) ∧ SameCondition(e, S_prior), with SameCondition established by declared identity evidence, presumed under a stated model, or UNKNOWN. [authoring judgment]

## 16. Parameters and ranges
- AML relapse marrow blast threshold after complete remission | blasts_relapse | 5 or more | percent | [S1, high]

## 17. Computational realization
A `Relapse` event, created by RT05 (semantic validator) as a specialization of a Recurrence event when identity evidence links it to the prior condition; without such evidence RT05 keeps it as Recurrence with subtype undetermined. RT11 (monitor) reopens the maintaining-factor obligation [S3, high]. [authoring judgment]

## 18. Predicate roles
- P011 Recurrence(event, prior_state, H, Profile): relapse is a kind of recurrence, so P011 applies; P011 names only the parent BCSO:0162 in its source basis [S4, high]. The same-condition test is an extra profile rule on top of P011.

## 19. Executable check
`relapse(event, prior_condition, identity_evidence)` refuses to classify an event as relapse when P011 is not TRUE, or when identity evidence is absent and no presumption model is declared; it then returns recurrence with subtype UNKNOWN.

## 20. Falsifier
If events classed as relapse respond to repeat of the original therapy no better than events classed as repeat failure from a new mechanism, the same-condition distinction is not tracking anything therapeutically real.

## 21. Competency questions
- Is the returning dysfunction the same modeled condition as before?
- What maintaining factor or residual mechanism allowed it to return?
- Should the original therapy be repeated, deepened or replaced?

## 22. Axiom bindings
- A12 Uncertainty explicitness: identity not established stays UNKNOWN.
- A14 Causal-claim burden: asserting persistence of the same condition is a causal claim with a model.
- A22 Recovery persistence: relapse presupposes a prior period meeting explicit criteria.

## 23. Source register
- S1: Döhner H et al., 2022, Diagnosis and management of AML in adults: 2022 recommendations from an international expert panel on behalf of the ELN, Blood 140(12):1345 to 1377.
- S2: Laine L, Barkun AN, Saltzman JR, Martel M and Leontiadis GI, 2021, ACG Clinical Guideline: Upper Gastrointestinal and Ulcer Bleeding, American Journal of Gastroenterology 116(5):899 to 917.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P011.

## 24. Known gaps and limitations
RC-3.0 C038 replaced "after improvement" with the parent's "period meeting declared recovery or remission criteria", so the subclass no longer loosens the condition it inherits and the choice this record had made by hand is now carried by the release. There is no release relation for "same condition as", so identity is carried as an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
