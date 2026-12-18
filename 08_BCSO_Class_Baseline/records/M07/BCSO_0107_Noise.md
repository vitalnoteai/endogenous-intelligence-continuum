---
id: BCSO:0107
label: Noise
module: M07
parent: Quality
constraints: A44, A58
predicates: none
links:
  - BCSOR:025 BCSO:0104 | noise is one contributor to uncertainty about the inferred quantity
  - BCSOR:027 BCSO:0244 | moderated by: the measurement procedure (averaging, filtering, probe site) changes how much noise reaches the result
---
# BCSO:0107 Noise

## 1. Identity
ID BCSO:0107, label Noise, module M07 Observation & Evidence, RC-3.0 parent Quality.
RC-3.0 definition: "Unstructured or stochastic variation that obscures the signal relevant to a declared inference or control task."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a signal or data stream relative to a declared task. Parent fits. What counts as noise depends on the task: respiratory variation in arterial pressure is noise for mean pressure and signal for fluid responsiveness. [authoring judgment]

## 3. Scope and distinctions
An instance names the signal, the task, and the variation that obscures it: "motion artefact on finger SpO2 during transport, obscuring saturation trend".
- Bias BCSO:0108: systematic deviation. Test: does averaging more readings remove it? Averaging reduces noise, not bias [S1, high].
- Uncertainty BCSO:0104: the representation of incomplete confidence; noise is one source.
- Evidence conflict BCSO:0106: material disagreement beyond declared uncertainty, not random scatter.
- Adversarial perturbation BCSO:0293: structured, adaptive disturbance by an actor; must be modelled separately from noise (A58).
- Perturbation BCSO:0061: a change to the system itself; noise affects the observation, not the state.

## 4. Necessary conditions
- A declared signal and task.
- Variation in the observation that is unstructured or stochastic relative to that task.
- The variation obscures the signal: it lowers the precision of the inference or the quality of control.

## 5. Required attributes
- `signal_ref`, `task_ref`, `magnitude` (standard deviation or power, with unit), `spectrum` or bandwidth where relevant, `source` (sensor, motion, electrical, biological), `stationarity`, `procedure_ref` (A44), `time` window (A02).

## 6. Connections
- is_a Quality (release parent, upper level).
- contributes to (BCSOR:025) BCSO:0104 Uncertainty: noisy SpO2 widens the uncertainty on oxygenation.
- moderated by (BCSOR:027) BCSO:0244 Measurement procedure: averaging time, filter settings and probe site change noise magnitude.
- Incoming: Evidence quality BCSO:0102 and Observability BCSO:0111 are moderated by it.

## 7. Domain profile bindings
Not warranted: noise is task-relative, and no external terminology codes it apart from device-specific artefact alarms.

## 8. Physiological exemplar
During transport of a bleeding patient, motion and poor peripheral perfusion produce artefact on finger pulse oximetry and on oscillometric blood pressure, so single readings scatter; pulse oximeters use signal averaging over several seconds to reduce the effect [S2, moderate]. A validated cuff device is permitted a standard deviation of differences from reference of up to 8 mmHg, which is the noise floor of a single reading [S3, moderate].

## 9. Failure and pathophysiology
Reasoning fails when one noisy reading triggers a decision (false alarm), when heavy averaging hides a real rapid change (the filter delays recognition of collapse), and when noise is assumed white and independent although it is correlated with motion or with the state itself (poor perfusion both causes noise and is the state of interest) [S2, moderate] [authoring judgment].

## 10. Observables and measurement
Noise magnitude is estimated as the standard deviation of repeated readings under a stable state, or from the residuals of a fitted signal model; signal-to-noise ratio in decibels for waveforms [S1, high].

## 11. Temporal behaviour
Noise varies on short time scales (beat to beat, seconds) compared with the clinical signal (minutes); its magnitude can change abruptly with motion, transport or electrical interference. Averaging over a window of length T reduces independent noise by a factor of about √N for N independent samples [S1, high].

## 12. Clinical reasoning use
Question: is this change real or scatter? The error from ignoring the class is chasing single readings, or alternatively dismissing a real deterioration as artefact. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: noise is a property of the observation channel, and drugs or treatments for the patient do not target it.

## 14. Non-biological realization
Quantisation and thermal noise on an industrial pressure transducer, reduced by a low-pass filter whose time constant trades noise against delay. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
y_k = h(x_k) + v_k, with v_k a zero-mean random process of variance σ_v² (often assumed Gaussian and white). Averaging N independent samples gives standard error σ_v / √N [S1, high]. In a Kalman filter, σ_v² sets the measurement noise covariance R [S4, high].

## 16. Parameters and ranges
- validated cuff device maximum standard deviation of differences | sd_max | 8 or less | mmHg | [S3, moderate]
- noise reduction from averaging N independent samples | f_avg | 1/√N | dimensionless | [S1, high]

## 17. Computational realization
A noise model attached to each sensor channel, used by RT05 (semantic validator) to decide whether a change exceeds noise before it is treated as a state change, and by estimators as the measurement noise covariance. RT11 (monitor) suppresses single-sample alarms within the noise band but keeps a raw trace. [authoring judgment]

## 18. Predicate roles
No release predicate names Noise. Predicates that compare state with targets (P001 Viable, P002 Compensated) need noise to decide whether a reading near a boundary is TRUE, FALSE or UNKNOWN, so the class is an indirect input. [authoring judgment]

## 19. Executable check
`is_real_change(series, noise_model)` refuses to classify a change smaller than k times the noise standard deviation as real, and refuses to use a noise model fitted to a different procedure or device; it also refuses to classify structured, adaptive deviation as noise when an adversarial source is declared (A58).

## 20. Falsifier
If variation labelled as noise were shown to be predictable from the state of interest (for example, scatter that tracks perfusion), it is signal for that task and the noise model is wrong.

## 21. Competency questions
- How large is the noise on this channel, and is the change I see larger?
- Does the averaging or filtering delay recognition of a real change?
- Is the variation random, or structured by the state or by an actor?

## 22. Axiom bindings
- A44 Procedure dependence: noise depends on the procedure (averaging, site, device), so the procedure is preserved.
- A58 Adversarial distinction: adaptive or strategic disturbance is modelled separately from random noise.

## 23. Source register
- S1: JCGM 200:2012, International vocabulary of metrology: basic and general concepts and associated terms (VIM), 3rd edition, entries on random and systematic measurement error and precision.
- S2: Jubran A, 2015, Pulse oximetry, Critical Care 19:272.
- S3: Stergiou GS et al., 2018, A universal standard for the validation of blood pressure measuring devices: AAMI/ESH/ISO collaboration statement, Hypertension 71(3):368 to 374.
- S4: Kalman RE, 1960, A new approach to linear filtering and prediction problems, Journal of Basic Engineering 82(1):35 to 45.

## 24. Known gaps and limitations
The √N rule is a statistical identity for independent samples, not a VIM entry; S1 is cited for the random versus systematic error distinction and the rule for its basis should be confirmed against a statistics text. The release relation set has no relation from noise to the signal or channel it affects, so the bearer is an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
