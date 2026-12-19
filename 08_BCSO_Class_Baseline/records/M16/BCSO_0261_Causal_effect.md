---
id: BCSO:0261
label: Causal effect
module: M16
parent: Information content entity
constraints: A14, A15, A49, A53
predicates: none
links:
  - BCSOR:001 BCSO:0260 | has part: a causal effect is a contrast built from two or more counterfactual outcomes
  - BCSOR:027 BCSO:0257 | the effect's magnitude or direction may differ across levels of declared effect modifiers
  - BCSOR:026 BCSO:0255 | the effect may be decomposed into paths through declared mediators
  - BCSOR:094 BCSO:0276 | an effect is defined at a declared scale (unit, subgroup, population)
  - BCSOR:018 BCSO:0117 | an effect is defined only within a declared causal model or framework
---
# BCSO:0261 Causal effect

## 1. Identity
ID BCSO:0261, label Causal effect, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A contrast between counterfactual outcomes under specified exposures or interventions for a declared population, unit, time, and estimand."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: the estimand, the true but generally unknown quantity a study aims at. It is not the estimate (BCSO:0262) and not an association. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is, for example, the 28-day risk difference in death due to bleeding in adult trauma patients with significant haemorrhage, had all received tranexamic acid within 8 hours versus placebo.
- Causal effect estimate BCSO:0262: a data-based number with uncertainty aimed at this quantity.
- Association: a contrast of observed outcomes between groups that received different exposures; equal to the effect only under identification assumptions (A15).
- Counterfactual outcome BCSO:0260: one term of the contrast.
- Expected response BCSO:0147: the predicted change for a planned intervention in one patient, which draws on an effect but adds mechanism and implementation.
- Individual versus average effect: an average effect can coexist with heterogeneous individual effects.

## 4. Necessary conditions
- Two or more specified exposure levels.
- A declared outcome and horizon.
- A declared population or unit and a contrast measure (difference, ratio).
- A declared framework (A14). Remove any and the effect is undefined.

## 5. Required attributes
- `exposure_levels[]`, `outcome_ref`, `horizon`, `population_or_unit`, `contrast_measure`, `estimand_type` (ATE, ATT, CATE, intention-to-treat, per-protocol, natural direct, natural indirect), `intercurrent_event_strategy`, `scale` (A53), `model_ref`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0260 Counterfactual outcome: the terms of the contrast.
- moderated by (BCSOR:027) BCSO:0257 Effect modifier: time to treatment for tranexamic acid.
- mediated by (BCSOR:026) BCSO:0255 Mediator: reduced fibrinolysis and blood loss.
- valid at scale (BCSOR:094) BCSO:0276 Scale: a population average effect is not an individual effect.
- constrained by (BCSOR:018) BCSO:0117 Causal model: the framework.
- Incoming: Causal effect estimate BCSO:0262 has it as estimand.

## 7. Domain profile bindings
Not warranted: a causal effect is a model-relative estimand, and estimand frameworks (for example ICH E9(R1)) describe attributes rather than codes for individual effects.

## 8. Physiological exemplar
The CRASH-2 primary estimand was the intention-to-treat effect of allocation to tranexamic acid versus placebo on all-cause in-hospital death within 4 weeks in adult trauma patients with, or at risk of, significant bleeding within 8 hours of injury [S2, high]. A mechanistic effect in the haemorrhage model, the change in oxygen delivery per unit of transfused red cells at fixed cardiac output, is a different estimand at a different scale [authoring judgment].

## 9. Failure and pathophysiology
Reasoning fails when an effect is stated without population, horizon or contrast ("tranexamic acid reduces mortality"), when intention-to-treat and per-protocol effects are mixed, and when a population effect is read as each patient's effect [S1, high] [S3, high].

## 10. Observables and measurement
Not warranted: a causal effect is a contrast of potential outcomes and cannot be observed directly; its observable counterpart is the estimate recorded under Causal effect estimate BCSO:0262.

## 11. Temporal behaviour
An effect is defined at a horizon and can change sign over time: an early survival benefit can be diluted or reversed by later competing events. Effects of time-varying strategies are defined over the whole strategy [S1, high].

## 12. Clinical reasoning use
Question: exactly what difference does this option make, for whom, by when, on what scale? Ignoring the class leads to effect claims that cannot be compared or applied because their estimands differ. [authoring judgment]

## 13. Intervention and pharmacological evidence
The estimand framework for clinical trials requires the population, treatment condition, variable, handling of intercurrent events and population-level summary to be stated for every effect [Evidence: guideline] [S3, high].

## 14. Non-biological realization
The average treatment effect of a new caching policy on 95th-percentile request latency over one week, across all production servers [S4, moderate]. Mapping kind: identity/reuse; the causal-effect construct is domain-neutral.

## 15. Mathematical representation
Average causal effect on the difference scale: ACE = E[Y^{a}] − E[Y^{a′}]; on the ratio scale: E[Y^{a}] / E[Y^{a′}]; conditional effect τ(v) = E[Y^{a} − Y^{a′} | V = v]; in SCM terms E[Y | do(A = a)] − E[Y | do(A = a′)] [S1, high] [S5, high].

## 16. Parameters and ranges
Not warranted: the class has no numeric parameter; values belong to particular effects and their estimates under Causal effect estimate BCSO:0262.

## 17. Computational realization
A `CausalEffect` (estimand) object `{exposure_levels[], outcome_ref, horizon, population, contrast_measure, estimand_type, intercurrent_event_strategy, scale, model_ref}`. RT05 refuses an estimate that does not point to a fully specified estimand, and refuses comparisons of estimates whose estimands differ in population, horizon or contrast. RT08 uses the estimand to check that a decision applies the effect to a matching population and horizon. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0261. P018 MechanismMatched requires that an intervention's rationale be linked to a maintained relation with sufficient evidence; a declared causal effect is the natural content of that relation, so it is an indirect input. [authoring judgment]

## 19. Executable check
`validate_estimand(e)` refuses an effect with fewer than two exposure levels, no outcome horizon, no population or unit, no contrast measure or no intercurrent-event strategy where the profile requires one; refuses to equate an individual and an average effect.

## 20. Falsifier
If decisions and comparisons across studies proved equally reliable when effects were stated without population, horizon and contrast, the requirement to declare all estimand attributes would be shown unnecessary.

## 21. Competency questions
- What population, exposure contrast, outcome, horizon and contrast measure define this effect?
- Is it an average, conditional or individual effect, and at what scale?
- Through which mediators does it act, and which variables modify it?

## 22. Axiom bindings
- A14 Causal-claim burden: an effect is defined within a declared model or framework.
- A15 Association non-equivalence: an observed association is not the effect without identification.
- A49 Estimand declaration: the effect is the estimand and must be fully specified.
- A53 Scale binding: population and individual scales must be distinguished.

## 23. Source register
- S1: Hernán MA and Robins JM, 2020, Causal Inference: What If, Boca Raton: Chapman and Hall/CRC (citation form recommended by the authors; book available online), chapters 1, 4 and 17; page not verified. Verified 2026-12-18.
- S2: CRASH-2 trial collaborators (Shakur H, Roberts I et al.), 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734), 23 to 32, doi:10.1016/S0140-6736(10)60835-5. Verified 2026-12-18.
- S3: International Council for Harmonisation, 2019, E9(R1) addendum on estimands and sensitivity analysis in clinical trials to the guideline on statistical principles for clinical trials, Step 4 (section numbering not verified). Verified 2026-12-18.
- S4: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press; chapter/page not verified. Verified 2026-12-18.
- S5: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, chapter 3 (starts p. 65). Verified 2026-12-18.

## 24. Known gaps and limitations
BCSOR:001 has part is used for "contrast of" counterfactual outcomes; a dedicated "contrasts" relation would be more exact. The release definition does not mention intercurrent events, which ICH E9(R1) treats as a required estimand attribute; profiles should add it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
