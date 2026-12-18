---
id: BCSO:0370
label: Signal-to-noise ratio
module: M07
parent: BCSO:0240
constraints: A34, A42, A43, A44
predicates: none
links:
  - BCSOR:117 BCSO:0858 | quality of: SNR is stated for a declared signal on a declared channel
  - BCSOR:025 BCSO:0111 | SNR contributes to observability: a state is only as observable as the SNR of the channel carrying it
  - BCSOR:025 BCSO:0246 | SNR contributes to the detection limit, which is set where signal can be told from noise
  - BCSOR:027 BCSO:0244 | moderated by: the measurement procedure (averaging, filtering, probe site, gain) changes SNR
---
# BCSO:0370 Signal-to-noise ratio

## 1. Identity
ID BCSO:0370, label Signal-to-noise ratio, module M07 Observation & Evidence, release parent BCSO:0240 Quantity kind, tier 2.
Release definition (RC-3.0 draft): "The ratio of signal power or variance to noise power or variance for a declared signal and channel."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quantity kind: a dimensionless ratio, often expressed in decibels. Parent Quantity kind fits. A particular SNR value is a quantity value of this kind for a named signal and channel. [authoring judgment]

## 3. Scope and distinctions
An instance names the signal, the channel, the noise definition, the bandwidth or window, and the value: "SNR of the photoplethysmographic pulse on a finger probe in a vasoconstricted patient, 6 dB over a 4-second window".
- Noise BCSO:0107: the obscuring variation; SNR is the ratio of signal to it.
- Measurement uncertainty BCSO:0245: the dispersion attributed to a result; SNR is a channel property that partly determines it.
- Detection limit BCSO:0246: the lowest detectable level, set by a chosen SNR or noise multiple.
- Observability BCSO:0111: whether a state can be inferred; SNR is one quantitative contributor.
- Signal BCSO:0854 (Tier 1): the quantity carrying information.

## 4. Necessary conditions
- A declared signal and a declared channel.
- A declared noise definition (what counts as noise for the task).
- Power or variance of each over a declared bandwidth or window.

## 5. Required attributes
- `signal_ref`, `channel_ref`, `noise_definition`, `bandwidth` or `window`, `value`, `scale` (linear power ratio, amplitude ratio, dB; A34), `procedure_ref` (A44), `time`.

## 6. Connections
- is_a BCSO:0240 Quantity kind (release parent).
- quality of (BCSOR:117) BCSO:0858 Communication channel.
- contributes to (BCSOR:025) BCSO:0111 Observability.
- contributes to (BCSOR:025) BCSO:0246 Detection limit.
- moderated by (BCSOR:027) BCSO:0244 Measurement procedure.
- Incoming: Driver signal BCSO:0640 and Phasic signalling BCSO:0649 declare it as a quality.

## 7. Domain profile bindings
Not warranted: SNR is a general engineering quantity; device standards state it per modality, and no clinical terminology codes it.

## 8. Physiological exemplar
Pulse oximetry depends on the small pulsatile component of light absorption; in a vasoconstricted shocked patient on noradrenaline, low peripheral perfusion shrinks this signal while motion adds noise, so readings become unreliable or drop out [S1, moderate]. A central probe site or signal averaging raises SNR at the cost of delay [S1, moderate].

## 9. Failure and pathophysiology
Reasoning fails when a low-SNR reading is acted on as if precise, when a device's quality index (which approximates SNR) is ignored, and when a real fall in signal (loss of perfusion) is misread as noise because SNR falls with it [S1, moderate] [authoring judgment].

## 10. Observables and measurement
Signal power from the band containing the signal and noise power from residuals or from a signal-free band; reported as ratio or in decibels; many devices expose a quality or perfusion index as a proxy [S1, moderate] [S2, high].

## 11. Temporal behaviour
SNR changes within seconds with motion and perfusion; averaging over N independent samples raises power SNR by a factor of about N at the cost of a delay proportional to the window [S2, high].

## 12. Clinical reasoning use
Question: is the signal on this channel strong enough relative to its noise to trust a change? Ignoring SNR leads to chasing noisy readings or, worse, trusting a monitor that has lost the signal. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: SNR is a property of a measurement channel; patient-directed drugs change it only indirectly through perfusion, which other classes cover.

## 14. Non-biological realization
Detection fidelity of a sensor or of a stochastic gradient estimate: the ratio of the mean gradient's squared norm to its variance governs whether an update points the right way; batch size raises it [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
SNR = P_signal / P_noise = σ_s² / σ_n²; in decibels SNR_dB = 10 log10(P_signal / P_noise) = 20 log10(A_signal / A_noise) for amplitudes. Channel capacity (Shannon-Hartley) C = B log2(1 + SNR) bits per second for bandwidth B with Gaussian noise [S2, high].

## 16. Parameters and ranges
- SNR in decibels from power ratio | SNR_dB | 10 log10(P_signal / P_noise) | dB | [S2, high]
- channel capacity for bandwidth B with Gaussian noise | C | B log2(1 + SNR) | bit/s | [S2, high]

## 17. Computational realization
An `SNR` estimate attached to each sensor channel in RT11 (monitor), computed over a sliding window; RT05 (semantic validator) refuses to treat a change as real when channel SNR is below the profile floor and marks the value UNKNOWN; RT04 (type and unit checker) refuses to compare dB and linear ratios without conversion. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Signal-to-noise ratio; it governs whether channel inputs to P001 Viable and P002 Compensated are trustworthy rather than being an argument.

## 19. Executable check
`snr(channel, window)` refuses when signal or noise definitions are missing, refuses to mix power and amplitude ratios in dB without the matching factor (10 or 20), and refuses to report a value without the window or bandwidth.

## 20. Falsifier
If error rates of decisions on a channel did not vary with measured SNR across its observed range, SNR is not the limiting quantity for that task.

## 21. Competency questions
- What is the SNR on this channel now, and is it above the floor for this decision?
- What would raise it, and at what cost in delay?
- Is a fall in SNR from noise rising or signal falling?

## 22. Axiom bindings
- A34 Semantic determinacy: the ratio's scale (linear, dB) must be declared.
- A42 Measurement determinacy: SNR declares its quantity kind and window.
- A43 Unit compatibility: dB and linear values must not be compared unconverted.
- A44 Procedure dependence: SNR depends on probe site, filtering and averaging.

## 23. Source register
- S1: Jubran A, 2015, Pulse oximetry, Critical Care 19:272.
- S2: Shannon CE, 1948, A mathematical theory of communication, Bell System Technical Journal 27(3):379 to 423 and 27(4):623 to 656.

## 24. Known gaps and limitations
Release finding: the definition allows power or variance but says nothing about amplitude ratios, which are common in practice and differ by a factor of 2 in dB; records must declare which. The averaging factor in field 11 is a statistical identity for independent noise; S2 is cited for the general framework. No release relation goes from SNR to Noise BCSO:0107 ("defined over"), so the noise definition is an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
