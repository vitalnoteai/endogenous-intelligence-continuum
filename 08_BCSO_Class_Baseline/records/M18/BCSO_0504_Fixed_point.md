---
id: BCSO:0504
label: Fixed point
module: M18
parent: BCSO:0500
constraints: A30, A31, A37, A56
predicates: none
links:
  - BCSOR:001 BCSO:0306 | part of: a fixed point is a single point of the declared state space
  - BCSOR:101 BCSO:0303 | derived from: it is computed by setting the rates of a declared dynamical model to zero
  - BCSOR:064 BCSO:0307 | maps to: a stable fixed point is the formal counterpart of a physiological steady state
  - BCSOR:117 BCSO:0043 | has quality: each fixed point has a stability type and a return rate
  - BCSOR:066 BCSO:0285 | has boundary condition: fixed points appear, collide and vanish at bifurcations in parameter space
  - BCSOR:007 BCSO:0017 | has state variable: its coordinates are values of the named state variables
---
# BCSO:0504 Fixed point

## 1. Identity
ID BCSO:0504, label Fixed point, module M18 Multiscale, Network & Regime Dynamics, release parent BCSO:0500 Attractor, tier 2.
Release definition (RC-3.0 draft): "An attractor or other invariant state at which all state variables have zero rate of change under the modeled dynamics."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a point in the state space of a model, found by solving f(x) = 0, inheriting the model-object reading recorded for Attractor BCSO:0500. The physical state a stable fixed point describes is a system state and is held separately; a patient does not contain a fixed point, a model of the patient does. [authoring judgment]

## 3. Scope and distinctions
An instance names the model, the parameter values, the coordinates, the stability classification and the method by which it was found. Instances: the resting membrane potential of a neuron as the stable fixed point of its conductance model; the threshold of an excitable system as a saddle; the compensated circulatory equilibrium after moderate blood loss; the washout equilibrium of an infusion.
- Attractor BCSO:0500: the parent. Every stable fixed point is a point attractor; the parent class also covers limit cycles and more complex sets.
- Unstable fixed points: inside this class as defined ("or other invariant state"), and not attractors. This is the chief content of the subclass, since saddles and unstable nodes do real explanatory work: an excitation threshold is a saddle, and a basin boundary is made of the stable manifolds of saddles.
- Steady state BCSO:0307 (Tier 1): the physiological state with unchanging variables. The formal and physiological readings are mapped, not identical, because a physiological steady state can be maintained by flux through the system while a model's fixed point is a statement about rates of change of the state variables.
- Settling point BCSO:0315 (Tier 1, M03): an equilibrium of opposing processes with no regulated reference; formally still a fixed point, which is why the mapping matters.
- Operating point BCSO:0021: where the system is now, which may be nowhere near a fixed point.
- Limit cycle BCSO:0506: the periodic sibling; it has no fixed point on it, and the fixed point it encircles is typically unstable.

## 4. Necessary conditions
- A declared dynamical model with a state space and parameters: the class is not meaningful without one (A31 requires the parameter values too).
- Zero rate of change in every state variable at the point, which is the definitional test.
- Invariance: a trajectory starting there stays there.
- A stability classification, because the class covers both attracting and non-attracting invariant states and the two support opposite inferences.

## 5. Required attributes
- `model_ref`, `parameter_values`, `coordinates` with units, `stability` (eigenvalues or their signs, return time where stable), `type` (stable node, stable focus, saddle, unstable node, unstable focus, centre), `method` (analytic, numerical), `parameter_range` of existence, `scale` (A37), `evidence_basis`.

## 6. Connections
- is_a BCSO:0500 Attractor (release parent).
- part of (BCSOR:001) BCSO:0306 State space: a fixed point is one point of the declared space.
- derived from (BCSOR:101) BCSO:0303 Dynamical model: it is computed from the model, which is why the model and its parameters travel with the claim.
- maps to (BCSOR:064) BCSO:0307 Steady state: the physiological counterpart of a stable fixed point.
- has quality (BCSOR:117) BCSO:0043 Stability: stability type and return rate are qualities of the point, not of the system as a whole.
- has boundary condition (BCSOR:066) BCSO:0285 Tipping point: fixed points are created and destroyed at bifurcations, so their existence is parameter-dependent.
- has state variable (BCSOR:007) BCSO:0017 State variable: the coordinates are values of named variables with units.
- Incoming: Critical slowing down BCSO:0502 is the observable signature of a fixed point losing stability; Basin of attraction BCSO:0501 is bounded by the stable manifolds of saddle fixed points.

## 7. Domain profile bindings
Not warranted: a fixed point is a mathematical object of dynamical-systems analysis with no clinical terminology code, and it enters a domain profile only through the models that profile declares.

## 8. Physiological exemplar
A neuron at rest sits at a stable fixed point of its conductance dynamics: all gating variables and the membrane potential are at values where the net current is zero, and small current injections decay back to it [S1, high]. The same model has a second, unstable fixed point that constitutes the firing threshold, and the distinction between the two is what makes the cell excitable rather than merely damped [S2, high]. In the circulatory case, after moderate blood loss the baroreflex, vasoconstriction and transcapillary refill settle the system at a compensated equilibrium with mean arterial pressure near normal, cardiac output reduced and systemic vascular resistance raised; a model of that circulation has a stable fixed point there, and the collapsed low-flow state of irreversible shock is a second one, with an unstable fixed point between them that the trajectory must cross for progressive shock to run away [S3, high] [authoring judgment]. For an infusion, the steady-state concentration C_ss = infusion rate divided by clearance is the fixed point of the one-compartment model, reached after about four to five elimination half-lives [S4, high].

## 9. Failure and pathophysiology
Three reasoning failures. First, treating a held value as a fixed point when an intervention is holding it: a mean arterial pressure of 65 on noradrenaline is a fixed point of the system-plus-infusion, not of the patient, and stopping the infusion reveals the difference [S3, high] [authoring judgment]. Second, assuming the healthy fixed point still exists: a parameter change (continuing blood loss, vasoplegia) can destroy it entirely, after which no amount of pushing the state towards it will hold (A56). Third, reporting a fixed point without its stability: an unstable fixed point is a point the system leaves, and calling it an equilibrium invites exactly the wrong inference.

## 10. Observables and measurement
A fixed point is not measured; it is computed from a model and then tested against data. The testable consequences are that the state is stationary there within noise, that small perturbations decay with the predicted return time, and that the predicted shift of the point under a declared parameter change is observed. Clinically, stability is probed by a small standardized perturbation (fluid challenge, passive leg raise, postural change) with the recovery time measured, which is the operational link to Critical slowing down BCSO:0502 [S5, moderate].

## 11. Temporal behaviour
Return time after a small perturbation is set by the eigenvalue of smallest magnitude real part: T_R is approximately 1 divided by the absolute value of lambda_max [S2, high]. A stable focus returns with damped oscillation, a stable node without overshoot, and the difference is visible in a recovery trace. The point itself moves as parameters move, so a fixed point found at one parameter value is a statement about that value and not about the system in general (A31).

## 12. Clinical reasoning use
Question: if the system were left alone at these parameters, what state would it hold, and would it come back after a nudge? The error from ignoring the class is weaning support from a state that is not a fixed point of the unsupported system, which is the generic cause of post-weaning collapse; the error from over-applying it is treating a computed fixed point as a prediction about a patient whose parameters are estimated with wide uncertainty [S3, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: no intervention acts on a fixed point as such; interventions move the state within the space or change parameters, which relocates, creates or destroys fixed points, and the evidence for them belongs to those interventions and to Regime shift BCSO:0287.

## 14. Non-biological realization
The converged solution of an iterative algorithm, where x* = g(x*) and convergence is governed by the spectral radius of the iteration matrix; the equilibrium of a learning dynamic or of a game, where no player's update changes the state. The mathematics is the same object rather than an analogy, so the mapping is identity or reuse for the formal content; the interpretation of stability as desirable does not transfer, since a learning dynamic can converge to a poor equilibrium. Mapping kind: identity or reuse for the mathematical object; TM0. [authoring judgment]

## 15. Mathematical representation
For dx/dt = f(x, mu) with x in R^n, a fixed point x* satisfies f(x*, mu) = 0. Local stability follows from the Jacobian J = Df(x*, mu): x* is asymptotically stable when every eigenvalue has negative real part, unstable when any has positive real part, and a saddle when eigenvalues of both signs are present; the case of a zero real part is non-hyperbolic and linearization decides nothing, which is exactly the situation at a bifurcation (A56) [S2, high]. Return time after a small perturbation is T_R approximately 1 / |Re(lambda_max)|. In discrete time, x* = g(x*) with stability determined by the eigenvalues of Dg(x*) lying inside the unit circle. Worked example from the bistable model used in the Attractor record, dx/dt = -x^3 + x + c: for c = 0 the fixed points are x = -1, 0, +1 with f'(x) = 1 - 3x^2, giving f'(±1) = -2 (stable, return time 0.5 in scaled time units) and f'(0) = +1 (unstable, the threshold); the stable fixed point at +1 and the unstable one collide and annihilate at a saddle-node bifurcation at c* = -2/(3 * sqrt(3)), about -0.385 [S2, high] [authoring judgment].

## 16. Parameters and ranges
- stability criterion for a fixed point of a continuous system | Re(lambda_i) | all eigenvalue real parts below 0 for asymptotic stability | 1/time | [S2, high]
- return time after a small perturbation | T_R | about the reciprocal of the magnitude of the largest real part | time | [S2, high]
- eigenvalues of the canonical bistable model at x = ±1 with c = 0 | lambda_pm1 | -2 | 1/time (scaled) | [authoring judgment]
- eigenvalue of the same model at the middle fixed point x = 0 | lambda_0 | +1 (unstable: the threshold) | 1/time (scaled) | [authoring judgment]
- steady-state concentration as the fixed point of a one-compartment infusion model | C_ss | infusion rate divided by clearance | mg/L | [S4, high]
- time to approach that fixed point | T_ss | about 4 to 5 elimination half-lives | half-lives | [S4, high]

## 17. Computational realization
A `FixedPoint` record `{model_ref, parameters, coordinates, eigenvalues, type, return_time, parameter_range, method}`. RT07 (reasoning engine) solves for fixed points of a declared model at the current parameter estimate and reports each with its stability rather than reporting one equilibrium; RT05 (semantic validator) refuses to present an unstable fixed point as an equilibrium state and refuses to classify a supported state as a fixed point of the unsupported system; RT11 (monitor) compares observed return times after standardized perturbations against the predicted T_R. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. Its stability classification is read indirectly by P009 Recovered, where a profile requires that the recovered state be a stable fixed point of the system without active support, and by P003 StrainedCompensation, where a lengthening return time is the quantitative form of strain. [authoring judgment]

## 19. Executable check
`validate_fixed_point(fp)` refuses a fixed point with no model, no parameter values or no stability classification, refuses one whose declared coordinates do not satisfy f(x) = 0 within tolerance, and refuses to label a non-hyperbolic point stable on the strength of linearization alone. `assert_equilibrium(state, model, supports)` refuses to call a state a fixed point when removing the declared active supports from the model gives a non-zero rate of change.

## 20. Falsifier
If the state held at the declared coordinates showed a consistent non-zero drift that exceeded measurement noise at the declared parameter values, the point is not a fixed point of that model. If perturbations around a point declared stable did not decay, or decayed with a return time far from the predicted value, the stability classification is wrong.

## 21. Competency questions
- At the current parameter estimate, what states can this system hold, and which of them are attracting?
- Is the state the patient is in now a fixed point of the system without our support?
- How fast does the system return after a small perturbation, and is that return time changing?

## 22. Axiom bindings
- A30 Counterexample obligation: the claim states what observation (persistent drift, non-decaying perturbation) would refute it.
- A31 Boundary-condition obligation: the parameter values at which the point exists are declared with it.
- A37 Multi-scale consistency: a fixed point of a cell-level model is not projected onto organ or population dynamics.
- A56 Regime awareness: fixed points are created and destroyed at bifurcations, so their existence is not assumed outside the parameter range checked.

## 23. Source register
- S1: Hodgkin AL and Huxley AF, 1952, A quantitative description of membrane current and its application to conduction and excitation in nerve, Journal of Physiology 117(4):500 to 544.
- S2: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press; fixed points, linear stability analysis, saddle-node bifurcation; chapter and page to confirm.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; circulatory shock, nonprogressive, progressive and irreversible stages; chapter and page to confirm.
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams and Wilkins; steady state during constant-rate infusion; edition and page to confirm.
- S5: Olde Rikkert MGM, Dakos V, Buchman TG et al., 2016, Slowing down of recovery as generic risk marker for acute severe events in complex systems, Critical Care Medicine 44(3):601 to 606.

## 24. Known gaps and limitations
Release finding: the parent is Attractor BCSO:0500 while the definition explicitly includes unstable invariant states ("an attractor or other invariant state"), so the class is not a subclass of its parent under any standard reading: an unstable fixed point is not an attractor. This is a genuine hierarchy error rather than an awkwardness, and the lead should consider either re-parenting Fixed point under the state-space or model-object family with Attractor as a sibling, or restricting the definition to stable fixed points and adding a separate class for invariant states that are not attracting. The record proceeds under the definition and flags every place the parent would mislead. Second, the definition says "state" where it means a point of a model's state space, which repeats the model-object versus physical-state tension already recorded for Attractor BCSO:0500 and Tipping point BCSO:0285. Wanted relation: a "destabilizes at / stabilizes at" relation from a fixed point to a parameter value; BCSOR:066 has boundary condition is used and names the tipping point rather than the parameter.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
