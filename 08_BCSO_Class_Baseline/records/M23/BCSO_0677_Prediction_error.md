---
id: BCSO:0677
label: Prediction error
module: M23
parent: BCSO:0854
constraints: A02, A03, A43
predicates: none
links:
  - BCSOR:101 BCSO:0671 | derived from: a prediction error is computed from the prediction of an internal model
  - BCSOR:101 BCSO:0097 | derived from: the observed side of the comparison is a measurement or observation
  - BCSOR:014 BCSO:0672 | feeds back to: the error is returned to the learning process as its teaching signal
  - BCSOR:102 BCSO:0811 | indicator of: a sustained non-zero mean error of a deployed model indicates dataset shift
  - BCSOR:026 BCSO:0633 | mediated by: in the dopamine realization, reward prediction error is broadcast as a modulatory signal
---
# BCSO:0677 Prediction error

## 1. Identity
ID BCSO:0677, label Prediction error, module M23 Cognition & Learning, parent BCSO:0854 Signal. Tier 1, RC-3.0 draft addition.
Definition: "A signal or quantity expressing the discrepancy between a predicted and an observed (or newly estimated) value of a variable."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An information-bearing quantity, physically carried as a signal (spike rate, voltage, tensor value). Parent Signal fits when it is transmitted to a receiver; the definition also admits a bare computed quantity, which is not a signal until it is used (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance needs a variable, a prediction of it, an observation or new estimate, a comparison (difference, ratio, surprise) and a time. A dopamine neuron burst when an unpredicted reward arrives is one [S1, high]; the residual between a sepsis model's predicted risk and the observed outcome rate in this quarter's patients is another; a clinician's surprise that a "stable" trauma patient's haemoglobin fell from 13 to 9 g/dL is a third.
- Control error BCSO:0041: the difference between a reference (desired) condition and an observed one; prediction error compares an expected value with an observed one. Test: is the comparator what should be (control) or what was expected (prediction)? A MAP of 55 against a target of 65 is a control error; against a predicted 70 after a bolus it is a prediction error.
- Error BCSO:0513: an action or omission that fails its intended outcome; a human or system mistake, not a discrepancy signal.
- Precision weighting BCSO:0676: scales the error before use.
- Wanted Tier 2 subclass: Reward prediction error BCSO:0708 (field 24).

## 4. Necessary conditions
- A prediction made before the observation. Without it there is only an observation.
- An observation or newer estimate of the same variable, in compatible units (A43).
- A comparison producing a value. Remove any of these and the class does not apply.

## 5. Required attributes
- `variable_ref`, `prediction` with source model and time made, `observation` with source and time (A02).
- `form` (signed difference, absolute, squared, surprise −log p), `units` (A43).
- `receiver_ref` when transmitted as a signal; `precision` if weighted.

## 6. Connections
- is_a BCSO:0854 Signal.
- derived from (BCSOR:101) BCSO:0671 Internal model: the prediction side.
- derived from (BCSOR:101) BCSO:0097 Measurement record: the observed side.
- feeds back to (BCSOR:014) BCSO:0672 Learning: the teaching signal.
- indicator of (BCSOR:102) BCSO:0811 Dataset shift: persistent residuals in deployment.
- mediated by (BCSOR:026) BCSO:0633 Modulatory signal: dopamine carries reward prediction error.
- Incoming: Credit assignment BCSO:0669 distributes it; Precision weighting BCSO:0676 modulates it; Learning BCSO:0672 and Reinforcement learning BCSO:0678 are mediated by it.

## 7. Domain profile bindings
Not warranted: prediction error is a computational quantity with no clinical code; model-monitoring standards govern residuals but do not name this class.

## 8. Physiological exemplar
Midbrain dopamine neurons fire a phasic burst to unpredicted reward; after learning, the burst moves to the predictive cue and the reward itself evokes no response; if a predicted reward is omitted, firing dips below baseline at the time the reward was due [S1, high] [S2, high]. These are the signatures of a temporal-difference error [S1, high]. Optogenetic activation of dopamine neurons at the time of reward can drive learning that would otherwise be blocked, supporting a causal teaching role [S3, moderate]. Climbing-fibre input to cerebellar Purkinje cells carries error signals for motor learning [S4, moderate]. In sensory cortex, mismatch between expected and actual visual flow evokes error-like responses [S5, moderate].

## 9. Failure and pathophysiology
Absent error signal (no learning despite outcomes): a clinician who never sees the outcome of discharged patients receives no prediction error. Aberrant error signals: drugs of abuse that raise dopamine directly can produce a reward-prediction-error-like signal that cannot be predicted away, one computational account of addiction [authoring judgment]. Whether phasic dopamine is a pure prediction error is contested: it also reflects incentive salience, novelty and movement [S6, moderate]. Reasoning failure: comparing a prediction and an observation in incompatible units or at different times (A43, A02).

## 10. Observables and measurement
Dopamine neuron firing and voltammetric dopamine release [S2, high]; BOLD responses in ventral striatum correlated with model-derived prediction errors [S7, moderate]; residuals, calibration-in-the-large and observed-to-expected ratios for deployed models; in clinical work, documented "expected versus observed" on reassessment. [authoring judgment]

## 11. Temporal behaviour
Dopamine prediction-error responses have short latency (under about 100 ms) and last under about 200 ms [S2, moderate]. As learning proceeds the error at outcome shrinks toward zero and transfers to earlier predictors [S1, high]. For deployed models, residuals drift over months as populations and practice change; a sustained shift in mean residual is a change-point to detect, not noise. [authoring judgment]

## 12. Clinical reasoning use
Question: did what happened match what was expected, and if not, by how much and in which direction? Writing down an expected response (for example "MAP above 65 within 15 minutes of starting noradrenaline") makes the later prediction error visible and triggers reassessment. Ignoring it means nonresponse is not noticed. For a sepsis model, monitoring observed against expected events detects shift. [authoring judgment]

## 13. Intervention and pharmacological evidence
- In healthy volunteers, L-DOPA increased and haloperidol decreased striatal prediction-error signals and reward-based choice learning compared with placebo [Evidence: mechanistic] [S7, moderate].
- Monitoring calibration of deployed prediction models and recalibrating when observed and expected diverge is recommended [Evidence: expert consensus] [S8, moderate].

## 14. Non-biological realization
Loss gradients and residuals in supervised learning; TD error in reinforcement learning agents [S9, high]; surprise scores in anomaly detection; residuals monitored by CUSUM charts. Mapping kind: functional; TM0. The TD-error account of phasic dopamine is one of the strongest brain-algorithm correspondences, but it is not complete (field 9). [authoring judgment]

## 15. Mathematical representation
Basic: ε_t = y_t − ŷ_t (signed), or ε² (squared), or surprise S_t = −log p(y_t ∣ model). Rescorla-Wagner error: λ − Σ_i V_i [S10, high]. Temporal-difference error: δ_t = r_{t+1} + γ·V(s_{t+1}) − V(s_t) [S9, high] [S1, high]. Hierarchical predictive coding: ε_l = μ_l − g_l(μ_{l+1}), passed upward while predictions pass downward [S11, high]. Residual monitoring for shift: CUSUM C_t = max(0, C_{t−1} + ε_t − k), alarm when C_t > h. [authoring judgment]

## 16. Parameters and ranges
- dopamine prediction-error response latency | t_lat | under about 100 | ms | [S2, moderate]
- dopamine prediction-error response duration | t_dur | under about 200 | ms | [S2, moderate]
- TD discount factor | γ | 0 to 1 | dimensionless | [S9, high]
- CUSUM reference value and decision threshold for residual monitoring | k, h | set per profile (often k about 0.5 SD, h about 4 to 5 SD) | residual units | [authoring judgment]

## 17. Computational realization
A `PredictionError` object: variable, prediction (with model and version), observation (with source), form, value, units, time. RT04 (type and unit checker) refuses comparisons in incompatible units (A43). RT11 (monitor) computes errors between expected responses recorded at intervention time and observed responses, and between model predictions and outcomes, and raises reassessment or drift events. The value is typed as derived information, never as an observation (A03). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P017 ReassessmentRequired fires on nonresponse or response outside the expected window; that is a large prediction error between expected and observed response.

## 19. Executable check
Given an instance, verify variable, prediction made before observation, observation, units and times. It refuses a prediction error whose prediction was recorded after the observation, refuses incompatible units, and refuses one whose prediction has no model source.

## 20. Falsifier
For the dopamine account: if dopamine neurons responded equally to predicted and unpredicted rewards, or did not dip on omission, the TD-error interpretation would be wrong [S1, high]. For the class: if learning in a system proceeded equally whether or not outcomes deviated from prediction, prediction error would not be its teaching signal.

## 21. Competency questions
- What was predicted, what was observed, and how large is the discrepancy?
- Does the discrepancy exceed the threshold that requires reassessment?
- Is a deployed model's mean residual drifting?

## 22. Axiom bindings
- A02 State-time binding: prediction and observation carry times; the prediction must precede the observation.
- A03 Observation-state separation: the error is derived information, not an observation.
- A43 Unit compatibility: prediction and observation must have compatible units.

## 23. Source register
- S1: Schultz W, Dayan P and Montague PR, 1997, A neural substrate of prediction and reward, Science 275(5306):1593 to 1599.
- S2: Schultz W, 1998, Predictive reward signal of dopamine neurons, Journal of Neurophysiology 80(1):1 to 27.
- S3: Steinberg EE et al., 2013, A causal link between prediction errors, dopamine neurons and learning, Nature Neuroscience 16(7):966 to 973.
- S4: Raymond JL and Medina JF, 2018, Computational principles of supervised learning in the cerebellum, Annual Review of Neuroscience 41:233 to 253.
- S5: Keller GB and Mrsic-Flogel TD, 2018, Predictive processing: a canonical cortical computation, Neuron 100(2):424 to 435.
- S6: Berridge KC, 2007, The debate over dopamine's role in reward: the case for incentive salience, Psychopharmacology 191(3):391 to 431.
- S7: Pessiglione M, Seymour B, Flandin G, Dolan RJ and Frith CD, 2006, Dopamine-dependent prediction errors underpin reward-seeking behaviour in humans, Nature 442(7106):1042 to 1045.
- S8: Finlayson SG et al., 2021, The clinician and dataset shift in artificial intelligence, New England Journal of Medicine 385(3):283 to 286.
- S9: Sutton RS and Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press; chapter on temporal-difference learning.
- S10: Rescorla RA and Wagner AR, 1972, A theory of Pavlovian conditioning: variations in the effectiveness of reinforcement and nonreinforcement, in Black AH and Prokasy WF (eds), Classical Conditioning II, Appleton-Century-Crofts, pages 64 to 99.
- S11: Rao RPN and Ballard DH, 1999, Predictive coding in the visual cortex: a functional interpretation of some extra-classical receptive-field effects, Nature Neuroscience 2(1):79 to 87.

## 24. Known gaps and limitations
- Release finding: the parent Signal requires conveying information to a receiver, while the definition admits a bare "quantity"; a residual computed and never transmitted fits the definition but strains the parent.
- Wanted link (Tier 2): subclass BCSO:0708 Reward prediction error; BCSOR:003 BCSO:0703 Predictive coding, Tier 2.
- The M22 Modulatory signal link fits the dopamine realization only; cortical and cerebellar prediction errors are driver signals, not modulatory ones.
- The addiction account in field 9 is marked authoring judgment; a specific computational source (for example Redish 2004) could be added after verification.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
