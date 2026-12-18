---
id: BCSO:0303
label: Dynamical model
module: M02
parent: Information content entity
constraints: A02, A31, A39
predicates: none
links:
  - BCSOR:007 BCSO:0017 | has state variable: the model evolves a declared vector of state variables
  - BCSOR:103 BCSO:0001 | is about: a dynamical model describes how a declared system changes in time
  - BCSOR:118 BCSO:0305 | has member: the model's parameter set holds the parameters that shape its rules
  - BCSOR:066 BCSO:0213 | the model holds only inside declared validity limits
  - BCSOR:032 BCSO:0104 | model structure and parameter estimates carry uncertainty
  - BCSOR:094 BCSO:0276 | a model is valid at a declared organizational scale
---
# BCSO:0303 Dynamical model

## 1. Identity
ID BCSO:0303, label Dynamical model, module M02 Function & State, parent Information content entity (upper level).
Definition: "A representation specifying rules by which state variables evolve in time given current state, parameters and inputs, e.g. differential, difference or stochastic equations."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
An information content entity: a set of rules, not the system and not a trajectory. The parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance declares state variables, parameters, inputs and an update rule (an ordinary or stochastic differential equation, a difference equation or a transition function). Guyton's overall model of circulatory regulation is an instance [S1, high].
- Causal model BCSO:0117: asserts causal structure and interventional claims; a dynamical model specifies time evolution, and may or may not be read causally.
- Trajectory BCSO:0022: one path; the model generates trajectories.
- State space BCSO:0306: the set on which the model acts.
- Prediction model BCSO:0376 (Tier 1): maps inputs to a predicted outcome, often statically; a dynamical model must have a time-evolution rule.
- Internal model BCSO:0671 (Tier 1): a model held inside an agent; a dynamical model may be held by an analyst or a runtime.

## 4. Necessary conditions
- Declared state variables x (remove them and nothing evolves).
- A rule giving x at a later time from x, inputs u and parameters theta.
- A declared time base (continuous or discrete).

## 5. Required attributes
- `state_variables[]` with units, `parameters[]` with values and provenance, `inputs[]`, `rule` (form and equations), `time_base`, `validity` (boundary conditions), `scale` (A53), `version`.

## 6. Connections
- is_a Information content entity (upper level).
- has state variable (BCSOR:007) BCSO:0017 State variable: x in x' = f(x, u, theta).
- is about (BCSOR:103) BCSO:0001 System: the system the model represents.
- has member (BCSOR:118) BCSO:0305 Parameter: theta.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: range of x, u and theta where the rule was validated.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: structural and parameter uncertainty (A39).
- valid at scale (BCSOR:094) BCSO:0276 Scale: organ, whole body or population.
- Incoming: Parameter BCSO:0305 is member of it; Settling point BCSO:0315 is estimated by it.

## 7. Domain profile bindings
Not warranted: a dynamical model is a formal representation without a clinical or terminology code matching this class.

## 8. Physiological exemplar
A minimal haemorrhage model: blood volume V, MAP and heart rate as states; bleed rate and infusion as inputs; baroreflex gain and vascular compliance as parameters. Guyton, Coleman and Granger built a large model of this kind in which long-term arterial pressure is set by renal pressure natriuresis [S1, high]. Khoo gives smaller compartmental and feedback models of cardiovascular and ventilatory control [S2, high].

## 9. Failure and pathophysiology
Reasoning failures: using a model outside its validated range (for example a linearized baroreflex model applied in phase II decompensation, where the reflex reverses) [authoring judgment]; treating a parameter change (disease) as a state change; trusting a fitted model without identifiability checks [S2, high].

## 10. Observables and measurement
The model itself is not measured; its predictions are compared with measured trajectories (prediction error in state units, for example mmHg). [authoring judgment]

## 11. Temporal behaviour
The rule defines time scales through its time constants; the model must declare a horizon over which its predictions are claimed [S3, high].

## 12. Clinical reasoning use
Question: what does the system do next under each candidate input? The error from ignoring it is reasoning from a snapshot, for example reading a normal MAP as stability when the modeled trajectory is heading to decompensation [authoring judgment].

## 13. Intervention and pharmacological evidence
Model-informed titration (closed-loop vasopressor or fluid controllers) uses dynamical models of the MAP response; these are research tools, not standard care [Evidence: expert consensus] [authoring judgment].

## 14. Non-biological realization
A world model or simulator inside an agent; the transition function of a planner. Mapping kind: formal (same mathematics); TM0 by default. [authoring judgment]

## 15. Mathematical representation
Continuous: dx/dt = f(x(t), u(t), theta), x(t0) = x0, x in the state space X ⊆ R^n. Discrete: x_{k+1} = F(x_k, u_k, theta). Stochastic: dx = f(x, u, theta) dt + G(x) dW. Output map y = h(x, theta) + noise [S3, high]. Linearization at an equilibrium x*: d(delta x)/dt = A delta x + B delta u, A = df/dx at x* [S3, high].

## 16. Parameters and ranges
- state dimension | n | 1 to several hundred | count | [S1, high]
- prediction horizon | H | declared per model | s to days | [authoring judgment]
- time step for discrete form | dt | below one tenth of smallest time constant | s | [authoring judgment]

## 17. Computational realization
A versioned `DynamicalModel` object: states, parameters, inputs, rule, validity region, scale. RT05 (state evaluation) calls it to project the state forward; RT12 pins its version for replay; outputs outside the validity region are returned flagged as out-of-distribution (A39). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It feeds P001 Viable and P004 Decompensated indirectly when a projected trajectory is used to anticipate leaving the viability envelope. [authoring judgment]

## 19. Executable check
`validate_model(m)` checks that every state and parameter has a unit and that f is defined on the declared state space. It refuses a model with no time base, and refuses a prediction requested outside the declared validity region unless the call accepts an out-of-distribution flag.

## 20. Falsifier
If a declared model, run with measured inputs from its validated range, systematically failed to reproduce measured trajectories beyond its stated error, the model (not the class) is falsified; if no time-evolution rule were needed to distinguish this class from Prediction model BCSO:0376, the class would be redundant.

## 21. Competency questions
- Which state variables, parameters and inputs does this model declare?
- Is the current state inside the region where the model was validated?
- What trajectory does the model predict under input u over horizon H?

## 22. Axiom bindings
- A02 State-time binding: the model indexes every state to time.
- A31 Boundary-condition obligation: the model must state its validity limits.
- A39 Model-error allowance: model inadequacy is represented as uncertainty and as out-of-distribution flags.

## 23. Source register
- S1: Guyton AC, Coleman TG and Granger HJ, 1972, Circulation: overall regulation, Annual Review of Physiology 34:13 to 46.
- S2: Khoo MCK, 2018, Physiological Control Systems: Analysis, Simulation, and Estimation, 2nd edition, Wiley-IEEE Press; edition and page to confirm.
- S3: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press; edition and page to confirm.

## 24. Known gaps and limitations
Attractor BCSO:0500 and Basin of attraction BCSO:0501 are features of a model; a relation "has attractor" does not exist, so the link is made from State space BCSO:0306 instead. Relation wished for: "generates / generated by" between a model and the trajectories it produces.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
