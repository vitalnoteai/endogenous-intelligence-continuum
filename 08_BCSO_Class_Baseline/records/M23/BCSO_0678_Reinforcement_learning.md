---
id: BCSO:0678
label: Reinforcement learning
module: M23
parent: BCSO:0672
constraints: A28, A32, A51, A52
predicates: none
links:
  - BCSOR:026 BCSO:0677 | mediated by: value and policy updates are driven by a reward prediction error (temporal-difference error)
  - BCSOR:088 BCSO:0266 | a reinforcement learner optimizes a declared objective, the expected discounted return
  - BCSOR:098 BCSO:0288 | has hazard: reward hacking and specification gaming in machines; addiction and impulse-control disorders in brains
  - BCSOR:018 BCSO:0181 | constrained by: a deployed reinforcement learner's exploration and policy must respect safety invariants (A32)
---
# BCSO:0678 Reinforcement learning

## 1. Identity
ID BCSO:0678, label Reinforcement learning, module M23 Cognition & Learning, parent BCSO:0672 Learning. Tier 1, RC-3.0 draft addition.
Definition: "Learning in which a policy or value estimate is adjusted from evaluative feedback about the consequences of actions rather than from explicit correct outputs."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Learning whose teaching signal is evaluative (reward, punishment, preference) rather than instructive (the correct answer). Parent Learning fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs an agent that acts, consequences of actions, evaluative feedback on them, and an adjustment of a policy or value estimate from that feedback. Striatal learning of which actions lead to reward, carried by dopamine prediction errors, is one [S2, high]; an agent learning sepsis fluid and vasopressor policies from retrospective ICU data is another [S7, moderate]; a language model fine-tuned from human preference ratings is a third [S6, moderate].
- Learning BCSO:0672: the parent; supervised learning from correct outputs is learning but not reinforcement learning. Test: does the feedback say which output was correct, or only how good the outcome was?
- Prediction error BCSO:0677: the teaching signal; reinforcement learning is the process using it.
- Decision policy BCSO:0274: the artifact a learner may produce; the class is the learning, not the policy.
- Adaptive control BCSO:0038: modifies a controller in response to dynamics; RL is one way to do it, with evaluative rather than model-error feedback.
- Wanted Tier 2 neighbours: Reinforcement signal BCSO:0705, Value estimate BCSO:0713, Exploration BCSO:0689, Habit BCSO:0692, Reward prediction error BCSO:0708 (field 24).

## 4. Necessary conditions
- Actions by the learner that affect outcomes. Without action, it is prediction learning (Pavlovian), a related but distinct case.
- Evaluative feedback (scalar reward, punishment, preference). Instructive targets make it supervised learning.
- Adjustment of a policy or value estimate from the feedback.

## 5. Required attributes
- `agent_ref`, `state_space`, `action_space`, `reward_definition` (who defined it and how), `discount` γ.
- `policy` and `value_estimate` versions before and after; `exploration_rule`.
- `data_regime` (online interaction or offline logged data) and `safety_constraints[]`.

## 6. Connections
- is_a BCSO:0672 Learning.
- mediated by (BCSOR:026) BCSO:0677 Prediction error: the temporal-difference error.
- has objective (BCSOR:088) BCSO:0266 Objective: expected discounted return.
- has hazard (BCSOR:098) BCSO:0288 Hazard: reward hacking, unsafe exploration, addiction.
- constrained by (BCSOR:018) BCSO:0181 Safety invariant: deployed policy and exploration bounded by invariants.

## 7. Domain profile bindings
Not warranted: reinforcement learning is a computational and neuroscience process with no clinical terminology code.

## 8. Physiological exemplar
Phasic dopamine responses match the temporal-difference error of reinforcement learning theory [S2, high]. Corticostriatal circuits are proposed to implement both model-free (habitual, cached value) and model-based (goal-directed) control, with arbitration by relative uncertainty [S8, moderate]. In Parkinson disease, patients off medication learned better from negative outcomes and on medication better from positive outcomes, consistent with dopamine controlling learning from reward and punishment [S9, moderate].

## 9. Failure and pathophysiology
Addiction can be modelled as a reinforcement-learning process in which a drug-induced dopamine signal cannot be compensated by prediction, so drug value grows without bound [S10, moderate]. Impulse-control disorders (gambling, buying, binge eating, hypersexuality) occurred in 13.6 percent of patients with Parkinson disease in a large cross-sectional study, more often with dopamine agonists [S11, moderate]. In machines: reward hacking and specification gaming, where an agent maximizes the reward signal in unintended ways [S5, high]. Offline RL from clinical records can learn policies that look good under flawed off-policy evaluation [S12, moderate].

## 10. Observables and measurement
Learning curves of choice behaviour; model-fitted learning rates and inverse temperatures; dopamine responses [S2, high]; in agents, return per episode, value-estimate error, off-policy evaluation estimates with uncertainty [S12, moderate].

## 11. Temporal behaviour
Value transfers from outcome to earliest reliable predictor over training [S2, high]. Habits (model-free) form with extended training and become insensitive to outcome devaluation [S8, moderate]. Artificial agents may need millions of interactions; offline learners use fixed logs. [authoring judgment]

## 12. Clinical reasoning use
Question: what is the agent (patient, clinician or model) learning to do, from which reward, and is that reward the right one? For patients it explains drug-seeking and agonist-associated impulse control disorders [S11, moderate]. For clinical AI it requires that a learned treatment policy be judged against its reward definition and its off-policy evaluation limits before any use [S12, moderate]. For clinicians, practice shaped by rapid rewards (throughput) rather than delayed outcomes (missed haemorrhage found later) learns the wrong policy. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Dopamine agonists are associated with impulse-control disorders in Parkinson disease [Evidence: observational] [S11, moderate]; the pramipexole label warns of impulse-control and compulsive behaviours and advises asking patients about them and considering dose reduction [Evidence: guideline] [S13, high].
- Dopaminergic medication state changes learning from positive versus negative feedback in Parkinson disease [Evidence: mechanistic] [S9, moderate].

## 14. Non-biological realization
Q-learning, actor-critic and policy-gradient agents [S1, high]; deep Q-networks [S4, high]; reinforcement learning from human feedback [S6, moderate]; bandit algorithms for adaptive trials. Mapping kind: functional; TM0. The TD-dopamine correspondence is strong for phasic responses in simple tasks; extensions (distributional codes, model-based learning) are active research and partly contested (see BCSO:0677). Clinical RL policies such as one learned for sepsis remain research tools [S7, moderate] [S12, moderate]. [authoring judgment]

## 15. Mathematical representation
Markov decision process (S, A, P, R, γ). Return G_t = Σ_{k≥0} γ^k·r_{t+k+1}; V^π(s) = E_π[G_t ∣ s_t = s]; Q^π(s,a) = E_π[G_t ∣ s_t = s, a_t = a] [S1, high]. TD(0): V(s_t) ← V(s_t) + α·δ_t, δ_t = r_{t+1} + γ·V(s_{t+1}) − V(s_t) [S1, high]. Q-learning: Q(s,a) ← Q(s,a) + α·[r + γ·max_{a′} Q(s′,a′) − Q(s,a)] [S3, high]. Policy gradient: ∇_θ J = E[∇_θ log π_θ(a ∣ s)·A(s,a)] [S1, high]. Softmax choice: P(a) = exp(β·Q(a))/Σ_b exp(β·Q(b)). RLHF: reward model from preferences P(y₁ ≻ y₂) = σ(r_φ(y₁) − r_φ(y₂)); objective E[r_φ(y)] − β_KL·KL(π_θ ∥ π_ref) [S6, moderate].

## 16. Parameters and ranges
- discount factor used for deep Q-network Atari agents | γ | 0.99 | dimensionless | [S4, high]
- replay memory size in that agent | N_replay | 1,000,000 | transitions | [S4, high]
- learning rate in TD and Q-learning | α | 0 to 1 | dimensionless | [S1, high]
- prevalence of impulse-control disorders in treated Parkinson disease | p_ICD | 13.6 | percent | [S11, moderate]

## 17. Computational realization
An `RLProcess` record: agent, reward definition with author and version, discount, policy and value versions, exploration rule, data regime. RT09 (assurance kernel) blocks deployment or online exploration of a learned policy that has not passed its safety invariants (A32) and refuses to treat the learner's reward as the decision objective without a declared objective and authority (A51, A52). RT08 (planner) may use a learned value function only as an advisory input. RT06 records every policy version. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P007 ActionAdmissible must be satisfied for any action a learned policy proposes, so the policy cannot bypass safety, authority and contraindication checks.

## 19. Executable check
Given an instance, verify reward definition with author, action space, policy versions and safety constraints. It refuses a deployed learner whose reward definition has no declared author or objective mapping, refuses exploration actions that violate a safety invariant, and returns UNKNOWN for policy value estimated only off-policy without uncertainty.

## 20. Falsifier
If blocking dopamine signalling (or the TD error in an agent) left reward-driven choice learning intact while sparing supervised learning, the claim that this learning is mediated by a reward prediction error would be wrong for that system.

## 21. Competency questions
- What reward is this agent learning from, who defined it, and does it match the declared objective?
- Which safety invariants bound its exploration and policy?
- Is a patient's new compulsive behaviour plausibly a dopaminergic drug effect on reinforcement learning?

## 22. Axiom bindings
- A28 Typed mapping: the brain-to-algorithm correspondence is functional, not causal equivalence.
- A32 Safety priority: safety invariants dominate reward maximization.
- A51 Decision objective explicitness: the reward is not the objective unless declared so.
- A52 Value plurality: a single scalar reward is not value-neutral when stakeholders' objectives conflict.

## 23. Source register
- S1: Sutton RS and Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press (author-hosted free edition).
- S2: Schultz W, Dayan P and Montague PR, 1997, A neural substrate of prediction and reward, Science 275(5306):1593 to 1599.
- S3: Watkins CJCH and Dayan P, 1992, Q-learning, Machine Learning 8(3 to 4):279 to 292.
- S4: Mnih V et al., 2015, Human-level control through deep reinforcement learning, Nature 518(7540):529 to 533.
- S5: Amodei D et al., 2016, Concrete problems in AI safety, arXiv:1606.06565.
- S6: Ouyang L et al., 2022, Training language models to follow instructions with human feedback, Advances in Neural Information Processing Systems 35.
- S7: Komorowski M, Celi LA, Badawi O, Gordon AC and Faisal AA, 2018, The Artificial Intelligence Clinician learns optimal treatment strategies for sepsis in intensive care, Nature Medicine 24(11):1716 to 1720.
- S8: Daw ND, Niv Y and Dayan P, 2005, Uncertainty-based competition between prefrontal and dorsolateral striatal systems for behavioral control, Nature Neuroscience 8(12):1704 to 1711.
- S9: Frank MJ, Seeberger LC and O'Reilly RC, 2004, By carrot or by stick: cognitive reinforcement learning in parkinsonism, Science 306(5703):1940 to 1943.
- S10: Redish AD, 2004, Addiction as a computational process gone awry, Science 306(5703):1944 to 1947.
- S11: Weintraub D et al., 2010, Impulse control disorders in Parkinson disease: a cross-sectional study of 3090 patients, Archives of Neurology 67(5):589 to 595.
- S12: Gottesman O et al., 2019, Guidelines for reinforcement learning in healthcare, Nature Medicine 25(1):16 to 18.
- S13: Pramipexole dihydrochloride tablets, US prescribing information (FDA label, DailyMed), warnings on impulse control and compulsive behaviors; version to confirm.

## 24. Known gaps and limitations
- Wanted links (Tier 2): BCSOR:026 BCSO:0708 Reward prediction error, BCSOR:015 BCSO:0705 Reinforcement signal, BCSOR:011 BCSO:0713 Value estimate, BCSOR:001 BCSO:0689 Exploration, BCSOR:024 BCSO:0692 Habit, Tier 2.
- The definition does not distinguish model-free from model-based reinforcement learning, which have different failure modes (habit versus planning errors).
- Relation wished: "produces / produced by" to link the learning process to the Decision policy BCSO:0274 it outputs without causal burden.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
