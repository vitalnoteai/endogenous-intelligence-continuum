---
id: BCSO:0708
label: Reward prediction error
module: M23
parent: BCSO:0677
constraints: A02, A03, A53
predicates: none
links:
  - BCSOR:026 BCSO:0649 | mediated by: in the brain the error is carried by phasic dopamine bursts (better than predicted) and pauses (worse than predicted)
  - BCSOR:101 BCSO:0713 | derived from: the predicted side of the comparison is the learner's current value estimate
  - BCSOR:014 BCSO:0713 | feeds back to: the error updates the value estimate it was computed from (temporal-difference learning)
  - BCSOR:121 BCSO:0518 | modulated by: dopamine D2 antagonists such as haloperidol reduce striatal reward prediction error signals and reward learning
---
# BCSO:0708 Reward prediction error

## 1. Identity
ID BCSO:0708, label Reward prediction error, module M23 Cognition & Learning, parent BCSO:0677 Prediction error. Tier 2, RC-3.0 draft addition.
Definition: "A prediction error in which the variable is reinforcement: received plus expected future reward minus previously predicted reward (temporal-difference error)."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A quantity carried as a signal, like its parent. Parent Prediction error fits exactly: the variable is reinforcement. [authoring judgment]

## 3. Scope and distinctions
An instance needs a learner with a value estimate, a received reinforcement, an estimate of future value after the transition, the earlier prediction, and a time. A monkey's dopamine neurons bursting to unexpected juice, then to the cue that predicts it, and pausing when predicted juice is omitted, is the canonical one [S1, high]; the TD error of an actor-critic agent is a machine one [S2, high].
- Prediction error BCSO:0677: the parent; sensory and motor errors are not about reinforcement.
- Reinforcement signal BCSO:0705: the received reward itself. Test: does the response shrink as the reward becomes predicted? Then it is a prediction error, not the reinforcement signal.
- Salience BCSO:0709: novel or intense events also evoke dopamine responses regardless of value sign; a pure RPE has a sign (positive for better, negative for worse) [S3, moderate].
- Value estimate BCSO:0713: the prediction the error is computed from and updates.

## 4. Necessary conditions
- A prior value prediction. Without it, the response is to reward, not to error.
- A received reinforcement and a next-state value estimate (or zero at the end of an episode).
- A signed difference. A response of the same sign to better and worse outcomes is salience, not RPE.

## 5. Required attributes
- `learner_ref`, `state_t`, `state_t+1`, `reward_t+1`, `V(state_t)`, `V(state_t+1)`, `γ`, `time` (A02).
- `realization` (dopamine firing, voltammetry, BOLD, computed TD error) and `scale` (cell, population, region, agent) (A53).

## 6. Connections
- is_a BCSO:0677 Prediction error.
- mediated by (BCSOR:026) BCSO:0649 Phasic signalling: dopamine bursts and pauses.
- derived from (BCSOR:101) BCSO:0713 Value estimate: the prediction side.
- feeds back to (BCSOR:014) BCSO:0713 Value estimate: the update.
- modulated by (BCSOR:121) BCSO:0518 Antagonist: D2 blockade blunts the signal.
- Incoming: Reinforcement signal BCSO:0705 (derivation of); Prediction error BCSO:0677 names this class as a wanted subclass.

## 7. Domain profile bindings
Not warranted: reward prediction error is a computational and neurophysiological quantity with no clinical or laboratory terminology code.

## 8. Physiological exemplar
Midbrain dopamine neurons burst to unpredicted reward, transfer the burst to a predictive cue after learning, and pause when a predicted reward is omitted [S1, high]. Their responses obey formal learning theory: a stimulus whose reward is already predicted by another (blocking) neither acquires a response nor drives learning [S4, high]. Responses to reward-predicting cues scale with reward probability [S5, high]. VTA dopamine neurons compute the error by subtracting expectation, supplied in part by local GABA neurons, from the reward response [S6, moderate]. Optogenetic stimulation of dopamine neurons at reward time can drive learning that blocking would otherwise prevent [S7, moderate].

## 9. Failure and pathophysiology
Dopamine loss in Parkinson disease: patients off medication learned better from negative outcomes, and on medication better from positive outcomes, consistent with altered RPE signalling [S8, moderate]. Drugs that raise dopamine directly can produce an RPE-like signal that cannot be predicted away, one account of compulsive drug use [authoring judgment]. Phasic dopamine also signals salience and novelty, so a dopamine response is not proof of RPE [S3, moderate].

## 10. Observables and measurement
Single-unit dopamine neuron firing in animals [S1, high]; fast-scan cyclic voltammetry of dopamine release; ventral striatal BOLD correlated with model-derived RPE [S9, moderate]; in machines, logged TD errors per step. RPE in humans is model-derived, never measured directly (A03).

## 11. Temporal behaviour
Dopamine RPE responses have latencies under about 100 ms and last under about 200 ms [S10, moderate]. Over learning the response at reward shrinks and moves to the earliest reliable predictor [S1, high].

## 12. Clinical reasoning use
Question: is a change in reward-driven behaviour explained by altered learning from better- or worse-than-expected outcomes? It frames how dopaminergic drugs (levodopa, agonists, antipsychotics) can change what a patient learns and pursues, including impulse-control disorders on agonists and blunted motivation on antipsychotics. Ignoring it attributes those changes to character rather than to the drug. [authoring judgment]

## 13. Intervention and pharmacological evidence
- In healthy volunteers, L-DOPA increased and haloperidol decreased striatal RPE signals and reward-based choice learning compared with placebo [Evidence: mechanistic] [S9, moderate].
- In Parkinson disease, dopaminergic medication shifted learning toward positive and away from negative outcomes compared with the off-medication state [Evidence: observational] [S8, moderate].

## 14. Non-biological realization
The TD error δ in TD(0), Q-learning, SARSA and actor-critic agents [S2, high]; prioritized experience replay uses |δ| to choose what to replay. The TD-error reading of phasic dopamine is one of the closest brain-algorithm correspondences, though incomplete (field 9). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
δ_t = r_{t+1} + γ·V(s_{t+1}) − V(s_t) [S2, high] [S1, high]; update V(s_t) ← V(s_t) + α·δ_t. Q-learning: δ_t = r_{t+1} + γ·max_a Q(s_{t+1}, a) − Q(s_t, a_t). Rescorla-Wagner as the single-step case: δ = λ − Σ_i V_i [S2, high].

## 16. Parameters and ranges
- dopamine prediction-error response latency | t_lat | under about 100 | ms | [S10, moderate]
- dopamine prediction-error response duration | t_dur | under about 200 | ms | [S10, moderate]
- TD discount factor | γ | 0 to 1 | dimensionless | [S2, high]
- TD learning rate | α_TD | form: 0 to 1, fitted per learner and task | dimensionless | [S2, high]

## 17. Computational realization
An `RPE` value: learner, transition, reward, value estimates before and after, γ, δ, time. RT05 (semantic validator) refuses an RPE whose prediction was taken after the outcome; RT11 (monitor) can track an analogue for clinical or operational processes: actual minus expected benefit, used to update a team's expectation of an intervention. Labelled derived, never observed (A03). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P017 ReassessmentRequired is triggered by a large negative difference between expected and observed response, the care-process analogue of a negative RPE.

## 19. Executable check
Given an instance, verify a value estimate taken before the outcome, a reward, a next-state value (or terminal flag) and γ in [0, 1]. It refuses an RPE with no prior prediction, refuses one whose prediction time follows the outcome, and refuses to label a same-sign response to better and worse outcomes as RPE.

## 20. Falsifier
If dopamine neurons responded equally to predicted and unpredicted rewards, did not pause on omission, or responded to blocked stimuli, the RPE reading of dopamine would be wrong [S1, high] [S4, high].

## 21. Competency questions
- Was this outcome better or worse than predicted, and by how much?
- Is a drug changing the size of the error signal and so what is learned?
- Is a dopamine response an RPE or a salience signal?

## 22. Axiom bindings
- A02 State-time binding: the prediction precedes the outcome; both carry times.
- A03 Observation-state separation: RPE is derived from a model, never directly observed.
- A53 Scale binding: single-neuron RPE, regional BOLD correlates and agent-level TD errors are different claims.

## 23. Source register
- S1: Schultz W, Dayan P and Montague PR, 1997, A neural substrate of prediction and reward, Science 275(5306):1593 to 1599.
- S2: Sutton RS and Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press; chapters 6 and 14, page to confirm.
- S3: Berridge KC, 2007, The debate over dopamine's role in reward: the case for incentive salience, Psychopharmacology 191(3):391 to 431.
- S4: Waelti P, Dickinson A and Schultz W, 2001, Dopamine responses comply with basic assumptions of formal learning theory, Nature 412(6842):43 to 48.
- S5: Fiorillo CD, Tobler PN and Schultz W, 2003, Discrete coding of reward probability and uncertainty by dopamine neurons, Science 299(5614):1898 to 1902.
- S6: Eshel N et al., 2015, Arithmetic and local circuitry underlying dopamine prediction errors, Nature 525(7568):243 to 246.
- S7: Steinberg EE et al., 2013, A causal link between prediction errors, dopamine neurons and learning, Nature Neuroscience 16(7):966 to 973.
- S8: Frank MJ, Seeberger LC and O'Reilly RC, 2004, By carrot or by stick: cognitive reinforcement learning in parkinsonism, Science 306(5703):1940 to 1943.
- S9: Pessiglione M, Seymour B, Flandin G, Dolan RJ and Frith CD, 2006, Dopamine-dependent prediction errors underpin reward-seeking behaviour in humans, Nature 442(7106):1042 to 1045.
- S10: Schultz W, 1998, Predictive reward signal of dopamine neurons, Journal of Neurophysiology 80(1):1 to 27.

## 24. Known gaps and limitations
- Release finding: the definition phrase "received plus expected future reward minus previously predicted reward" omits the discount factor γ; the TD error is r + γV(s′) − V(s). Adding "discounted" would make the definition exact.
- BCSOR:121 modulates expects a modulator acting on a function, process or parameter; Antagonist BCSO:0518 acts on dopamine receptors downstream of the signal, so "modulated by" describes the expressed signal and its effect, not the computation (field 24 caveat). Wanted Tier 1 to Tier 2 link: Prediction error BCSO:0677 to this class as subclass (lead to add).
- Wanted relation: "updates / updated by" (an error updating an estimate) would be more exact than BCSOR:014 feeds back to.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
