---
id: BCSO:0215
label: Semantic drift
module: M13
parent: Process
constraints: A35, A33
predicates: none
links:
  - BCSOR:060 BCSO:0218 | recorded in: version history in translation provenance is how drift is detected and dated
  - BCSOR:028 BCSO:0212 | manifests as: drift shows up as cases where a previously valid mapping now fails
  - BCSOR:072 BCSO:0223 | has trend: drift is tracked as a trend in agreement or performance over time
---
# BCSO:0215 Semantic drift

## 1. Identity
ID BCSO:0215, label Semantic drift, module M13 Translation, RC-3.0 parent Process.
RC-3.0 definition: "Change in meaning of a mapped concept over time, implementation, community, or context that threatens comparability."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: meaning changes gradually or in steps across time, implementations, communities or contexts. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a mapped concept, the dimension along which its meaning changed (time, implementation, community, context) and the comparability it threatens. The 2016 redefinition of sepsis from a SIRS-based to an organ-dysfunction-based definition changed which patients a "sepsis" label covers, so cohorts labelled before and after are not directly comparable [S2, high].
- Translation loss BCSO:0214: content dropped at one act of translation. Drift needs no new translation; the meaning moves while the mapping stands still.
- Regime shift BCSO:0287: a change in the dynamics of the system described. Drift is a change in what the words or variables mean. Test: did the patients change, or did the label change? A real change in case-mix is dataset shift, not drift, though both break transported models [S3, moderate].
- Counterexample BCSO:0212: a case showing failure. Drift is one cause of counterexamples appearing after validation.
- Diagnostic revision BCSO:0132: revising a diagnosis for one patient; drift is change in the meaning of the concept itself.

## 4. Necessary conditions
- A mapped concept with a meaning that was fixed at some reference point (a version, a date, a community).
- A change in that meaning along at least one dimension.
- A comparability that the change threatens. A change that affects no comparison in use is a revision, not drift that matters here.

## 5. Required attributes
- `concept_ref`, `mapping_refs[]`, `dimension` (time, implementation, community, context), `reference_version`, `current_version`, `detected_at` and `onset_estimate` (A02), `evidence_refs[]`, `affected_comparisons[]`.

## 6. Connections
- is_a Process (release parent, BCSO:0014 Process in M02).
- recorded in (BCSOR:060) BCSO:0218 Translation provenance: versioned mappings and source definitions let drift be dated.
- manifests as (BCSOR:028) BCSO:0212 Counterexample: a mapping validated on the old meaning fails on cases labelled under the new one.
- has trend (BCSOR:072) BCSO:0223 Trend: falling inter-rater agreement or model performance over successive periods.
- Incoming: Translation loss BCSO:0214 contributes to it.

## 7. Domain profile bindings
Not warranted: no external terminology codes semantic drift as such; terminology release notes describe changes only in narrative.

## 8. Physiological exemplar
Not warranted: drift is a change in meaning of a concept, so the physiology it refers to need not change at all.

## 9. Failure and pathophysiology
Drift harms comparability without any visible error: a model, threshold or mapping keeps running on a concept that now means something else [S3, moderate]. Reasoning fails when results across the change are pooled or compared as if the label were stable, or when an automated system silently updates a definition, which A33 forbids where review is required [S1, high].

## 10. Observables and measurement
Proxies: change over time in prevalence of a label with no change in underlying measurements; falling agreement between coders or raters (Cohen's kappa) on the same cases [S5, moderate]; falling discrimination or calibration of a model built on the old meaning [S3, moderate]; diffs between successive versions of a definition or code system.

## 11. Temporal behaviour
Can be a step (a new guideline or code release on a known date) or gradual (local practice slowly widening a label). Gradual drift is the harder case because no version boundary marks it. [S4, moderate]

## 12. Clinical reasoning use
The question it answers: "Does this label mean today what it meant when the rule or model was built?" Ignoring it misreads apparent changes in sepsis incidence or mortality across the 2016 definition change as clinical trends [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: semantic drift is a change in meaning of concepts, and no drug or clinical intervention acts on it.

## 14. Non-biological realization
Concept drift in deployed machine-learning systems, in which the relation between inputs and the target label changes after training, degrading performance [S4, moderate]. Mapping kind: identity/reuse (the same class in a computational domain); TM0. [authoring judgment]

## 15. Mathematical representation
Let M_v(c) be the extension (set of cases labelled c) under version or context v. Drift between v and v′ is a nonzero distance d(M_v(c), M_v′(c)) on the same underlying population, for example 1 − Jaccard(M_v, M_v′), or, in a predictive setting, a change in P_v(y | x) ≠ P_v′(y | x) with P(x) held fixed [S4, moderate].

## 16. Parameters and ranges
- SOFA increase defining organ dysfunction in Sepsis-3 | ΔSOFA | 2 or more | points | [S2, high]
- kappa band conventionally called substantial agreement | κ_sub | 0.61 to 0.80 | dimensionless | [S5, moderate]

## 17. Computational realization
A `DriftEvent` raised by RT11 (monitor) when label prevalence, agreement or model performance trends beyond a profile threshold, or when RT03 (ontology and profile resolver) sees a new version of a source definition. RT05 (semantic validator) refuses comparisons across versions that a drift event marks incompatible unless a crosswalk is declared. RT12 replays past decisions against the version in force at the time (A35). [authoring judgment]

## 18. Predicate roles
No release predicate names Semantic drift. P014 VersionClosed makes drift detectable by requiring every material version to be resolvable, and P012 MappingEntitled should read an open drift event as an unmet condition, so this class is an indirect input to both [S1, high].

## 19. Executable check
`check_drift(c, v, v_prime)` refuses to pool or compare results labelled under incompatible versions without a declared crosswalk, refuses a silent automated update of a governed definition (A33), and returns UNKNOWN when the version of a label cannot be resolved.

## 20. Falsifier
If a concept flagged as drifted showed no change in extension on the same underlying cases between versions, and no change in model performance, the drift claim would be false.

## 21. Competency questions
- Has the meaning of this mapped concept changed since the mapping was validated?
- Along which dimension (time, implementation, community, context) did it change?
- Which comparisons or models does the change invalidate?

## 22. Axiom bindings
- A35 Version provenance: class, mapping and rule versions used in a decision stay identifiable, which is what lets drift be detected and dated.
- A33 No hidden semantic mutation: automated reasoning may propose a change of meaning but does not silently apply it where review is required.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv (A33, A35) and UBSRL_predicates_v3.0.csv (P012, P014).
- S2: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.
- S3: Finlayson SG et al., 2021, The clinician and dataset shift in artificial intelligence, New England Journal of Medicine 385(3):283 to 286.
- S4: Gama J, Žliobaitė I, Bifet A, Pechenizkiy M and Bouchachia A, 2014, A survey on concept drift adaptation, ACM Computing Surveys 46(4), article 44.
- S5: Landis JR and Koch GG, 1977, The measurement of observer agreement for categorical data, Biometrics 33(1):159 to 174.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the frozen set has no class for a definition version or a crosswalk between versions, so drift is linked to provenance and trend rather than to the two meanings it relates. Distinguishing drift (label changes) from dataset shift (population changes) needs measurements of the same cases under both versions, which are often unavailable. Kappa bands are conventional, not validated thresholds.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
