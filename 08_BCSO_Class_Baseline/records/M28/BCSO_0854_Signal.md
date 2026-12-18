---
id: BCSO:0854
label: Signal
module: M28
parent: BCSO:0017
constraints: A03, A12, A41, A44
predicates: none
links:
  - BCSOR:102 BCSO:0016 | indicator of: a signal stands in for the source state it carries information about
  - BCSOR:010 BCSO:0029 | a signal is picked up and transduced by a sensor (baroreceptor, ECG electrode, pressure transducer)
  - BCSOR:117 BCSO:0107 | has quality: every received signal carries noise, which bounds the information it can convey
  - BCSOR:014 BCSO:0031 | in a control loop the sensed signal feeds back to a controller
  - BCSOR:079 BCSO:0242 | a physical signal has a unit (mV, mmHg, impulses per second)
---
# BCSO:0854 Signal

## 1. Identity
ID BCSO:0854, label Signal, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0017 State variable, tier 1.
Release definition (RC-3.0 draft): "A time- or space-varying quantity that conveys information about a source to a receiver."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A state variable (a varying quantity) picked out by its role in a source-channel-receiver relation. Parent State variable BCSO:0017 fits the physical reading (ECG voltage, arterial pressure waveform, hormone concentration). The information-theoretic reading treats the signal as a random process whose information is a property of its statistical relation to the source; both readings are kept (fields 14, 15, 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the quantity, its domain (time, space), the source it conveys information about, the receiver, the channel and the noise. The ECG voltage conveying ventricular depolarization to a monitor, baroreceptor afferent firing conveying arterial pressure to the brainstem, and the arterial pressure waveform conveying stroke volume information to a pulse-contour algorithm are instances.
- Noise BCSO:0107: variation that conveys no information about the declared source. Test: is the variation statistically dependent on the source? The same variation can be signal for one source and noise for another (respiratory variation in the arterial waveform is noise for MAP, signal for fluid responsiveness).
- State variable BCSO:0017: the parent; a state variable becomes a signal when it is read by a receiver as evidence about a source.
- Reference signal BCSO:0028: a set-point input to a controller; RC-2.2 makes it an information content entity, not a child of this class (field 24).
- Measurement record BCSO:0097: the recorded result; the signal is the varying quantity before recording (A41).
- Indicator BCSO:0099 and Biomarker BCSO:0191: interpreted quantities used as evidence; a signal need not be interpreted clinically.
- Modulatory signal BCSO:0633 and Prediction error BCSO:0677 (Tier 1): subclasses in signalling and learning.

## 4. Necessary conditions
- A varying quantity over time or space. A constant conveys no information beyond its single value.
- A declared source whose state the quantity depends on.
- A declared receiver (sensor, controller, observer).
- Statistical dependence between quantity and source state (non-zero mutual information). Without it, the quantity is noise for that source.

## 5. Required attributes
- `quantity` with unit, `domain` (time, space), `source_ref`, `receiver_ref`, `channel` description, `bandwidth` (Hz), `sampling_rate` if digitized, `noise_model` and signal-to-noise ratio, `encoding` (amplitude, frequency, timing, concentration), `time` (A02).

## 6. Connections
- is_a BCSO:0017 State variable (release parent).
- indicator of (BCSOR:102) BCSO:0016 System state: the ECG indicates the heart's electrical state.
- sensed by (BCSOR:010) BCSO:0029 Sensor: carotid sinus baroreceptors, electrodes, transducers.
- has quality (BCSOR:117) BCSO:0107 Noise: muscle artefact, mains interference, transducer drift.
- feeds back to (BCSOR:014) BCSO:0031 Controller: baroreceptor firing to the brainstem vasomotor centre.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- Incoming: Modulatory signal BCSO:0633 and Prediction error BCSO:0677 are subclasses.

## 7. Domain profile bindings
Not warranted: signal is domain-neutral; specific physiological waveforms (ECG leads, arterial pressure) are coded in device and clinical profiles (for example IEEE 11073 nomenclature), not here.

## 8. Physiological exemplar
Baroreceptor afferents increase firing as arterial pressure rises across roughly 60 to 180 mmHg and respond more to rapid change than to steady pressure; this signal drives the baroreflex that compensates for haemorrhage [S1, high]. The surface ECG has a QRS amplitude of about 1 mV in standard limb leads [S1, high]; diagnostic ECG recording requires a bandwidth of 0.05 to 150 Hz in adults so that ST segments and QRS detail are not distorted [S2, high].

## 9. Failure and pathophysiology
Signals fail by loss (lead off, damped arterial line), by noise swamping the information (motion artefact, low perfusion on pulse oximetry), and by distortion (filters that remove ST-segment information) [S2, high]. In physiology, loss of a signal path (baroreceptor denervation, autonomic neuropathy) removes the input to compensation, so the same haemorrhage is tolerated less well [S1, high]. The reasoning failure is to treat the recorded signal as the state (A03): a flat SpO2 trace from a cold finger is a signal failure, not a measurement of saturation. [authoring judgment]

## 10. Observables and measurement
Amplitude (unit of the quantity), bandwidth (Hz), sampling rate (samples/s), signal-to-noise ratio (dB), and signal quality indices [S3, high] [S2, high]. Digitization must sample above twice the highest frequency present, or the signal must be filtered first, to avoid aliasing [S4, high].

## 11. Temporal behaviour
A signal's information is in its variation, so its time scale is set by its bandwidth: ECG detail at tens to hundreds of Hz, arterial pressure pulsatility at about 1 to 2 Hz with harmonics, hormone signals over minutes to hours [S1, high] [S2, high]. Transmission adds latency (neural conduction, filter group delay, averaging windows), which affects any control loop the signal closes. [authoring judgment]

## 12. Clinical reasoning use
Question: does this trace carry information about the state I care about, and how much? It separates a real change (a falling arterial pressure) from artefact (a damped line), and decides whether a derived value (pulse-contour stroke volume) can be trusted. Ignoring the class leads to acting on artefact, or to discarding variation (respiratory swing) that carries information about volume status. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: signals are acted on through the sensors, channels and filters that carry them; drugs that change a physiological signal (beta-blockers on heart rate) act on its source and are recorded with that source's class.

## 14. Non-biological realization
Information-theoretic signal (Shannon): a message source, encoder, noisy channel and decoder, with channel capacity setting the maximum reliable information rate [S3, high]. Engineering instances: telemetry streams, network packets, neural-network activations. Mapping kind: identity/reuse for the information-theoretic object (the physiological signal is an instance of the same mathematics); TM0 for any claim that a particular biological channel achieves capacity.

## 15. Mathematical representation
Physical reading: a function x: T → R^k (time domain T, or a spatial domain), received as y(t) = h ∗ x(t) + n(t), with h the channel impulse response and n noise [S5, high]. Information-theoretic reading: source state S, signal Y as random processes; the information Y conveys about S is the mutual information I(S; Y) = H(S) − H(S | Y) in bits [S3, high]. For a band-limited channel with bandwidth B (Hz) and additive white Gaussian noise, capacity C = B · log2(1 + P_S/P_N) bits/s (Shannon-Hartley) [S3, high]. Signal-to-noise ratio SNR_dB = 10 · log10(P_S/P_N). Sampling theorem: a signal band-limited to f_max is fully determined by samples at f_s > 2 f_max [S4, high]. A quantity with I(S; Y) = 0 for the declared source is noise for that source, which is the formal test in field 3. [authoring judgment]

## 16. Parameters and ranges
- diagnostic ECG bandwidth, adults | B_ECG | 0.05 to 150 | Hz | [S2, high]
- QRS amplitude in standard limb leads | A_QRS | about 1 | mV | [S1, high]
- baroreceptor operating pressure range | P_baro | about 60 to 180 | mmHg | [S1, high]
- minimum sampling rate for a band-limited signal | f_s | above 2 f_max | samples/s | [S4, high]
- Shannon capacity of a channel with B = 150 Hz and SNR 30 dB | C_example | about 1495 | bits/s | [authoring judgment]

## 17. Computational realization
A `Signal` stream `{quantity, unit, source_ref, receiver_ref, sampling_rate, bandwidth, filter_chain[], noise_model, quality_index, timestamps}`. RT04 (type and unit checker) refuses arithmetic across signals with incompatible units or sampling clocks without resampling; RT05 (semantic validator) refuses a derived value (stroke volume, heart rate) from a signal segment whose quality index is below the profile floor, returning UNKNOWN (A12); RT11 (monitor) separates signal loss from state change before raising alarms; RT06 (event-sourced state store) keeps the filter chain with the data so that procedure dependence is preserved (A44). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Signal in its source basis; signals supply the evidence that P006 EvidenceSufficient judges, without being a predicate argument themselves.

## 19. Executable check
`validate_signal(s)` refuses a signal with no declared source or receiver, a sampling rate at or below twice the declared bandwidth, or a missing unit; `derive(s, feature)` refuses to compute a clinical feature from a segment below the quality floor and returns UNKNOWN instead.

## 20. Falsifier
If a declared signal's variations were statistically independent of the declared source state across the operating range (zero mutual information, for example baroreceptor firing unchanged as arterial pressure varied), the quantity is not a signal of that source.

## 21. Competency questions
- What source does this waveform carry information about, and how much, given its noise?
- Is a change in the trace a change in the state or a failure of the signal path?
- Is the sampling and filtering adequate for the feature being derived?

## 22. Axiom bindings
- A03 Observation-state separation: the signal is evidence of the source state, not the state.
- A12 Uncertainty explicitness: low-quality signal yields UNKNOWN, not a normal value.
- A41 Observation act/result separation: the signal, the act of recording it, and the resulting record are distinct.
- A44 Procedure dependence: filter and sampling settings change the result and are kept.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on the normal electrocardiogram and nervous regulation of the circulation (baroreceptors); chapter/page to confirm.
- S2: Kligfield P, Gettes LS, Bailey JJ et al., 2007, Recommendations for the standardization and interpretation of the electrocardiogram, Part I: the electrocardiogram and its technology, Circulation 115(10):1306 to 1324.
- S3: Shannon CE, 1948, A mathematical theory of communication, Bell System Technical Journal 27:379 to 423 and 623 to 656.
- S4: Shannon CE, 1949, Communication in the presence of noise, Proceedings of the IRE 37(1):10 to 21.
- S5: Oppenheim AV, Willsky AS and Nawab SH, 1997, Signals and Systems, 2nd edition, Prentice Hall; chapters on linear time-invariant systems; page to confirm.

## 24. Known gaps and limitations
Release finding: the why_needed note says Signal is the general parent of Reference signal BCSO:0028, but RC-2.2 gives BCSO:0028 the parent Information content entity, and overrides do not change it; either an override should reparent BCSO:0028 or the note should be corrected. Parent State variable fits the physical reading; the Shannon reading is of a random process whose information content is relational, which State variable does not express. The definition says "conveys information to a receiver", which makes signalhood relative to a declared source and receiver; profiles must declare both. Wanted relation: "conveys information about" from signal to source with a quantity (mutual information); BCSOR:102 indicator of is the nearest fit. Capacity value in field 16 is computed: 150 · log2(1001) ≈ 1495 bits/s.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
