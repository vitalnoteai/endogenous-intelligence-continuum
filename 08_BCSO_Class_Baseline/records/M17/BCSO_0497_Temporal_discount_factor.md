---
id: BCSO:0497
label: Temporal discount factor
module: M17
parent: BCSO:0305
constraints: A34, A38, A52
predicates: none
links:
  - BCSOR:108 BCSO:0231 | has horizon: the discount factor sets the effective horizon of valuation, about 1/(1 − gamma) steps in RL
  - BCSOR:079 BCSO:0242 | has unit: per step (gamma, dimensionless per step) or percent per year (economic discount rate)
  - BCSOR:025 BCSO:0713 | the discount factor contributes to value estimates by weighting future reinforcement
  - BCSOR:121 BCSO:0633 | modulated by: serotonergic signalling has been proposed to set the discount factor in the brain
---
# BCSO:0497 Temporal discount factor

## 1. Identity
ID BCSO:0497, label Temporal discount factor, module M17 Decision, Objective & Value Semantics, release parent BCSO:0305 Parameter, tier 2.
Release definition (RC-3.0 draft): "A parameter specifying how the present value of an outcome, cost or reward decreases with its delay, defining the effective horizon of valuation."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A parameter of a valuation model: fixed relative to the decisions it shapes. Parent Parameter BCSO:0305 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the valuation model, the functional form (exponential, hyperbolic), the value and unit, and whose valuation it represents. The 3.5 percent per year NICE rate, gamma 0.99 in a reinforcement-learning agent, and an individual's fitted hyperbolic k are instances.
- Decision horizon BCSO:0231: a fixed cut-off interval. Test: discounting weights the future smoothly; a horizon truncates it.
- Utility BCSO:0267: the value of an outcome. Test: the discount factor converts future utility to present utility.
- Risk tolerance BCSO:0272: attitude to uncertainty. Test: delay and risk are separate, though often confounded in elicitation.

## 4. Necessary conditions
- A valuation model over delayed outcomes, costs or rewards.
- A declared functional form and value.
- Monotone decrease of present value with delay (for a positive rate).

## 5. Required attributes
- `model_ref`, `form` (exponential, hyperbolic, quasi-hyperbolic), `value` with unit, `applies_to` (costs, health outcomes, rewards), `source` (normative guideline, fitted, designed), `population` or agent.

## 6. Connections
- is_a BCSO:0305 Parameter (release parent).
- has horizon (BCSOR:108) BCSO:0231 Decision horizon.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- contributes to (BCSOR:025) BCSO:0713 Value estimate.
- modulated by (BCSOR:121) BCSO:0633 Modulatory signal.
- Incoming: Economic evaluation BCSO:0488 is moderated by it.

## 7. Domain profile bindings
Not warranted: discount rates are parameters stated by guidelines and models, with no terminology code in any named profile.

## 8. Physiological exemplar
In reinforcement learning, the return is G_t = Σ_k γ^k r_{t+k+1}, with 0 ≤ γ ≤ 1 [S1, high]. Doya proposed that serotonin controls the discount factor (with dopamine signalling reward prediction error), a hypothesis with mixed experimental support [S2, moderate]. People often discount hyperbolically, valuing delayed rewards as V = A/(1 + kD), which produces preference reversals [S3, high]. Health-economic reference cases use 3.5 percent per year (NICE) or 3 percent (US) [S4, high] [S5, high].

## 9. Failure and pathophysiology
Steep discounting is associated with impulsive choice and substance use disorders [S3, moderate]. Reasoning failures: comparing values computed with different rates or forms; using an RL gamma tuned for training stability as if it represented patient time preference [authoring judgment].

## 10. Observables and measurement
Fitted from intertemporal choices (delay discounting tasks) or set by guideline [S3, high] [S4, high]. In RL, gamma is a design choice, not a measurement [S1, high].

## 11. Temporal behaviour
Treated as fixed within a decision; individual discounting varies with state (deprivation, stress) and age [S3, moderate].

## 12. Clinical reasoning use
Question: how much does the future count relative to now, for this decision and this person? It explains why patients may decline preventive treatment with distant benefits and sets how health economics values prevention. Ignoring it misjudges adherence to long-horizon treatment. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no intervention is established to change a person's discount factor therapeutically; neuromodulatory accounts remain mechanistic hypotheses without treatment evidence.

## 14. Non-biological realization
Gamma in reinforcement learning: raising it extends the effective planning horizon to about 1/(1 − γ) steps, trading short-term reward for long-horizon return [S1, high]. Mapping kind: functional; TM1 for RL agents [authoring judgment].

## 15. Mathematical representation
Exponential: PV = V · δ^t with δ = 1/(1 + r) per period, or continuous PV = V e^{−ρt}. Hyperbolic: PV = V/(1 + kD) [S3, high]. Effective horizon for γ: H_eff ≈ 1/(1 − γ) [S1, high]. Only exponential discounting is time-consistent.

## 16. Parameters and ranges
- NICE discount rate for costs and health effects | r_NICE | 3.5 | percent per year | [S4, high]
- US Second Panel discount rate | r_US | 3 | percent per year | [S5, high]
- RL discount factor range | gamma | 0 to 1 | dimensionless per step | [S1, high]
- hyperbolic discount parameter | k_hyp | individual-specific, fitted | per unit delay | [S3, high]

## 17. Computational realization
A declared `discount` parameter on every valuation model, with form, value, unit and source. RT04 (type and unit checker) refuses combining values discounted with different rates or forms; RT05 (semantic validator) refuses a long-horizon valuation with no declared discount; RT12 (provenance and replay) records the value used. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Temporal discount factor in its source basis; it shapes valuations upstream of predicates without being their argument.

## 19. Executable check
`check_discount(d)` refuses a discount with no form or unit, refuses gamma outside 0 to 1, and refuses comparing present values computed with different discount specifications.

## 20. Falsifier
If an agent's or person's intertemporal choices were unchanged across delays at which the declared discount factor predicts a reversal, the parameter would not describe their valuation.

## 21. Competency questions
- How fast does value fall with delay, and in what form?
- Whose time preference does the factor represent: a guideline, a person or a designer?
- What effective horizon does it imply?

## 22. Axiom bindings
- A34 Semantic determinacy: form, value and unit are needed for computation.
- A38 Goal plurality: present and future outcomes are traded by the factor.
- A52 Value plurality: the discount rate is a value judgment, contested for health outcomes.

## 23. Source register
- S1: Sutton RS and Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press; chapter 3.
- S2: Doya K, 2002, Metalearning and neuromodulation, Neural Networks 15(4 to 6):495 to 506.
- S3: Frederick S, Loewenstein G and O'Donoghue T, 2002, Time discounting and time preference: a critical review, Journal of Economic Literature 40(2):351 to 401.
- S4: National Institute for Health and Care Excellence, 2022, NICE health technology evaluations: the manual, process and methods guide PMG36.
- S5: Sanders GD, Neumann PJ, Basu A et al., 2016, Recommendations for conduct, methodological practices, and reporting of cost-effectiveness analyses: Second Panel on Cost-Effectiveness in Health and Medicine, JAMA 316(10):1093 to 1103.

## 24. Known gaps and limitations
Release finding: the definition says "a parameter", while hyperbolic discounting needs a functional form plus a parameter, so the class covers both only if form is an attribute. The why_needed note cites serotonergic control of patience (Doya); that is a hypothesis, graded moderate. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
