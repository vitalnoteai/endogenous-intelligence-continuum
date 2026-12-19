---
id: BCSO:0869
label: Stochastic process
module: M28
parent: BCSO:0303
constraints: A12, A31, A39, A58
predicates: none
links:
  - BCSOR:118 BCSO:0022 | has member: each realization (sample path) of a stochastic process is a trajectory
  - BCSOR:118 BCSO:0368 | has member: the process is specified by its finite-dimensional probability distributions
  - BCSOR:103 BCSO:0112 | is about: a stochastic process is the formal model of a data-generating process
  - BCSOR:103 BCSO:0090 | is about: multistate disease progression models describe progression as a Markov or semi-Markov process
  - BCSOR:117 BCSO:0107 | has quality: the random term (Wiener increments, Poisson events) represents intrinsic noise in the system
  - BCSOR:066 BCSO:0213 | has boundary condition: the Markov property, stationarity and the noise model are assumptions whose violation invalidates predictions
---
# BCSO:0869 Stochastic process

## 1. Identity
ID BCSO:0869, label Stochastic process, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0303 Dynamical model, tier 2.
Release definition (RC-3.0 draft): "A collection of random variables indexed by time or space describing the probabilistic evolution of a system."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact: a mathematical model. Parent Dynamical model BCSO:0303 fits when the process is used to model a system's evolution; the word "process" here is the mathematical term, not an occurrent (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the index set (discrete or continuous time, space), the state space, the law (transition kernel, generator, stochastic differential equation, or finite-dimensional distributions), parameters and the system modelled. A Markov chain of disease states, a Poisson process of emergency department arrivals, the Wiener process driving a Langevin equation, a single ion channel's gating, and the Gillespie model of gene expression are instances.
- Dynamical model BCSO:0303 (Tier 1): the parent; a deterministic model gives one trajectory per initial state, a stochastic one a distribution over trajectories.
- Data-generating process BCSO:0112: the real-world process producing data; a stochastic process is its model.
- Trajectory BCSO:0022: one realization; a stochastic process is the distribution over them.
- Probability distribution BCSO:0368 (Tier 2, M07): a distribution of one variable; a process is a family indexed by time with joint laws.
- Noise BCSO:0107: a quality of signals; the stochastic term models it.
- Progression BCSO:0090: a clinical process often modelled as a multistate stochastic process.
- Adversarial perturbation BCSO:0293: strategic, not random; not modelled as a stochastic process without a game (A58).

## 4. Necessary conditions
- An index set (time or space).
- A random variable for each index on a common probability space.
- A specified joint law (finite-dimensional distributions, transition kernel or generator).

## 5. Required attributes
- `index_set`, `state_space`, `law` (Markov chain, Poisson, Wiener, Ornstein-Uhlenbeck, SDE, semi-Markov, Gaussian process), `parameters` with units, `initial_distribution`, `assumptions` (Markov, stationarity, independence of increments), `system_ref`, `estimation_method` and data, `validity_range` (A31).

## 6. Connections
- is_a BCSO:0303 Dynamical model (release parent).
- has member (BCSOR:118) BCSO:0022 Trajectory: realizations.
- has member (BCSOR:118) BCSO:0368 Probability distribution: finite-dimensional laws.
- is about (BCSOR:103) BCSO:0112 Data-generating process.
- is about (BCSOR:103) BCSO:0090 Progression: multistate models.
- has quality (BCSOR:117) BCSO:0107 Noise: the random term.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: Markov and stationarity assumptions.

## 7. Domain profile bindings
Not warranted: stochastic process is a mathematical modelling class; specific models are identified in the modelling profile by family and parameters, with no clinical terminology code.

## 8. Physiological exemplar
Single ion channels open and close at random; their gating is modelled as a continuous-time Markov chain whose ensemble average gives the macroscopic Hodgkin-Huxley conductance [S1, high]. Gene expression in single cells is stochastic, with intrinsic and extrinsic noise components measured in bacteria [S2, high], simulated exactly by the Gillespie algorithm [S3, high]. Clinical: Markov models of disease states (well, sick, dead) with transition probabilities per cycle are standard in medical decision analysis [S4, high]. Emergency department arrivals are commonly modelled as a time-varying Poisson process. [authoring judgment]

## 9. Failure and pathophysiology
Models fail when assumptions fail: the Markov property (memoryless transitions) is violated when history matters (time since injury, prior episodes), stationarity fails when parameters drift, and Gaussian noise fails with heavy tails [S4, high] [authoring judgment]. Reasoning failure: treating a single observed trajectory as the expected course, or a mean as a likely path (the mean of a bimodal outcome may be an outcome no patient has). [authoring judgment]

## 10. Observables and measurement
Sample paths (time series), transition counts, waiting-time distributions (exponential for Markov jumps), autocorrelation functions, power spectra, and single-channel dwell-time histograms [S1, high] [S5, high]. Parameters are estimated by maximum likelihood or Bayesian methods with uncertainty. [authoring judgment]

## 11. Temporal behaviour
Markov chains converge to a stationary distribution if irreducible and aperiodic; the Wiener process has variance growing linearly with time; the Ornstein-Uhlenbeck process reverts to its mean with time constant 1/θ and stationary variance σ²/(2θ) [S5, high]. Waiting times between jumps in a continuous-time Markov chain are exponential. [S5, high]

## 12. Clinical reasoning use
Question: what is the distribution of possible courses from here, and how likely is each? It supports prognosis as a distribution, cost-effectiveness modelling, and distinguishing random fluctuation from trend. Ignoring it leads to over-reading single values (regression to the mean) and to deterministic prognoses. [authoring judgment]

## 13. Intervention and pharmacological evidence
Markov cohort models are used by health technology assessment bodies to estimate long-term effects and cost-effectiveness of interventions; their outputs depend on transition probabilities taken from trials and observational data [Evidence: expert consensus] [S4, high]. Population pharmacokinetic models treat between-subject and residual variability as random effects, which is how dose individualization accounts for unexplained variation [Evidence: mechanistic] [S6, moderate].

## 14. Non-biological realization
Stochastic policies in reinforcement learning, diffusion generative models (forward noising as an SDE, learned reverse process), randomized algorithms, queueing models of request arrivals [authoring judgment]. Mapping kind: identity/reuse (the same mathematical object); claims that a biological process and a machine process share parameters or law are structural at TM0 until fitted.

## 15. Mathematical representation
Process {X_t : t ∈ T} on (Ω, F, P) with state space S; law given by finite-dimensional distributions P(X_t1 ∈ A_1, …, X_tn ∈ A_n) [S5, high]. Markov chain: P(X_{n+1} = j | X_n = i, history) = P_ij; continuous-time generator Q with dp/dt = pQ (master equation) [S5, high]. Poisson process with rate λ: N(t) ~ Poisson(λt), exponential inter-arrival times [S5, high]. Wiener process W: W_0 = 0, independent Gaussian increments W_t − W_s ~ N(0, t − s), continuous paths [S5, high]. SDE (Itô): dX = a(X,t) dt + b(X,t) dW; Fokker-Planck: ∂p/∂t = −∂(a p)/∂x + ½ ∂²(b² p)/∂x² [S5, high]. Ornstein-Uhlenbeck: dX = θ(μ − X) dt + σ dW [S5, high]. Gillespie: next reaction time ~ Exp(Σ a_j), reaction j chosen with probability a_j/Σ a_k [S3, high].

## 16. Parameters and ranges
- variance of Wiener increments over interval Δt | Var(ΔW) | Δt | time units | [S5, high]
- Ornstein-Uhlenbeck stationary variance | Var_OU | σ²/(2θ) | state units squared | [S5, high]
- mean waiting time in a state with exit rate q | E[τ] | 1/q | time | [S5, high]

## 17. Computational realization
A `StochasticProcess` model `{index_set, state_space, law, parameters, initial_distribution, assumptions[], estimation_record}`. RT07 (reasoning engine) samples trajectories (Monte Carlo, Gillespie) and computes outcome distributions; RT05 (semantic validator) refuses a prognosis reported as a single deterministic path from a stochastic model, and refuses use outside the declared validity range; RT11 (monitor) tests incoming data for departure from model assumptions (drift, non-exponential waiting times) and flags model inadequacy (A39). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Stochastic process in its source basis; stochastic models feed prognosis and risk terms that profiles use, but predicates take states, not models, as arguments.

## 19. Executable check
`check_stochastic(m)` refuses a model with no declared law or index set, transition probabilities from any state that do not sum to 1, negative rates, or a Markov model applied where the declared state omits history known to affect transitions; it refuses predictions without uncertainty.

## 20. Falsifier
If observed transitions of the modelled system showed waiting-time distributions or history dependence incompatible with the declared law (for example strongly non-exponential dwell times for a declared continuous-time Markov chain), the model is wrong for that system.

## 21. Competency questions
- What is the distribution of outcomes at the horizon, not just the mean?
- Does this progression depend on history beyond the current state, breaking the Markov assumption?
- Is this change in a measured value a random fluctuation or a trend?

## 22. Axiom bindings
- A12 Uncertainty explicitness: outputs are distributions, not point predictions.
- A31 Boundary-condition obligation: Markov, stationarity and noise assumptions are declared.
- A39 Model-error allowance: model inadequacy is represented and monitored.
- A58 Adversarial distinction: random disturbance is modelled separately from strategic behaviour.

## 23. Source register
- S1: Hille B, 2001, Ion Channels of Excitable Membranes, 3rd edition, Sinauer; chapters on single-channel recording and gating kinetics; page to confirm.
- S2: Elowitz MB, Levine AJ, Siggia ED and Swain PS, 2002, Stochastic gene expression in a single cell, Science 297(5584):1183 to 1186.
- S3: Gillespie DT, 1977, Exact stochastic simulation of coupled chemical reactions, Journal of Physical Chemistry 81(25):2340 to 2361.
- S4: Sonnenberg FA and Beck JR, 1993, Markov models in medical decision making: a practical guide, Medical Decision Making 13(4):322 to 338.
- S5: Gardiner CW, 2009, Stochastic Methods: A Handbook for the Natural and Social Sciences, 4th edition, Springer; chapters on Markov processes, the Wiener process and the Fokker-Planck equation; page to confirm.
- S6: Mould DR and Upton RN, 2012, Basic concepts in population modeling, simulation, and model-based drug development, CPT: Pharmacometrics and Systems Pharmacology 1(9):e6.

## 24. Known gaps and limitations
Release finding: the parent Dynamical model BCSO:0303 makes a stochastic process a model, which matches use in this ontology; mathematically a stochastic process is the family of random variables itself, and "process" here is not an occurrent under Process BCSO:0014, a homonym profiles must not confuse. Wanted link: Markov process BCSO:0876 (Tier 3), its child, which carries most clinical uses. Wanted relation: "realization of" from a trajectory or time series to the stochastic process model; BCSOR:118 has member is used in the reverse direction as the nearest fit.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
