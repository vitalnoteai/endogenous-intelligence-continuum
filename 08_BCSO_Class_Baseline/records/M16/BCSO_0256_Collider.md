---
id: BCSO:0256
label: Collider
module: M16
parent: BCSO:0173
constraints: A12, A15, A48
predicates: none
links:
  - BCSOR:084 BCSO:0117 | the collider role is declared relative to a path in a declared causal model
  - BCSOR:025 BCSO:0108 | conditioning on a collider contributes collider-stratification bias to an estimate
  - BCSOR:003 BCSO:0258 | a collider bears the selection-variable role when inclusion or observation is conditioned on it
  - BCSOR:110 BCSO:0251 | role of: the collider role is borne by a causal variable, which stays the bearer type
---
# BCSO:0256 Collider

## 1. Identity
ID BCSO:0256, label Collider, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent BCSO:0173 Role.
RC-3.0 definition: "A variable causally influenced by two or more variables such that conditioning on it may induce noncausal association."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role. Collider status is held by a variable on a particular path (two arrowheads meet at it), so one variable can be a collider on one path and not on another. RC-3.0 parents it to Role BCSO:0173, asserted relative to a declared model and path (A48), with Causal variable BCSO:0251 as the bearer type. [authoring judgment]

## 3. Scope and distinctions
An instance is a common effect on a path: "arrived at hospital alive" is influenced both by injury severity and by prehospital care, so restricting a study to patients who arrived alive conditions on a collider and can make prehospital care look harmful or helpful spuriously [S1, high].
- Confounder BCSO:0254: a common cause; adjusting for it removes bias, whereas adjusting for a collider induces it.
- Mediator BCSO:0255: on a directed path from exposure to outcome; a collider is not a cause of the outcome on the path in question.
- Selection mechanism BCSO:0258: the process that conditions on a variable; when it conditions on a collider it produces selection bias.
- Bias BCSO:0108: the result, not the variable.

## 4. Necessary conditions
- At least two variables on a declared path have arrows into it.
- The assertion names the path or the pair whose association is at issue. A variable is a collider only relative to a path.
- Conditioning on it (or on a descendant) opens the path. If no analysis conditions on it, the role is latent and harmless.

## 5. Required attributes
- `variable_ref`, `model_ref`, `path_ref` (the two parents whose arrows meet), `conditioned_on: true|false|via_descendant`, `conditioning_mode` (restriction, stratification, adjustment, selection).

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent): the collider role is asserted relative to a declared causal model, not held as a type of the variable.
- role of (BCSOR:110) BCSO:0251 Causal variable: the variable that bears the role in that model.
- has causal role (BCSOR:084) BCSO:0117 Causal model: the role is path and model relative.
- contributes to (BCSOR:025) BCSO:0108 Bias: conditioning creates collider-stratification bias.
- participates in (BCSOR:003) BCSO:0258 Selection mechanism: when inclusion is conditioned on it.

## 7. Domain profile bindings
Not warranted: collider status is a structural property of a path in a stated model, and no clinical terminology codes variables by path structure.

## 8. Physiological exemplar
In trauma research, studies restricted to patients who reached the emergency department alive or who survived long enough to be transfused condition on a variable influenced by both injury severity and early interventions; by the structural account of selection bias this can induce spurious association between them [S1, high] [authoring judgment]. In massive-transfusion registries, receiving a high plasma ratio required surviving long enough to receive it, which inflated the apparent benefit [S3, moderate]; reading survival time as lying on a collider-like path is an interpretation the source does not state [authoring judgment].

## 9. Failure and pathophysiology
The reasoning failure is adjusting for or restricting on everything that "might matter". Adjusting for a post-injury variable caused both by the exposure and by an unmeasured determinant of the outcome induces association where none exists [S1, high]. The "obesity paradox" and similar paradoxes in selected cohorts are commonly explained in part by collider stratification [S4, moderate].

## 10. Observables and measurement
Not warranted: a collider is detected from the declared causal structure and the analysis plan, not from any measured value of the variable itself.

## 11. Temporal behaviour
A collider usually lies later in time than at least one of its parents; post-exposure variables are the commonest colliders in clinical analyses [S1, high].

## 12. Clinical reasoning use
Question: has this analysis conditioned on something caused by both the exposure and the outcome's other causes? Ignoring the class leads to trusting associations in selected populations (ICU admissions, survivors to admission, patients with complete data) that are artefacts of selection. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: collider is a structural bias concept, and no intervention acts on collider status; analytic and design choices that avoid conditioning are recorded under Selection mechanism BCSO:0258.

## 14. Non-biological realization
In a code-review dataset restricted to merged pull requests, merge status is caused by both code quality and author seniority, so within merged requests quality and seniority can appear negatively associated, the same structure as the textbook collider examples [S2, high] [authoring judgment]. Mapping kind: identity/reuse; collider structure is domain-neutral.

## 15. Mathematical representation
C is a collider on path A → C ← B. By d-separation, the path is blocked when C and its descendants are not conditioned on, and opened when C or a descendant is in the conditioning set; then A and B can be dependent given C even if marginally independent [S5, high].

## 16. Parameters and ranges
Not warranted: collider bias magnitude depends on the strengths of the specific arrows and the selection fraction, so no class-level value exists.

## 17. Computational realization
A `ColliderRole` assertion `{variable_ref, path_ref, conditioned_on}` computed from the declared DAG rather than entered by hand. RT05 runs d-separation on the analysis's conditioning set and refuses to label an estimate unbiased when the set includes a collider (or descendant) on a path between exposure and outcome. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0256. Collider bias bears on P006 EvidenceSufficient only through profile policy on bias assessment; the collider is not a predicate argument. [authoring judgment]

## 19. Executable check
`check_conditioning(dag, A, Y, S)` returns the set of paths opened by S. It refuses an adjustment or restriction set containing a collider or descendant of a collider on any A–Y path, and returns UNKNOWN when the DAG lacks the arrows needed to decide (A12).

## 20. Falsifier
If restricting haemorrhage analyses to survivors-to-admission produced the same exposure-outcome estimates as analyses of all injured patients across studies, the collider declaration for arrival status would be shown immaterial in that setting.

## 21. Competency questions
- Does the analysis condition on any common effect of the exposure and another cause of the outcome?
- Which paths does the conditioning set open?
- Is an observed association in this selected population an artefact of selection?

## 22. Axiom bindings
- A12 Uncertainty explicitness: when collider status cannot be decided from the DAG, it is UNKNOWN, not absent.
- A15 Association non-equivalence: an association induced by conditioning on a collider is not causal.
- A48 Causal role contextuality: collider status is relative to a path in a declared model.

## 23. Source register
- S1: Hernán MA, Hernández-Díaz S and Robins JM, 2004, A structural approach to selection bias, Epidemiology 15(5), 615 to 625.
- S2: Cole SR et al., 2010, Illustrating bias due to conditioning on a collider, International Journal of Epidemiology 39(2), 417 to 420.
- S3: Snyder CW, Weinberg JA, McGwin G et al., 2009, The relationship of blood product ratio to mortality: survival benefit or survival bias?, Journal of Trauma 66(2), 358 to 364 including published discussion, doi:10.1097/TA.0b013e318196c3ac, PMID 19204508. Verified 2026-12-18.
- S4: Banack HR and Kaufman JS, 2014, The obesity paradox: understanding the effect of obesity on mortality among individuals with cardiovascular disease, Preventive Medicine 62, 96 to 102, doi:10.1016/j.ypmed.2014.02.003. Verified 2026-12-18.
- S5: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, section 1.2.3, The d-Separation Criterion (p. 16). Verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C031 reparented this class to Role (BCSO:0173), borne by a causal variable relative to a declared model, which is what path-relative status needs: the path itself is still carried in the record's `path_ref`, since no release field holds it. The survival-bias exemplar mixes immortal-time bias and collider stratification, which are related but not identical. Relation wished: "conditioned on in" from a variable to an analysis.
Source check 2026-12-18: Snyder 2009 (S3) describes survival bias, not collider stratification; the collider reading is now marked authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
