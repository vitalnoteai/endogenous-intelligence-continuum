---
id: BCSO:0713
label: Value estimate
module: M23
parent: BCSO:0017
constraints: A12, A39, A51
predicates: none
links:
  - BCSOR:011 BCSO:0030 | estimated by: the value is produced by an estimator (a critic network, striatal and orbitofrontal circuits) from experience
  - BCSOR:032 BCSO:0104 | a value estimate carries uncertainty from limited experience, function approximation and nonstationarity
  - BCSOR:025 BCSO:0274 | value estimates contribute to the choices made by a decision policy (greedy, softmax, exploration bonus)
  - BCSOR:108 BCSO:0497 | the estimate is defined over a horizon set by the temporal discount factor
  - BCSOR:064 BCSO:0267 | maps to: in decision analysis, the expected utility of a strategy is the declared counterpart of a learned value estimate (heuristic)
---
# BCSO:0713 Value estimate

## 1. Identity
ID BCSO:0713, label Value estimate, module M23 Cognition & Learning, parent BCSO:0017 State variable. Tier 2, RC-3.0 draft addition.
Definition: "A learned estimate of expected cumulative future reinforcement associated with a state or state-action pair under a policy."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A latent quantity characterizing one aspect of a learner's state. Parent State variable fits: the state variable belongs to the learner (its internal estimate), not to the environment state it is about. [authoring judgment]

## 3. Scope and distinctions
An instance needs a learner, a state or state-action pair, a policy, a discount or horizon, a learned number, and a time. Orbitofrontal neurons whose firing scales with the subjective value of the juice offer a monkey will choose [S1, high]; striatal neurons encoding the value of specific actions [S2, high]; a critic network's V(s) in an actor-critic agent [S3, high] are instances.
- Utility BCSO:0267: a declared preference representation for a decision context; a value estimate is learned from reinforcement and may diverge from declared utility. Test: was it learned from experience (value estimate) or stated (utility)?
- Reinforcement signal BCSO:0705: the immediate scalar outcome; value is expected cumulative future reinforcement.
- Expected response BCSO:0147: a predicted clinical response to an intervention, not cumulative reinforcement.
- Prognosis BCSO:0128: a forecast of outcome, without the policy-relative, reinforcement-weighted sum.

## 4. Necessary conditions
- Learned from experience (or simulation). A declared number is utility.
- Defined relative to a policy and a horizon or discount. Value without a policy is undefined.
- Expected cumulative reinforcement, not a single outcome.

## 5. Required attributes
- `learner_ref`, `state` or `state_action`, `policy_ref`, `γ` or horizon, `value`, `uncertainty` (A12), `time`.
- `estimator` (tabular, function approximator, neural circuit) and its validity domain (A39), `objective_ref` (A51).

## 6. Connections
- is_a BCSO:0017 State variable.
- estimated by (BCSOR:011) BCSO:0030 Estimator.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- contributes to (BCSOR:025) BCSO:0274 Decision policy.
- has horizon (BCSOR:108) BCSO:0497 Temporal discount factor.
- maps to (BCSOR:064) BCSO:0267 Utility.
- Incoming: Reward prediction error BCSO:0708 (derived from, feeds back to); Motivational state BCSO:0699 (modulates).

## 7. Domain profile bindings
Not warranted: a value estimate is an internal learned quantity with no clinical, laboratory or device terminology code.

## 8. Physiological exemplar
Neurons in monkey orbitofrontal cortex encoded the value of offered and chosen goods in a common currency that predicted choice between juices [S1, high]. Striatal neurons encoded action-specific reward values that tracked changing reward probabilities [S2, high]. Patients with ventromedial prefrontal damage chose options with high immediate reward and larger future losses on a gambling task, consistent with impaired use of future value [S4, high].

## 9. Failure and pathophysiology
Overestimation: maximizing over noisy estimates biases value upward (the problem double Q-learning corrects) [S5, high]. Stale values after the environment changes (value estimates learned before a change persist until relearned) [S3, high]. Myopic values from excessive discounting [S3, high]. Ventromedial prefrontal damage impairs value-based choice [S4, high]. Reasoning failure: treating a learned value as a declared utility, or a value learned under one policy as valid under another [authoring judgment].

## 10. Observables and measurement
Inferred by fitting reinforcement-learning models to choices; neural correlates in orbitofrontal, ventromedial prefrontal and striatal activity [S1, high] [S2, high]; in machines, the critic's output with ensemble or bootstrapped uncertainty. Never directly observed (A03 applies through the parent). [authoring judgment]

## 11. Temporal behaviour
Values change with each update, at a learning rate; after a change in reward contingencies they converge to new values over trials [S3, high]. Values can be revalued instantly by planning but only gradually by model-free learning [authoring judgment].

## 12. Clinical reasoning use
Question: what long-run benefit does this action promise under the policy we are following, and how sure are we? The same structure appears in decision analysis, where treatment thresholds come from expected utilities [S6, high]. Ignoring the distinction between learned and declared value lets a habitual sense of "what works" substitute for an explicit comparison of benefit and harm. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no intervention targets value estimates as a class; drug effects on learning act on the prediction-error signal and are recorded under Reward prediction error BCSO:0708.

## 14. Non-biological realization
V(s) and Q(s, a) functions, critic networks, value networks used to evaluate positions in tree search [S3, high] [S7, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
V^π(s) = E_π[Σ_{k≥0} γ^k·r_{t+k+1} ∣ s_t = s]; Q^π(s, a) = E_π[Σ_{k≥0} γ^k·r_{t+k+1} ∣ s_t = s, a_t = a] [S3, high]. Bellman equation: V^π(s) = Σ_a π(a∣s)·Σ_{s′,r} p(s′, r∣s, a)·[r + γ·V^π(s′)] [S8, high] [S3, high]. Q-learning update: Q(s, a) ← Q(s, a) + α·[r + γ·max_a′ Q(s′, a′) − Q(s, a)], convergent under standard step-size conditions [S9, high]. Double Q-learning uses separate estimators for selection and evaluation to reduce overestimation [S5, high].

## 16. Parameters and ranges
- discount factor | γ | 0 to 1 | dimensionless | [S3, high]
- learning rate for value updates | α_V | form: 0 to 1; convergence needs Σα = ∞ and Σα² finite | dimensionless | [S9, high]
- effective horizon implied by discount | H_eff | form: about 1 / (1 − γ) | steps | [S3, high]

## 17. Computational realization
A `ValueEstimate` record: learner, state or state-action, policy, γ, value, uncertainty, estimator version, time. RT08 (planner) reads values to rank options; RT05 (semantic validator) refuses to treat a learned value as a declared utility or objective (A51) and refuses a value used under a policy different from the one it was learned under without a declared correction; RT11 (monitor) tracks prediction errors to detect stale values. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P007 ActionAdmissible must hold regardless of an action's estimated value; value ranks only admissible actions.

## 19. Executable check
Given an instance, verify learner, state, policy, γ in [0, 1], value, uncertainty and time. It refuses a value with no policy reference, refuses one with no uncertainty, and refuses to rank an inadmissible action above admissible ones on value.

## 20. Falsifier
If choices and neural activity were unrelated to experienced reinforcement histories, or did not change when reward contingencies changed, there would be no learned value estimate in that system [S1, high] [S2, high].

## 21. Competency questions
- What is the estimated long-run value of this state or action under the current policy, and how uncertain is it?
- Is the estimate stale relative to a recent change in the environment?
- Is a learned value being treated as if it were a declared utility?

## 22. Axiom bindings
- A12 Uncertainty explicitness: value estimates carry uncertainty that must be represented.
- A39 Model-error allowance: function approximation and limited experience bias estimates.
- A51 Decision objective explicitness: value is defined relative to a declared reinforcement objective.

## 23. Source register
- S1: Padoa-Schioppa C and Assad JA, 2006, Neurons in the orbitofrontal cortex encode economic value, Nature 441(7090):223 to 226.
- S2: Samejima K, Ueda Y, Doya K and Kimura M, 2005, Representation of action-specific reward values in the striatum, Science 310(5752):1337 to 1340.
- S3: Sutton RS and Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press; chapters 3 and 6, page to confirm.
- S4: Bechara A, Damasio AR, Damasio H and Anderson SW, 1994, Insensitivity to future consequences following damage to human prefrontal cortex, Cognition 50(1-3):7 to 15.
- S5: van Hasselt H, Guez A and Silver D, 2016, Deep reinforcement learning with double Q-learning, Proceedings of the AAAI Conference on Artificial Intelligence 30(1).
- S6: Pauker SG and Kassirer JP, 1980, The threshold approach to clinical decision making, New England Journal of Medicine 302(20):1109 to 1117.
- S7: Silver D et al., 2016, Mastering the game of Go with deep neural networks and tree search, Nature 529(7587):484 to 489.
- S8: Bellman R, 1957, Dynamic Programming, Princeton University Press; page to confirm.
- S9: Watkins CJCH and Dayan P, 1992, Q-learning, Machine Learning 8(3-4):279 to 292.

## 24. Known gaps and limitations
- Release finding: the parent State variable is defined "for a declared analysis"; a value estimate is the learner's own internal variable rather than an analyst's, which the parent accommodates only if the learner counts as the declaring analysis.
- Wanted relation: "learned from / learned by" linking a learned quantity to the experience that produced it; BCSOR:011 estimated by was used.
- Why_needed says value is the basis of "motivational salience"; that is incentive salience, a motivational sense (see field 24 of Salience BCSO:0709).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
