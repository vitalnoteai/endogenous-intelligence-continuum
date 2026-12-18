---
id: BCSO:0485
label: Target population
module: M16
parent: BCSO:0777
constraints: A45, A49, A50
predicates: none
links:
  - BCSOR:018 BCSO:0384 | constrained by: membership is fixed by declared eligibility criteria or a case definition
  - BCSOR:103 BCSO:0264 | subject of: transportability assumptions are statements about how the target differs from the study population
  - BCSOR:103 BCSO:0817 | subject of: the study whose conclusions are intended to apply to this population
  - BCSOR:103 BCSO:0376 | subject of: the prediction model whose intended deployment population this is
---
# BCSO:0485 Target population

## 1. Identity
ID BCSO:0485, label Target population, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent BCSO:0777 Population. Tier 2.
Definition (RC-3.0 additions): "An entity aggregate to which a study's or model's conclusions are intended to apply."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An entity aggregate defined by intended application. Parent Population (BCSO:0777) fits. [authoring judgment]

## 3. Scope and distinctions
Instances: adult trauma patients with, or at risk of, significant haemorrhage within 8 hours of injury (CRASH-2 eligibility) [S2, high]; the intended deployment population of a sepsis prediction model.
- Population BCSO:0777 (parent): any defined aggregate.
- Study sample: the units actually enrolled; the target is where conclusions are meant to apply. Differences between them are what transport must address [S1, high].
- Population at risk BCSO:0790: units that can experience an event; a target population is defined by the intended use of a conclusion.
- Subpopulation BCSO:0800: a part; effects may differ in subpopulations of the target.

## 4. Necessary conditions
- A defined aggregate (criteria for membership).
- A study or model whose conclusions are intended to apply to it.
Without a stated target, a conclusion's scope is undefined.

## 5. Required attributes
- `criteria` (inclusion, exclusion), `setting`, `time_period`, `characteristics` (distribution of effect modifiers), `study_or_model_ref`, `transport_assumptions_ref`.

## 6. Connections
- is_a BCSO:0777 Population (RC-3.0 parent).
- constrained by (BCSOR:018) BCSO:0384 Case definition.
- subject of (BCSOR:103) BCSO:0264 Transportability assumption, BCSO:0817 Study and BCSO:0376 Prediction model.
- Incoming: Estimand BCSO:0482 has it as its population attribute.

## 7. Domain profile bindings
Not warranted: target populations are defined per study by criteria, not by codes; criteria themselves may use codes.

## 8. Physiological exemplar
CRASH-2 enrolled adult trauma patients within 8 hours of injury with significant haemorrhage (systolic blood pressure below 90 mmHg or heart rate above 110 beats per minute, or both) or considered at risk of it [S2, high]. Applying its result to a patient 12 hours after injury, or to a population with very different case mix, is transport beyond the target. [authoring judgment]

## 9. Failure and pathophysiology
Failures: target left implicit, so a result is applied anywhere; study sample unrepresentative of the target in effect modifiers; a model deployed in a population different from its development data (dataset shift). [authoring judgment]

## 10. Observables and measurement
Distribution of characteristics in the target versus the study sample, especially effect modifiers. [authoring judgment]

## 11. Temporal behaviour
Defined for a time period; populations change (case mix, care practices), so a target can drift away from the study population. [authoring judgment]

## 12. Clinical reasoning use
Question: does this evidence apply to my patient or population? Ignoring the class leads to applying effects outside the population in which they were estimated [S1, high].

## 13. Intervention and pharmacological evidence
ICH E9(R1) makes population an explicit attribute of the estimand [Evidence: guideline] [S3, high].

## 14. Non-biological realization
The intended deployment distribution of a model (users, inputs, environments) against which validation data are compared. Mapping kind: identity; TM0. [authoring judgment]

## 15. Mathematical representation
Target T with covariate distribution P_T(X); study sample S with P_S(X). Transported average effect E_T[Y^1 − Y^0] = Σ_x E_S[Y^1 − Y^0 | X = x] P_T(x), valid under conditional exchangeability of effects across S and T given X and positivity [S1, high].

## 16. Parameters and ranges
- CRASH-2 maximum time from injury to enrolment | t_inj_max_CRASH2 | 8 | hours | [S2, high]
- CRASH-2 systolic blood pressure entry criterion | SBP_entry_CRASH2 | below 90 | mmHg | [S2, high]
- CRASH-2 heart rate entry criterion | HR_entry_CRASH2 | above 110 | beats per minute | [S2, high]

## 17. Computational realization
A `TargetPopulation` object referenced by estimands, models and transport claims. RT05 (semantic validator) refuses use of an estimate for a case outside the target criteria without a declared transport; RT03 resolves the domain profile's population; RT11 (monitor) checks drift between target and deployment data. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Use outside the target fails the scope condition of P006 EvidenceSufficient and, for models, P012 MappingEntitled where a translation is involved. [authoring judgment]

## 19. Executable check
`in_target(case, population)` refuses to apply an estimate to a case that fails the target criteria unless a transport claim with declared assumptions exists, and refuses a study or model with no declared target population.

## 20. Falsifier
If effects estimated in a study were identical across all populations regardless of effect-modifier distribution, declaring a target population would add nothing.

## 21. Competency questions
- To which population is this conclusion intended to apply?
- Does this patient or deployment setting fall inside it?

## 22. Axiom bindings
- A45 Reference contextuality: conclusions name the population they apply to.
- A49 Estimand declaration: target population is an estimand attribute.
- A50 Transportability burden: use outside the target needs declared transport assumptions.

## 23. Source register
- S1: Hernán MA and Robins JM, 2020, Causal Inference: What If, Chapman & Hall/CRC (open online edition).
- S2: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2), Lancet 376(9734):23 to 32.
- S3: ICH, 2019, E9(R1) Addendum on estimands and sensitivity analysis in clinical trials.

## 24. Known gaps and limitations
No relation reads "applies to" from a conclusion to a population; subject of (BCSOR:103) is used. BCSOR:087 transported to has range Domain profile, not Population, so a transport claim cannot target this class directly. Wished relation: "intended for / target of".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
