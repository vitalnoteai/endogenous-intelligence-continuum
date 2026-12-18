---
id: BCSO:0257
label: Effect modifier
module: M16
parent: BCSO:0173
constraints: A48, A49, A50
predicates: none
links:
  - BCSOR:084 BCSO:0117 | the effect-modifier role is declared relative to a causal model, an estimand and an effect measure scale
  - BCSOR:094 BCSO:0276 | effect modification is asserted at a declared scale (individual, subgroup or population), since heterogeneity at one level need not appear at another
  - BCSOR:110 BCSO:0251 | role of: the effect-modifier role is borne by a causal variable, which stays the bearer type
---
# BCSO:0257 Effect modifier

## 1. Identity
ID BCSO:0257, label Effect modifier, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent BCSO:0173 Role.
RC-3.0 definition: "A variable across whose values the magnitude or direction of a causal effect differs under a declared estimand."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role. Effect modification is held relative to an effect, an estimand and an effect measure: a variable can modify the risk difference and not the risk ratio [S1, high]. RC-3.0 parents it to Role BCSO:0173, asserted relative to a causal model and estimand (A48), with Causal variable BCSO:0251 as the bearer type.

## 3. Scope and distinctions
An instance is a variable whose levels define subgroups with different causal effects. In CRASH-2, time from injury to tranexamic acid was associated with different effects on death due to bleeding: lower risk when given within 1 hour or 1 to 3 hours, higher risk after 3 hours [S2, moderate].
- Confounder BCSO:0254: biases an estimate; an effect modifier changes the true effect across strata and need not cause the exposure.
- Mediator BCSO:0255: on the pathway; an effect modifier need not be.
- Interaction: joint intervention on two exposures; effect modification does not require that the modifier be manipulable [S3, high].
- Boundary condition BCSO:0213: a validity limit of a model; a modifier with a sign change is often what makes a boundary condition.
- Moderated by (BCSOR:027) is the relation from an effect to its modifier; this class is the variable.

## 4. Necessary conditions
- A declared causal effect and estimand (A49).
- A declared effect measure scale (difference, ratio, hazard ratio).
- The effect differs across levels of the variable on that scale. Remove the difference and the role ends for that estimand.

## 5. Required attributes
- `variable_ref`, `effect_ref` (BCSO:0261), `effect_measure`, `levels[]` or continuous form, `stratum_effects[]` with uncertainty, `prespecified: true|false`, `scale` (A53).

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent): the effect-modifier role is asserted relative to a declared causal model, not held as a type of the variable.
- role of (BCSOR:110) BCSO:0251 Causal variable: the variable that bears the role in that model.
- has causal role (BCSOR:084) BCSO:0117 Causal model: role relative to model, estimand and effect measure.
- valid at scale (BCSOR:094) BCSO:0276 Scale: subgroup-level heterogeneity is not individual-level heterogeneity.
- Incoming: Causal effect BCSO:0261 is moderated by it; Transportability assumption BCSO:0264 conditions on it.

## 7. Domain profile bindings
Not warranted: effect modification is a relation between a variable and a specific effect estimand, and no external terminology codes variables as modifiers.

## 8. Physiological exemplar
Time to tranexamic acid modifies its effect on bleeding death plausibly because early trauma coagulopathy is dominated by hyperfibrinolysis that later gives way to fibrinolytic shutdown, so antifibrinolysis helps early and may not help, or may harm, late [S2, moderate]. Beta-blockade modifies the heart-rate response to blood loss, which is why heart rate is a poor severity sign in beta-blocked patients [S4, high].

## 9. Failure and pathophysiology
Effect-modification reasoning fails by over-reading post hoc subgroups (most apparent subgroup effects do not replicate), by declaring modification on one scale and applying it on another, and by assuming a population-average effect applies to a subgroup whose modifier distribution differs [S1, high] [S5, moderate]. A uniform average effect can hide benefit in one subgroup and harm in another. [authoring judgment]

## 10. Observables and measurement
Modifiers are observed as baseline covariates with procedure and time; stratum-specific effects and an interaction test or heterogeneity estimate with uncertainty are the evidence of modification [S1, high]. Time from injury to treatment, in minutes, is the key modifier observable for haemorrhage antifibrinolytics [S2, moderate].

## 11. Temporal behaviour
Some modifiers are fixed (sex, genotype), some time-varying (time since injury, coagulopathy phase); for time-varying modifiers the effect itself changes over the course of an episode [S2, moderate].

## 12. Clinical reasoning use
Question: does the average effect apply to this patient, given their characteristics? Ignoring the class leads to giving tranexamic acid late on the strength of an average effect that was concentrated in early treatment. [authoring judgment]

## 13. Intervention and pharmacological evidence
Guidance for tranexamic acid in bleeding trauma patients emphasizes early administration, within 3 hours of injury, reflecting effect modification by time [Evidence: guideline] [S6, moderate]. The timing analysis that motivated this was exploratory within a randomized trial [Evidence: RCT] [S2, moderate].

## 14. Non-biological realization
In an online experiment, a new interface helps new users and slightly harms expert users, so user tenure modifies the treatment effect; checking treatment effects by segment is a recommended trustworthiness check [S7, moderate]. Mapping kind: identity/reuse.

## 15. Mathematical representation
V modifies the effect of A on Y on the difference scale if E[Y^{a} − Y^{a′} | V = v] varies with v; on the ratio scale if E[Y^{a} | V = v] / E[Y^{a′} | V = v] varies with v [S1, high]. The conditional average treatment effect τ(v) is the function to estimate. [S1, high]

## 16. Parameters and ranges
- CRASH-2 bleeding-death relative risk, treatment within 1 h | RR_≤1h | 0.68 (95% CI 0.57 to 0.82) | ratio | [S2, moderate]
- CRASH-2 bleeding-death relative risk, treatment 1 to 3 h | RR_1-3h | 0.79 (95% CI 0.64 to 0.97) | ratio | [S2, moderate]
- CRASH-2 bleeding-death relative risk, treatment after 3 h | RR_>3h | 1.44 (95% CI 1.12 to 1.84) | ratio | [S2, moderate]

## 17. Computational realization
An `EffectModifierRole` assertion `{variable_ref, effect_ref, effect_measure, stratum_effects[], prespecified}`. RT05 refuses to apply an effect estimate to a unit whose modifier value lies outside the strata in which the estimate holds, and tags post hoc modifiers as hypothesis-generating. RT08 uses modifiers to choose the stratum-specific effect for decision support rather than the average. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0257. Effect modifiers are the usual content of transport conditions, so they bear indirectly on P012 MappingEntitled when a causal claim is carried to a new profile; they are not a predicate argument. [authoring judgment]

## 19. Executable check
`apply_effect(estimate, unit)` refuses to return a stratum effect when the unit's modifier value is missing (returns UNKNOWN, A12 in spirit) or outside the studied range, and refuses to apply modification declared on the ratio scale as if it held on the difference scale.

## 20. Falsifier
If a preregistered replication found no difference in tranexamic acid effect across treatment-delay strata, the declaration of time-to-treatment as an effect modifier for that estimand would be weakened or refuted.

## 21. Competency questions
- Across which variables does this effect differ, and on which effect measure?
- Is the modification prespecified or post hoc?
- Does the patient in front of us lie in a stratum where the effect was estimated?

## 22. Axiom bindings
- A48 Causal role contextuality: modifier status is relative to an effect and estimand.
- A49 Estimand declaration: modification is defined only under a declared estimand and effect measure.
- A50 Transportability burden: differences in modifier distribution between populations are the main reason effects fail to transport, so transport assumptions must address them.

## 23. Source register
- S1: VanderWeele TJ, 2015, Explanation in Causal Inference: Methods for Mediation and Interaction, Oxford University Press, parts on interaction and effect modification; chapter/page not verified. Verified 2026-12-18.
- S2: CRASH-2 collaborators (Roberts I, Shakur H et al.), 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771), 1096 to 1101, doi:10.1016/S0140-6736(11)60278-X. Verified 2026-12-18.
- S3: VanderWeele TJ and Robins JM, 2007, Four types of effect modification: a classification based on directed acyclic graphs, Epidemiology 18(5), 561 to 568.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, chapter 3, Shock (page not verified). Verified 2026-12-18.
- S5: Sun X, Briel M, Walter SD and Guyatt GH, 2010, Is a subgroup effect believable? Updating criteria to evaluate the credibility of subgroup analyses, BMJ 340, c117.
- S6: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23, article 98 (recommendation number not verified). Verified 2026-12-18.
- S7: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press, chapter 3, Twyman's Law and Experimentation Trustworthiness, section Segment Differences (p. 52). Verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C031 reparented this class to Role (BCSO:0173), asserted relative to a causal model and estimand, so modifier status is no longer stated as an intrinsic type; RC-3.0 C110 widened the range of BCSOR:084 has causal role to "Causal role, causal variable, or causal model", so the link below still targets Causal model BCSO:0117 as the place the role is declared, but now by choice rather than for want of an admissible range. The CRASH-2 subgroup values are from an exploratory analysis and graded moderate. Relation wished: "modifies" from a variable to an effect (the inverse of BCSOR:027).
Source check 2026-12-18: S7 (Kohavi et al.) has no chapter on heterogeneous treatment effects; it is re-pointed to the Segment Differences section of chapter 3, and the claim it supports is softened from "standard practice" to a recommended check.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
