---
id: BCSO:0876
label: Markov process
module: M28
parent: BCSO:0869
constraints: A12, A31, A39, A49
predicates: none
links:
  - BCSOR:103 BCSO:0090 | is about: multistate models describe disease progression as transitions between health states with probabilities or rates that depend only on the current state
  - BCSOR:103 BCSO:0023 | is about: the transition matrix P or rate matrix Q specifies the probability or rate of each transition between states
  - BCSOR:101 BCSO:0499 | derivation of: Markov cohort models accumulate costs and quality-adjusted life years over cycles, from which incremental cost-effectiveness ratios are computed
  - BCSOR:101 BCSO:0274 | derivation of: in a Markov decision process an optimal decision policy is derived by dynamic programming from transition probabilities and rewards
  - BCSOR:064 BCSO:0879 | maps to: a finite discrete-time Markov chain is a state machine whose transition function returns a probability distribution over next states (structural)
  - BCSOR:066 BCSO:0213 | has boundary condition: the memoryless (Markov) property must hold for the chosen state definition; duration or history dependence needs tunnel states, semi-Markov or history-augmented states
---
# BCSO:0876 Markov process

## 1. Identity
ID BCSO:0876, label Markov process, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0869 Stochastic process, tier 3.
Release definition (RC-3.0 draft): "A stochastic process whose future state distribution depends only on the present state, not on the path by which it was reached."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a model (a kind of stochastic process model) in which the conditional distribution of the future given the past depends only on the present state. Parent Stochastic process BCSO:0869 fits. Whether a real system "is" Markov depends on the state definition; the record treats the property as a modelling assumption. [authoring judgment]

## 3. Scope and distinctions
An instance names the state space (finite, countable or continuous), time (discrete cycles or continuous), the transition matrix or rate (generator) matrix, initial distribution, and the cycle length or time unit. A three-state well/sick/dead cohort model, a continuous-time model of ion channel gating, a hidden Markov model of sleep stages, and a Markov decision process for treatment timing are instances.
Confusable classes:
- Stochastic process BCSO:0869: the parent; includes processes with memory (semi-Markov, autoregressive of order > 1, long-range dependent).
- State machine BCSO:0879: deterministic transitions driven by inputs; a Markov chain has probabilistic transitions and (in the basic form) no inputs.
- Dynamical model BCSO:0303: includes deterministic ODE models.
- Prediction model BCSO:0376: maps covariates to a risk; it need not model state transitions.
- Trajectory BCSO:0022: one realization; a Markov model is the distribution over trajectories.

## 4. Necessary conditions
- A declared state space and time index.
- Transition probabilities (or rates) from each state that do not depend on earlier states once the current state is known: P(X_{t+1} | X_t, X_{t−1}, …) = P(X_{t+1} | X_t).
- For a time-homogeneous model, transition probabilities that do not change with time; otherwise their time dependence is declared.

## 5. Required attributes
- `state_space`, `time` (discrete with cycle length, or continuous with time unit), `transition_matrix` P (rows sum to 1) or `generator` Q (rows sum to 0), `initial_distribution`, `homogeneous` (yes/no), `absorbing_states`, `rewards_or_costs` (for decision and economic models), `half_cycle_correction`, `data_sources` for each transition (A12, A49), `validation`.

## 6. Connections
- is_a BCSO:0869 Stochastic process (release parent).
- is about (BCSOR:103) BCSO:0090 Progression: multistate disease models.
- is about (BCSOR:103) BCSO:0023 Transition: transition probabilities and rates.
- derivation of (BCSOR:101) BCSO:0499 Incremental cost-effectiveness ratio: from cohort simulation.
- derivation of (BCSOR:101) BCSO:0274 Decision policy: from a Markov decision process.
- maps to (BCSOR:064) BCSO:0879 State machine: structural mapping, probabilistic transitions.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: memorylessness of the chosen states.
- Incoming: Thermodynamic equilibrium BCSO:0880 maps detailed balance to reversible Markov chains.

## 7. Domain profile bindings
Not warranted: Markov process is a domain-neutral mathematical model class; health economic and pharmacometric profiles describe specific models, but no terminology codes the model class.

## 8. Physiological exemplar
Ion channels: single-channel recordings are analysed with continuous-time Markov models in which a channel moves between closed, open and inactivated states with voltage-dependent rates; dwell times in each state are exponentially distributed, as the Markov property requires [S1, high]. Shock exemplar as a decision model: a cohort of patients in haemorrhagic shock modelled with states compensated, decompensated, recovered and dead, with per-cycle transition probabilities from observational data; the Markov property fails if the risk of death depends on time already spent decompensated, which is then handled with tunnel states [S2, high] [authoring judgment]. Conversion between rates and probabilities: for a constant rate r over a cycle of length t, p = 1 − exp(−r·t) [S2, high] [S3, high].

## 9. Failure and pathophysiology
Reasoning failures: states defined too coarsely so that history matters (time since diagnosis, number of prior events), violating the Markov assumption; adding probabilities as if they were rates when changing cycle length; forgetting that a hidden Markov model's states are latent and inferred, not observed; treating a model's stationary distribution as a prediction for an individual [S2, high] [S3, moderate] [authoring judgment].

## 10. Observables and measurement
Transition probabilities estimated from longitudinal cohort data, trials or registries (counts of transitions per state per cycle, or multistate survival models); dwell-time distributions checked against the exponential (continuous time) or geometric (discrete time) form as a test of the Markov property [S1, high] [S2, high]. Hidden Markov models are fitted by expectation-maximization (Baum-Welch) and decoded by the Viterbi algorithm [S4, high].

## 11. Temporal behaviour
Cycle length is chosen to be short relative to clinical change (days in acute care, months or years in chronic disease) [S2, high]. An irreducible aperiodic finite chain converges to a unique stationary distribution π with π = π·P; absorbing chains (death) end in absorbing states with probability 1 [S5, high].

## 12. Clinical reasoning use
Question: given where the patient is now, what are the probabilities of each future state, and what decision policy maximizes expected outcome? Markov models underlie cost-effectiveness analyses used by health technology assessment bodies and treatment-timing decision models. Ignoring the memoryless assumption produces wrong prognoses for conditions whose risk depends on duration or history. [authoring judgment]

## 13. Intervention and pharmacological evidence
State-transition (Markov) cohort models are a standard method for economic evaluation of interventions in health technology assessment, used to estimate incremental costs and quality-adjusted life years over long horizons [Evidence: guideline] [S6, moderate] [S3, high].

## 14. Non-biological realization
Markov decision processes as the formal environment model in reinforcement learning, hidden Markov models in speech recognition, Markov chain Monte Carlo samplers, and queueing models of service systems [S4, high] [S7, high]. Mapping kind: identity/reuse (the same mathematical object in every domain); claims that a particular real system is Markov require validation of the state definition in that domain, TM0 until validated.

## 15. Mathematical representation
Markov property: P(X_{t+1} = j | X_t = i, X_{t−1}, …, X_0) = P(X_{t+1} = j | X_t = i) = P_ij [S5, high]. Distribution update: π_{t+1} = π_t·P; n-step: P^(n) = P^n (Chapman-Kolmogorov) [S5, high]. Continuous time: dπ/dt = π·Q, P(t) = exp(Q·t), Q_ii = −Σ_{j≠i} Q_ij; dwell time in state i exponential with rate −Q_ii [S5, high] [S1, high]. Stationary distribution: π = π·P, Σ π_i = 1 [S5, high]. Rate to probability: p = 1 − exp(−r·t) [S3, high]. Markov decision process: V*(s) = max_a [R(s,a) + γ·Σ_{s'} P(s'|s,a)·V*(s')] (Bellman optimality) [S7, high].

## 16. Parameters and ranges
- rate-to-probability conversion over cycle t | p_cycle | 1 − exp(−r·t) | probability per cycle | [S3, high]
- mean dwell time in state i, continuous time | T_dwell_i | 1/(−Q_ii) | time | [S5, high]
- discount factor in a Markov decision process | gamma_MDP | 0 to 1 (agent-specific) | dimensionless | [S7, high]

## 17. Computational realization
A `MarkovModel` object `{states, time_mode, cycle_length, P or Q, initial_distribution, rewards, absorbing, sources_by_transition, assumptions}`. RT07 (reasoning engine) propagates state distributions and computes expected outcomes; RT08 (planner) solves Markov decision processes for policies under declared objectives; RT05 (semantic validator) refuses matrices whose rows do not sum to 1 (P) or 0 (Q), and refuses changing cycle length by scaling probabilities linearly; RT12 (provenance and replay) keeps the data source of each transition (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Markov process in its source basis; multistate models feed prognosis and decision classes, which reach predicates such as P007 ActionAdmissible indirectly.

## 19. Executable check
`check_markov(m)` refuses a transition matrix with a row not summing to 1 (or a generator row not summing to 0), negative probabilities, a cycle-length change made by linear scaling of probabilities, and a model whose validation shows state-duration dependence that the declared states do not encode.

## 20. Falsifier
If dwell times in a declared state were shown to be strongly non-exponential (continuous time) or non-geometric (discrete time), or if transition probabilities from a state depended on the previous state once the current state was known, the Markov model of that system would be wrong for that state definition.

## 21. Competency questions
- Given the current state, what is the probability of each state after n cycles?
- Does the risk of transition depend on time already spent in a state, violating the Markov assumption?
- What policy maximizes expected discounted outcome in this decision process?

## 22. Axiom bindings
- A12 Uncertainty explicitness: transition probabilities carry their uncertainty and sources.
- A31 Boundary-condition obligation: the memoryless assumption and its remedy are stated.
- A39 Model-error allowance: the model is a simplification whose state definition can be wrong.
- A49 Estimand declaration: economic outputs (incremental cost per QALY) declare horizon, perspective and discounting.

## 23. Source register
- S1: Colquhoun D and Hawkes AG, 1981, On the stochastic properties of single ion channels, Proceedings of the Royal Society of London B 211(1183):205 to 235.
- S2: Sonnenberg FA and Beck JR, 1993, Markov models in medical decision making: a practical guide, Medical Decision Making 13(4):322 to 338.
- S3: Briggs A and Sculpher M, 1998, An introduction to Markov modelling for economic evaluation, PharmacoEconomics 13(4):397 to 409.
- S4: Rabiner LR, 1989, A tutorial on hidden Markov models and selected applications in speech recognition, Proceedings of the IEEE 77(2):257 to 286.
- S5: Norris JR, 1997, Markov Chains, Cambridge University Press; chapters 1 (discrete time) and 2 (continuous time); page to confirm.
- S6: National Institute for Health and Care Excellence, 2022, NICE health technology evaluations: the manual (PMG36), NICE; sections on economic modelling; section numbers to confirm.
- S7: Puterman ML, 1994, Markov Decision Processes: Discrete Stochastic Dynamic Programming, Wiley; page to confirm.

## 24. Known gaps and limitations
Release finding: the definition is correct but omits that the Markov property is relative to a chosen state description; any process can be made Markov by enlarging the state with its history, so the useful claim is "Markov in these states". The issue number of S1 is given from memory and should be checked. S6 is cited for the general use of state-transition models in health technology assessment, not for a specific requirement; the section is to confirm. Wanted relation: "has stationary distribution" or a link type from a stochastic model to the distribution it converges to; Probability distribution BCSO:0368 is linked from the parent class only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
