---
id: BCSO:0317
label: Filter
module: M03
parent: BCSO:0003
constraints: A03, A43, A44
predicates: none
links:
  - BCSOR:001 BCSO:0029 | part of: receptor adaptation and membrane low-pass behaviour are filters within a sensor
  - BCSOR:001 BCSO:0030 | part of: a recursive filter (Kalman) is the prediction-correction core of a state estimator
  - BCSOR:111 BCSO:0107 | inhibits: a filter attenuates noise components outside the signal band
  - BCSOR:025 BCSO:0370 | contributes to: band-limiting raises signal-to-noise ratio when signal and noise occupy different bands
  - BCSOR:071 BCSO:0227 | has latency: every causal filter delays the signal it passes
  - BCSOR:117 BCSO:0228 | has quality: a first-order filter is characterized by its time constant
---
# BCSO:0317 Filter

## 1. Identity
ID BCSO:0317, label Filter, module M03 Regulation & Control, parent BCSO:0003 Component.
Definition: "A component or operation that selectively passes, attenuates or transforms signal components by frequency, feature or pattern."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
The definition admits both a material component (a receptor, an RC circuit) and an operation (a digital filter routine). The parent BCSO:0003 Component fits the first; the operation reading is a process or algorithm, see field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the input signal, the selection criterion (frequency band, feature, pattern), the transfer characteristic, and the delay introduced. Examples: ECG amplifier high-pass at 0.05 Hz and low-pass at 150 Hz [S1, high]; rapidly adapting mechanoreceptors that respond to change but not to steady pressure (high-pass) [S2, high]; a Kalman filter fusing noisy measurements with a process model [S3, high].
- Sensor BCSO:0029: transduces a quantity; filtering is one stage within or after it.
- Estimator BCSO:0030: infers a hidden state; a Kalman filter is both a filter and an estimator, and the class covers the signal-selection role.
- Noise BCSO:0107: what a filter is usually meant to remove, but a filter can also remove signal (an aggressive ST-segment distortion from a high-pass cutoff) [S1, high].
- Signal BCSO:0854: what the filter acts on.

## 4. Necessary conditions
- An input signal with components distinguishable by frequency, feature or pattern.
- Unequal treatment of those components (pass, attenuate, transform).
- A declared transfer characteristic; an operation that treats all components alike is a gain, not a filter.

## 5. Required attributes
- `input_signal_ref`, `criterion` (band, feature, pattern), `transfer` (cutoffs, order, kernel or gain matrix), `latency` or group delay, `implementation` (material, analogue, digital), `units` of input and output (A43).

## 6. Connections
- is_a BCSO:0003 Component (parent).
- part of (BCSOR:001) BCSO:0029 Sensor: receptor adaptation filters the stimulus before it is encoded [S2, high].
- part of (BCSOR:001) BCSO:0030 Estimator: the recursive filter is the estimator's update step [S3, high].
- inhibits (BCSOR:111) BCSO:0107 Noise: out-of-band components are attenuated.
- contributes to (BCSOR:025) BCSO:0370 Signal-to-noise ratio: raised only when signal and noise bands differ.
- has latency (BCSOR:071) BCSO:0227 Latency: causal filtering adds delay, which feedback loops must tolerate.
- has quality (BCSOR:117) BCSO:0228 Time constant: a first-order low-pass with time constant τ has cutoff 1/(2πτ).

## 7. Domain profile bindings
Not warranted: filter settings are recorded as device parameters (ECG bandwidth) rather than as coded concepts in any named terminology profile.

## 8. Physiological exemplar
Arterial baroreceptors respond to both the level and the rate of change of pressure, so the afferent signal emphasizes rapid changes (a high-pass component) and adapts over minutes to a sustained level [S2, high]. On the monitoring side, a diagnostic ECG recorded at 0.05 to 150 Hz preserves ST segments, whereas a higher low-frequency cutoff (as in monitoring modes) suppresses baseline wander but can distort the ST segment [S1, moderate].

## 9. Failure and pathophysiology
Wrong band: a filter that removes part of the signal creates artefact read as pathology (ST change from filter distortion) [S1, high]. Too much delay: a heavily smoothed monitor trend lags a falling blood pressure in haemorrhage [authoring judgment]. Model mismatch: a Kalman filter with a wrong process model or noise covariance diverges and reports confident wrong estimates [S3, high].

## 10. Observables and measurement
Frequency response (gain and phase against frequency), step response, group delay; for a Kalman filter the innovation sequence, which should be white with the predicted covariance [S3, high].

## 11. Temporal behaviour
Filters trade selectivity for delay: a narrower band or longer averaging window means slower response. Sensory adaptation time constants run from milliseconds (rapidly adapting mechanoreceptors) to minutes (baroreceptor resetting) [S2, high].

## 12. Clinical reasoning use
Question: has the signal I am reading been shaped by a filter, and could that shape be the finding? Ignoring filtering misreads artefact as pathology, or trusts a smoothed trend that lags the patient [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: filters are set by device configuration and signal processing, not by drugs or clinical interventions acting on them.

## 14. Non-biological realization
Low-pass and band-pass filters in signal processing, attention masks and convolution kernels in neural networks, Kalman filters in navigation and tracking [S3, high]. Mapping kind: formal for linear filters; functional for attention masks; TM0. [authoring judgment]

## 15. Mathematical representation
Linear time-invariant filter: y(t) = (h * x)(t), transfer function H(jω); first-order low-pass H(jω) = 1/(1 + jωτ), cutoff f_c = 1/(2πτ) [S3, high]. Kalman filter for x_k = A x_{k−1} + w, z_k = C x_k + v: predict x̂⁻ = A x̂, P⁻ = A P Aᵀ + Q; gain K = P⁻ Cᵀ (C P⁻ Cᵀ + R)⁻¹; update x̂ = x̂⁻ + K (z − C x̂⁻) [S3, high].

## 16. Parameters and ranges
- diagnostic ECG low-frequency cutoff, adults | f_HP_ECG | 0.05 | Hz | [S1, high]
- diagnostic ECG high-frequency cutoff, adults | f_LP_ECG | 150 | Hz | [S1, high]
- first-order cutoff frequency | f_c | 1/(2πτ) | Hz | [S3, high]

## 17. Computational realization
A `Filter` object: input reference, criterion, transfer specification, latency, implementation. RT04 (signal ingestion) applies declared filters and records them with each derived value (A44); RT05 refuses comparisons between signals filtered with incompatible settings; feedback-loop models read the filter latency into the loop delay. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. Filter latency enters P003 StrainedCompensation and P004 Decompensated indirectly: a smoothed effort or pressure channel may report a transition late, so the profile must state the filter on each named channel. [authoring judgment]

## 19. Executable check
`apply_filter(signal, spec)` returns the filtered signal with spec and latency attached. It refuses a filter whose input units are undeclared, refuses to compare a value filtered at one bandwidth with a reference derived at another, and refuses a Kalman update when the innovation covariance is not positive definite.

## 20. Falsifier
If removing a declared filter left the frequency content of the output unchanged, the component was not filtering. If a Kalman filter's innovations were persistently autocorrelated, the declared model and noise covariances are wrong for that system.

## 21. Competency questions
- Which filter shaped this signal, and what delay did it add?
- Could this apparent finding be produced by the filter?
- Is the estimator's filter consistent with its innovations?

## 22. Axiom bindings
- A03 Observation-state separation: the filtered signal is not the state.
- A43 Unit compatibility: input and output units must be declared.
- A44 Procedure dependence: filter settings are part of the measurement procedure and change interpretation.

## 23. Source register
- S1: Kligfield P et al., 2007, Recommendations for the standardization and interpretation of the electrocardiogram, Part I, Circulation 115(10):1306 to 1324, doi:10.1161/CIRCULATIONAHA.106.180200.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; sensory receptor adaptation and baroreceptor responses; page to confirm.
- S3: Kalman RE, 1960, A new approach to linear filtering and prediction problems, Journal of Basic Engineering 82(1):35 to 45, doi:10.1115/1.3662552.

## 24. Known gaps and limitations
Release finding: the definition covers both a component and an operation, but the parent BCSO:0003 Component covers only the first; a software filter is better read as a process or an algorithm (BCSO:0855, Tier 2). The overlap with Estimator BCSO:0030 for Kalman filtering is real; a profile should record the filtering and estimation roles separately. Relation wished for: "filters" from a filter to the signal it acts on (BCSOR:121 modulates is close but asserts a change of gain or set point, not band selection).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
