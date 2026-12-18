---
id: BCSO:0671
label: Internal model
module: M23
parent: BCSO:0679
constraints: A03, A31, A39
predicates: none
links:
  - BCSOR:003 BCSO:0037 | forward and inverse models participate in feedforward control by predicting and pre-empting the consequences of action
  - BCSOR:007 BCSO:0017 | an internal model is characterized by the state variables of the body or world it simulates
  - BCSOR:064 BCSO:0303 | maps to: an internal model made explicit can be written as a dynamical model (heuristic; the internal model is the system's own, the dynamical model an analyst's artifact)
  - BCSOR:066 BCSO:0213 | an internal model predicts well only inside the regime it was learned in
  - BCSOR:112 BCSO:0814 | tested by: an artificial world model is tested by validation on trajectories not used in fitting
---
# BCSO:0671 Internal model

## 1. Identity
ID BCSO:0671, label Internal model, module M23 Cognition & Learning, parent BCSO:0679 Representation. Tier 1, RC-3.0 draft addition.
Definition: "A representation of the dynamics of the self, body or environment used to predict consequences of actions (forward model), select actions for goals (inverse model) or generate observations (generative model)."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A representation, held by the system itself, of a dynamical mapping (state and action to next state or observation). Parent Representation fits: it is a structure in systematic correspondence with dynamics in another domain and used to guide processing. [authoring judgment]

## 3. Scope and distinctions
An instance needs a held representation of dynamics, its input-output form (forward, inverse or generative), and a use in prediction, action selection or generation. The cerebellar model that predicts the sensory consequences of an arm movement before feedback arrives is one; an experienced trauma clinician's tacit model that a 500 mL bolus should raise blood pressure transiently in a responder and only briefly in a transient responder is another.
- Causal model BCSO:0117: an explicit information artifact stating causal assumptions; an internal model is held by the system and may be implicit and non-causal. Test: can it be printed and audited as written? Then it is a Causal model or Dynamical model.
- Dynamical model BCSO:0303: the analyst's specification; mapped, not identical.
- Representation BCSO:0679: the parent; an internal model is the subclass that represents dynamics, not static features (a representation of a face is not an internal model).
- Estimator BCSO:0030: uses a forward model plus observations to infer state; the model is a part of the estimator, not the estimator.
- Wanted Tier 2 neighbours: Planning BCSO:0701 (uses an internal model to simulate), Predictive coding BCSO:0703 (field 24).

## 4. Necessary conditions
- It represents dynamics (how state changes with time or action). A static map is a representation but not an internal model.
- It is used to predict, select actions or generate observations. An unused trace of dynamics is a memory trace, not a working model.
- It is held by the system whose behaviour it guides (A03 separation from the external dynamics it models).

## 5. Required attributes
- `kind` in {forward, inverse, generative}; `modelled_system` (self, body, environment).
- `state_variables[]`, `inputs[]`, `outputs[]`, parameter set and learning history.
- `validity_regime` (the conditions it was learned in); `prediction_error_stream` used to update it; `time`.

## 6. Connections
- is_a BCSO:0679 Representation.
- participates in (BCSOR:003) BCSO:0037 Feedforward control: predictive control of movement uses forward and inverse models.
- has state variable (BCSOR:007) BCSO:0017 State variable: limb position and velocity, blood volume and pressure.
- maps to (BCSOR:064) BCSO:0303 Dynamical model: the explicit analyst's counterpart.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: valid only in its learned regime.
- tested by (BCSOR:112) BCSO:0814 Model validation: held-out trajectory validation of artificial world models.
- Incoming (written in BCSO:0677): Prediction error is derived from an internal model's prediction.

## 7. Domain profile bindings
Not warranted: an internal model is a theoretical construct of motor neuroscience and machine learning with no clinical code.

## 8. Physiological exemplar
Sensorimotor feedback delays of the order of 100 ms or more make pure feedback control of fast movement unstable; a forward model predicting the consequences of motor commands lets the brain estimate limb state ahead of feedback [S1, high] [S2, moderate]. People adapt to a novel velocity-dependent force field and show after-effects when it is removed, evidence that they learned a model of the new dynamics [S3, high]. The cerebellum is the leading candidate site of such models [S4, moderate]. Self-produced touch is perceived as less ticklish than external touch, explained by a forward model cancelling predicted sensation [S5, moderate].

## 9. Failure and pathophysiology
Cerebellar lesions produce dysmetria and intention tremor, interpreted as loss of accurate forward and inverse models [S4, moderate]. A clinician's internal model fails when applied outside its regime: a model learned on young trauma patients predicts tachycardia in haemorrhage and misleads in a patient on chronic metoprolol, whose heart rate does not rise. The reasoning failure is mistaking a model's prediction for an observation (A03). [authoring judgment]

## 10. Observables and measurement
Not directly observable; inferred from adaptation and after-effects [S3, high], from anticipatory (feedforward) adjustments that precede feedback, from sensory attenuation of self-generated input [S5, moderate], and in artificial agents from prediction error on held-out trajectories. [authoring judgment]

## 11. Temporal behaviour
Motor models adapt over tens to hundreds of trials and decay or are retained with savings [S3, high]. Clinical internal models develop over years of feedback on cases; they update only if outcomes are seen and attributed (see BCSO:0669). [authoring judgment]

## 12. Clinical reasoning use
Question: what does the clinician (or system) expect to happen next, and on what model? Making the model explicit allows its regime to be checked against the patient (age, beta-blockade, pregnancy, athletic bradycardia). Ignoring it hides the source of a wrong expectation, such as expecting tachycardia as the sign of haemorrhage. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no clinical or pharmacological intervention targets an internal model as such; rehabilitation and training act through learning.

## 14. Non-biological realization
World models in model-based reinforcement learning, which learn environment dynamics and let an agent plan or train inside the model [S6, moderate] [S7, high]; a digital-twin simulator used by a controller; a Kalman filter's process model [S8, high]. Mapping kind: functional (same predictive role); TM0. The claim that the cerebellum computes forward models in a way comparable to engineered state estimators is well supported for motor control but not established in detail. [authoring judgment]

## 15. Mathematical representation
Forward model: x̂_{t+1} = f(x̂_t, u_t; θ), ŷ_{t+1} = g(x̂_{t+1}). Inverse model: u_t = h(x_t, x*_{t+1}; φ) with f(x_t, h(x_t, x*_{t+1})) ≈ x*_{t+1}. Generative model: p(y, x; θ) = p(y ∣ x; θ)·p(x; θ). State estimation combining a forward model and observation (Kalman): x̂_t = x̂_t⁻ + K_t·(y_t − H·x̂_t⁻), K_t = P_t⁻Hᵀ(HP_t⁻Hᵀ + R)⁻¹ [S8, high] [S1, high]. Learning: θ ← θ − η·∇_θ ∥y_{t+1} − ŷ_{t+1}∥², driven by sensory prediction error.

## 16. Parameters and ranges
- sensorimotor feedback delay motivating forward models | τ_fb | about 100 to 200 | ms | [S2, moderate]
- Kalman gain for a scalar process | K | 0 to 1 | dimensionless | [S8, high]
- discount and planning horizon of a learned world model used for planning | H_plan | task-specific | time steps | [authoring judgment]

## 17. Computational realization
An `InternalModel` component: kind, state variables, parameters, validity regime, version, prediction-error log. RT07 (reasoning engine) uses it to forecast the response to a proposed action; RT08 (planner) simulates candidate actions through it; RT11 (monitor) compares its predictions with observations and flags the model as out of regime when error exceeds bounds (A39). Predictions it produces are typed as predictions and never written as observations (A03). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P018 MechanismMatched links an intervention to a maintained mechanism hypothesis; an internal model is often the implicit source of that hypothesis.

## 19. Executable check
Given an instance, verify kind, modelled system, state variables and validity regime are declared. It refuses a model with no declared regime, refuses to store a model prediction in an observation slot, and returns UNKNOWN when queried for a state outside the regime.

## 20. Falsifier
If adaptation to a changed dynamic (force field, prism, new drug effect) produced no after-effect on removal and no anticipatory change in commands, the behaviour would be explained by feedback correction alone and no internal model would be needed.

## 21. Competency questions
- What does the model predict for this action, and in which regime was it learned?
- Is the current patient or environment inside that regime?
- Which prediction error shows the model is wrong here?

## 22. Axiom bindings
- A03 Observation-state separation: model predictions are not observations.
- A31 Boundary-condition obligation: an internal model has a learned validity regime.
- A39 Model-error allowance: model inadequacy and out-of-regime conditions must be representable.

## 23. Source register
- S1: Wolpert DM, Ghahramani Z and Jordan MI, 1995, An internal model for sensorimotor integration, Science 269(5232):1880 to 1882.
- S2: Miall RC and Wolpert DM, 1996, Forward models for physiological motor control, Neural Networks 9(8):1265 to 1279.
- S3: Shadmehr R and Mussa-Ivaldi FA, 1994, Adaptive representation of dynamics during learning of a motor task, Journal of Neuroscience 14(5):3208 to 3224.
- S4: Ito M, 2008, Control of mental activities by internal models in the cerebellum, Nature Reviews Neuroscience 9(4):304 to 313.
- S5: Blakemore SJ, Wolpert DM and Frith CD, 1998, Central cancellation of self-produced tickle sensation, Nature Neuroscience 1(7):635 to 640.
- S6: Ha D and Schmidhuber J, 2018, Recurrent world models facilitate policy evolution, Advances in Neural Information Processing Systems 31.
- S7: Sutton RS and Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press; chapter on planning and learning with tabular methods (Dyna).
- S8: Kalman RE, 1960, A new approach to linear filtering and prediction problems, Journal of Basic Engineering 82(1):35 to 45.

## 24. Known gaps and limitations
- Wanted links (Tier 2): BCSOR:003 BCSO:0701 Planning (internal model participates in planning), BCSOR:064 BCSO:0703 Predictive coding, Tier 2.
- The definition merges three model kinds; profiles may need subclasses (forward, inverse, generative).
- Whether clinicians' "illness scripts" are internal models in this dynamical sense is an authoring interpretation; they may be closer to static representations.
- No relation for "predicts / predicted by"; has state variable (BCSOR:007) and participates in (BCSOR:003) are the nearest.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
