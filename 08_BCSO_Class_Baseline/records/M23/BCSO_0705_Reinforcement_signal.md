---
id: BCSO:0705
label: Reinforcement signal
module: M23
parent: BCSO:0034
constraints: A51, A52, A58
predicates: none
links:
  - BCSOR:014 BCSO:0678 | the evaluative signal is returned to the reinforcement learner, where it drives value and policy updates
  - BCSOR:101 BCSO:0708 | derivation of: reward prediction error is computed from the reinforcement signal minus the previously predicted value
  - BCSOR:121 BCSO:0699 | modulated by: the reinforcing value of the same outcome depends on current need (food is more rewarding when hungry)
  - BCSOR:098 BCSO:0288 | has hazard: the signal can be obtained without the outcome it was meant to track (drugs of abuse, reward hacking)
  - BCSOR:064 BCSO:0492 | maps to: an incentive structure imposed by an organization supplies reinforcement signals to the agents it governs (heuristic)
---
# BCSO:0705 Reinforcement signal

## 1. Identity
ID BCSO:0705, label Reinforcement signal, module M23 Cognition & Learning, parent BCSO:0034 Feedback. Tier 2, RC-3.0 draft addition.
Definition: "A scalar evaluative signal indicating the desirability of an outcome, used to drive reinforcement learning."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An information-bearing signal returned to a learner. Parent Feedback fits: it is information about the consequences of action, returned to a decision process and capable of modifying later action. [authoring judgment]

## 3. Scope and distinctions
An instance needs a learner, an outcome, a scalar value assigned to it, and a pathway by which the value reaches the learner's update. Sucrose delivered to a thirsty-but-hungry rat after a lever press is one [S1, high]; electrical stimulation of the medial forebrain bundle that rats will press thousands of times an hour to obtain is a signal with no natural outcome behind it [S2, high]; a reward model's score on a language model's answer during training from human feedback is a machine one [S3, high].
- Reward prediction error BCSO:0708: the difference between received and predicted reinforcement; the reinforcement signal is the received term. Test: does the value change when the outcome becomes predictable? If not, it is the reinforcement signal.
- Utility BCSO:0267: a declared representation of preference used in decision analysis; the reinforcement signal is what the learner actually receives, which may diverge from declared utility.
- Feedback BCSO:0034 in control: usually vector-valued state information; reinforcement is scalar and evaluative, not instructive (it says how good, not what to do).
- Error-driven learning BCSO:0686: needs a target for each instance; reinforcement needs only a scalar evaluation.

## 4. Necessary conditions
- A scalar evaluation. A vector target or correct label makes it supervised feedback.
- Linkage to an outcome of the learner's behaviour. A signal unrelated to any action cannot reinforce.
- Use by a learning process. A score computed and never used is an evaluation, not reinforcement.

## 5. Required attributes
- `learner_ref`, `outcome_ref`, `value` (scalar, sign, units or scale), `time`.
- `source` (primary reinforcer, secondary reinforcer, reward model, imposed incentive), `objective_ref` it is meant to track (A51).
- `state_dependence` (need or context modulating value), `tamper_status` (A58).

## 6. Connections
- is_a BCSO:0034 Feedback.
- feeds back to (BCSOR:014) BCSO:0678 Reinforcement learning.
- derivation of (BCSOR:101) BCSO:0708 Reward prediction error.
- modulated by (BCSOR:121) BCSO:0699 Motivational state.
- has hazard (BCSOR:098) BCSO:0288 Hazard: hijacking and reward hacking.
- maps to (BCSOR:064) BCSO:0492 Incentive structure.

## 7. Domain profile bindings
Not warranted: a reinforcement signal is a learning-theoretic construct with no clinical, laboratory or device terminology code.

## 8. Physiological exemplar
Rats pressed a lever to deliver electrical stimulation to septal and medial forebrain bundle sites at high rates, showing that a reinforcing signal can be produced directly in the brain without a natural outcome [S2, high]. The pleasure of a sensory stimulus such as a sweet taste depends on internal state: it falls after a glucose load (alliesthesia), so the same outcome carries a different reinforcement value [S4, moderate]. Dopamine neurons respond to received reward in proportion to its unpredicted part, so the received reinforcement and its prediction must be represented separately [S5, high].

## 9. Failure and pathophysiology
Hijacking: drugs of abuse and direct stimulation produce reinforcement without the adaptive outcome; dopamine agonists in Parkinson disease are associated with impulse-control disorders such as pathological gambling (about 17% of patients on agonists versus about 7% not on them in one large cross-sectional study) [S6, moderate]. Reward hacking: an artificial learner maximizes a mis-specified reward in a way its designers did not intend [S7, high]. Sparse or delayed reinforcement slows learning [S1, high]. Reasoning failure: assuming that what is reinforced is what was intended.

## 10. Observables and measurement
In animals: response rate under schedules of reinforcement, progressive-ratio breakpoints, self-stimulation rates [S2, high]. In humans: rated pleasantness, choice behaviour, physiological responses. In machines: logged reward per step and per episode and its correlation with the declared objective on audited samples. [authoring judgment]

## 11. Temporal behaviour
A reinforcement signal is event-locked to an outcome; its effect on learning falls with delay between action and reinforcement, which is why delayed rewards need eligibility traces or value bootstrapping [S1, high]. Its value can change within hours as need changes [S4, moderate].

## 12. Clinical reasoning use
Question: what is actually reinforcing this behaviour, and is it what was intended? It informs contingency management for substance use, the recognition of drug-induced impulse-control disorders, and the design of clinician incentives and performance metrics, which reinforce what they measure rather than what was meant. Ignoring it attributes behaviour to character instead of to its reinforcement contingencies. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Contingency management, which delivers vouchers or prizes contingent on verified abstinence, reduced substance use in a meta-analysis of controlled trials (mean effect size about 0.4) [Evidence: RCT] [S8, moderate].
- Dopamine agonist use is associated with impulse-control disorders in Parkinson disease [Evidence: observational] [S6, moderate].

## 14. Non-biological realization
The reward function in reinforcement learning [S1, high]; a learned reward (preference) model trained on human comparisons [S3, high]; reward shaping, which adds potential-based terms that do not change the optimal policy [S9, high]; key performance indicators tied to pay. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
r_t = R(s_t, a_t, s_{t+1}) ∈ ℝ; return G_t = Σ_k γ^k·r_{t+k+1} [S1, high]. State-dependent value: r_t = w(n_t)·R(o_t) (see Motivational state BCSO:0699). Potential-based shaping: r′ = r + γ·Φ(s′) − Φ(s) preserves optimal policies [S9, high]. Learned reward model: r_φ(x, y) fitted so that P(y_w ≻ y_l) = σ(r_φ(x, y_w) − r_φ(x, y_l)) [S3, high].

## 16. Parameters and ranges
- prevalence of impulse-control disorder with dopamine agonist use in Parkinson disease | p_ICD_agonist | about 17 | % | [S6, moderate]
- prevalence of impulse-control disorder without dopamine agonist use in Parkinson disease | p_ICD_no_agonist | about 7 | % | [S6, moderate]
- pooled effect size of contingency management on substance use | d_CM | about 0.4 | Cohen's d | [S8, moderate]
- discount factor for return | γ | 0 to 1 | dimensionless | [S1, high]

## 17. Computational realization
A `ReinforcementSignal` event: learner, outcome, value, time, source and the declared objective it is meant to track. RT11 (monitor) audits divergence between reinforcement and the declared objective on sampled cases (reward hacking detection); RT09 (assurance kernel) refuses to let a learner modify its own reward source (A58); RT05 (semantic validator) keeps reinforcement signals separate from declared utilities (A52). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P018 MechanismMatched asks whether an intervention acts on the diagnosed mechanism; for behavioural interventions on reinforcement-driven behaviour (contingency management) the mechanism is the reinforcement contingency.

## 19. Executable check
Given an instance, verify learner, outcome, scalar value, time and source, and that a declared objective is named. It refuses a signal with no outcome reference, refuses a vector or label-valued "reinforcement" (that is supervised feedback), and refuses a signal whose source is writable by the learner it trains.

## 20. Falsifier
If behaviour followed by the signal were no more likely to recur than behaviour not followed by it, the signal would not be reinforcing for that learner [S1, high]; if the reinforcing value of food did not change with satiety, the state dependence in field 8 would be wrong [S4, moderate].

## 21. Competency questions
- What signal is reinforcing this behaviour, and does it track the intended objective?
- Could the signal be obtained without the intended outcome (drug, reward hacking, gamed metric)?
- How does current need change the value of this outcome?

## 22. Axiom bindings
- A51 Decision objective explicitness: the objective the signal is meant to track must be declared so divergence can be checked.
- A52 Value plurality: the reinforcement signal is one value source and must not be equated with declared utility or with others' values.
- A58 Adversarial distinction: a learner or adversary tampering with the signal is an adversarial case, not ordinary noise.

## 23. Source register
- S1: Sutton RS and Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press; chapters 1, 3 and 12, page to confirm.
- S2: Olds J and Milner P, 1954, Positive reinforcement produced by electrical stimulation of septal area and other regions of rat brain, Journal of Comparative and Physiological Psychology 47(6):419 to 427.
- S3: Christiano PF et al., 2017, Deep reinforcement learning from human preferences, Advances in Neural Information Processing Systems 30.
- S4: Cabanac M, 1971, Physiological role of pleasure, Science 173(4002):1103 to 1107.
- S5: Schultz W, Dayan P and Montague PR, 1997, A neural substrate of prediction and reward, Science 275(5306):1593 to 1599.
- S6: Weintraub D et al., 2010, Impulse control disorders in Parkinson disease: a cross-sectional study of 3090 patients, Archives of Neurology 67(5):589 to 595.
- S7: Amodei D et al., 2016, Concrete problems in AI safety, arXiv:1606.06565.
- S8: Prendergast M, Podus D, Finney J, Greenwell L and Roll J, 2006, Contingency management for treatment of substance use disorders: a meta-analysis, Addiction 101(11):1546 to 1560.
- S9: Ng AY, Harada D and Russell S, 1999, Policy invariance under reward transformations: theory and application to reward shaping, Proceedings of the 16th International Conference on Machine Learning, pages 278 to 287.

## 24. Known gaps and limitations
- Release finding: the parent Feedback is defined as "information about system response returned to a controller"; a reinforcement signal is often generated outside the system by another agent (incentives, reward models), which fits Feedback only if the "system" is the learner-environment loop.
- Wanted relation: "tracks / tracked by" (a signal meant to track an objective) to express the gap that reward hacking exploits; BCSOR:098 has hazard was used.
- The ICD prevalences and the contingency-management effect size are from memory of the cited papers and graded moderate; check before any numeric test uses them.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
