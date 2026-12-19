---
id: BCSO:0500
label: Attractor
module: M18
parent: Information content entity
constraints: A30, A31, A37, A56
predicates: none
links:
  - BCSOR:101 BCSO:0303 | derived from: an attractor is computed from, or inferred against, a declared dynamical model
  - BCSOR:001 BCSO:0306 | part of: an attractor is a subset of the declared state space
  - BCSOR:007 BCSO:0017 | has state variable: the attractor is located in the space of named state variables
  - BCSOR:117 BCSO:0043 | has quality: an attractor has a stability type (asymptotically stable, with a return rate)
  - BCSOR:118 BCSO:0307 | has member: a stable steady state is the simplest attractor, a single point
  - BCSOR:066 BCSO:0285 | has boundary condition: the attractor exists only on the near side of a tipping point (bifurcation) in parameter space
  - BCSOR:032 BCSO:0104 | has uncertainty: in a patient the attractor is inferred from noisy trajectories, not known
---
# BCSO:0500 Attractor

## 1. Identity
ID BCSO:0500, label Attractor, module M18 Multiscale, Network & Regime Dynamics, release parent Information content entity (upper level), tier 1.
Release definition (RC-3.0 draft): "A set in state space toward which trajectories from a surrounding region converge and in which they remain under the modeled dynamics."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
As defined, an information artifact: a set in the state space of a model ("under the modeled dynamics"). The physical tendency of a system to settle into a regime exists whether or not it is modelled; the class names the model object, and the physical regime is described by system states that sit in it. Same pattern as Tipping point BCSO:0285 (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the model, the state variables, the attracting set (point, limit cycle, or more complex set), its stability and the parameter range in which it exists. A compensated haemodynamic equilibrium (MAP held near 80 mmHg by baroreflex and vasoconstriction after moderate blood loss) and a collapsed low-flow state of irreversible shock in which positive feedback dominates are two attractors of one model.
- Steady state BCSO:0307 (Tier 1): a fixed point; a stable one is a point attractor, an unstable one is not an attractor.
- Operating point BCSO:0021: where the system is now; it may be in transit, not on an attractor.
- Basin of attraction BCSO:0501: the region that drains to the attractor; the attractor is the set drained to.
- Target state BCSO:0018: a desired state; it need not be an attractor (a vasopressor-supported MAP is held by the intervention, not by intrinsic dynamics).
- Regime shift BCSO:0287: a transition from one attractor's basin into another's.

## 4. Necessary conditions
- A declared dynamical model on a declared state space.
- Convergence: trajectories from an open neighbourhood approach the set.
- Invariance: trajectories starting in the set stay in it.
- Minimality: no proper subset has both properties (otherwise the attractor is the smaller set).

## 5. Required attributes
- `model_ref`, `state_variables[]` with units, `type` (point, limit cycle, torus, strange), `location` (coordinates or description) with uncertainty, `stability` (largest real eigenvalue or Lyapunov exponent; return time), `parameter_range` of existence, `basin_ref`, `scale` (A37), `evidence_basis` (analysis, simulation, inference from data).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- derived from (BCSOR:101) BCSO:0303 Dynamical model: the haemodynamic model whose fixed points are computed.
- part of (BCSOR:001) BCSO:0306 State space: (blood volume, MAP, cardiac contractility, vascular tone).
- has state variable (BCSOR:007) BCSO:0017 State variable: MAP in mmHg, cardiac output in L/min.
- has quality (BCSOR:117) BCSO:0043 Stability: return rate after a small perturbation.
- has member (BCSOR:118) BCSO:0307 Steady state: the compensated equilibrium.
- has boundary condition (BCSOR:066) BCSO:0285 Tipping point: past a critical blood loss the compensated attractor disappears.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- Incoming: Basin of attraction BCSO:0501 is about it; Regime shift BCSO:0287 moves the state between attractors.

## 7. Domain profile bindings
Not warranted: attractor is a mathematical object of dynamical-systems theory with no clinical terminology code; it is used through models in domain profiles.

## 8. Physiological exemplar
After moderate haemorrhage, negative feedback (baroreflex, vasoconstriction, transcapillary refill) returns the circulation toward a stable compensated state, and small further perturbations decay [S1, high]. Beyond a certain severity and duration, shock becomes progressive: positive feedback loops (cardiac depression from reduced coronary flow, vasomotor failure, capillary leak, acidosis, tissue toxins) drive the circulation further down, and after a point even restoration of blood volume does not prevent death (irreversible shock) [S1, high]. In attractor language, the compensated state and the collapsed state are competing attractors, and progressive shock is the trajectory falling from one basin into the other. [authoring judgment]

## 9. Failure and pathophysiology
Disease as a stable abnormal attractor explains why some states persist after their cause is removed (hysteresis BCSO:0286) [S2, moderate]. Reasoning failures: treating a held value as an attractor when the intervention is holding it (stop the infusion and the state leaves); assuming the healthy attractor always exists when a parameter change may have removed it (A56); and inferring an attractor from a short series that has not converged. [authoring judgment]

## 10. Observables and measurement
An attractor is not measured directly; it is inferred from trajectories: return after perturbation, return rate (recovery time), and statistical signatures as stability is lost (rising variance and lag-1 autocorrelation, "critical slowing down") [S3, moderate]. In clinical data, stability can be probed by small perturbations (fluid challenge, passive leg raise) and the time course of return [authoring judgment].

## 11. Temporal behaviour
Convergence time is set by the slowest stable eigenvalue: return time T_R ≈ 1/abs(λ_max) [S4, high]. As a parameter approaches a fold bifurcation, λ_max → 0 and recovery slows before the attractor vanishes [S3, moderate]. In haemorrhage, the parameter is blood loss and duration of hypoperfusion; the compensated attractor exists for moderate loss and vanishes for large or prolonged loss [S1, high].

## 12. Clinical reasoning use
Question: if left alone, where will this patient's state settle, and is the current state held by intrinsic dynamics or by our support? Ignoring the class leads to weaning support from a state that is not an attractor, and to expecting recovery once the cause is removed when the patient has settled into a stable pathological state. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no intervention acts on an attractor as such; interventions move the state within state space or change parameters that reshape attractors, and their evidence belongs to those interventions and to Regime shift BCSO:0287.

## 14. Non-biological realization
Stored memories in a Hopfield network are point attractors of an energy-descending dynamics; recall is convergence from a partial cue [S5, high]. Also a converged policy in reinforcement learning, or the stable operating modes of a service (healthy, degraded, overloaded). Mapping kind: identity/reuse for the mathematical object (the same definition applies); control-kind analogy for clinical-to-service claims, TM0.

## 15. Mathematical representation
For dx/dt = f(x, μ), x ∈ X ⊆ R^n, with flow φ_t, a closed set A ⊂ X is an attractor if (i) φ_t(A) = A for all t (invariance), (ii) there is an open U ⊃ A with dist(φ_t(x), A) → 0 as t → ∞ for all x ∈ U (attraction), and (iii) no proper closed subset satisfies (i) and (ii) (minimality) [S4, high]. A point attractor x* has f(x*) = 0 and all eigenvalues of the Jacobian Df(x*) with negative real part. Canonical bistable model for the shock example: dx/dt = −x³ + x + c, x a scaled perfusion state and c a load parameter (negative c = continuing blood loss). For c = 0 there are point attractors at x = ±1 (eigenvalue f′(±1) = −2, return time 0.5 time units) and an unstable fixed point at x = 0. The attractor x = +1 (compensated) disappears in a saddle-node bifurcation at c* = −2/(3√3) ≈ −0.385, after which every trajectory falls to the remaining low attractor [S4, high] [authoring judgment].

## 16. Parameters and ranges
- largest real part of Jacobian eigenvalues at a point attractor | λ_max | below 0 (attracting); approaches 0 at a fold bifurcation | 1/time | [S4, high]
- return time | T_R | about the reciprocal of the magnitude of λ_max | time | [S4, high]
- fold point of the canonical bistable model dx/dt = −x³ + x + c | c* | ±2/(3√3), about ±0.385 | dimensionless | [authoring judgment]
- eigenvalue at x = ±1 for c = 0 in the canonical model | λ(±1) | −2 | 1/time (scaled) | [authoring judgment]

## 17. Computational realization
An `Attractor` record `{model_ref, variables, type, location, uncertainty, stability{lambda_max, return_time}, parameter_range, basin_ref, evidence_basis}`. RT07 (reasoning engine) computes or retrieves attractors for a declared model and parameter estimate; RT11 (monitor) tracks recovery rate and early-warning statistics against λ_max and raises an obligation when it approaches zero; RT05 (semantic validator) refuses to label a state as stable or recovered when it is held only by active support (the intervention appears in the dynamics) and refuses to extrapolate an attractor outside its parameter range (A56). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Attractor in its source basis; attractor stability informs the Robustness and sustainability terms read by P009 Recovered, without being an argument of it.

## 19. Executable check
`validate_attractor(a)` refuses an attractor with no model, no state variables, no stability evidence, or no parameter range; `assert_stable(state, model, supports)` refuses to classify a state as an attractor when removing declared active supports from the model makes the state leave.

## 20. Falsifier
If perturbations from the declared attractor did not decay (the state wandered without returning), or trajectories from its declared neighbourhood did not converge to it, the set is not an attractor of the system under the declared model.

## 21. Competency questions
- Where does the model say the state will settle without intervention, and how fast?
- Does the compensated attractor still exist at the current parameter (blood loss, duration)?
- Is the current state an attractor or held by external support?

## 22. Axiom bindings
- A30 Counterexample obligation: an attractor claim states what failure to return would refute it.
- A31 Boundary-condition obligation: the parameter range of existence is declared.
- A37 Multi-scale consistency: an attractor at organ scale is not projected to cell or population scale.
- A56 Regime awareness: models with multiple attractors do not assume reversible dynamics across basin boundaries.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapter on circulatory shock (nonprogressive, progressive and irreversible shock); chapter/page to confirm.
- S2: Scheffer M, Carpenter S, Foley JA, Folke C and Walker B, 2001, Catastrophic shifts in ecosystems, Nature 413:591 to 596.
- S3: Scheffer M, Bascompte J, Brock WA et al., 2009, Early-warning signals for critical transitions, Nature 461:53 to 59.
- S4: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press; chapters on fixed points, linear stability and bifurcations; page to confirm.
- S5: Hopfield JJ, 1982, Neural networks and physical systems with emergent collective computational abilities, Proceedings of the National Academy of Sciences USA 79(8):2554 to 2558.

## 24. Known gaps and limitations
Release finding: parent Information content entity fits the model set but not the physical regime; as with Tipping point BCSO:0285, records may need both readings. The definition does not include minimality, which standard definitions require (field 15); without it any invariant attracting set containing an attractor would qualify. The bistable shock model in field 15 is a qualitative illustration, not a validated haemodynamic model; no published human value of the fold point in blood-loss units is used here. The canonical model's parameters are scaled and unitless.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
