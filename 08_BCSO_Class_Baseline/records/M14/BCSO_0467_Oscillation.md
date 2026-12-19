---
id: BCSO:0467
label: Oscillation
module: M14
parent: BCSO:0014
constraints: A02, A44, A53
predicates: none
links:
  - BCSOR:007 BCSO:0017 | has state variable: an oscillation is the repetitive variation of a named state variable
  - BCSOR:002 BCSO:0001 | process of: an oscillation occurs in a declared system
  - BCSOR:117 BCSO:0319 | has quality: physiological oscillations such as respiratory sinus arrhythmia are forms of regulated variability
---
# BCSO:0467 Oscillation

## 1. Identity
ID BCSO:0467, label Oscillation, module M14 Temporal Semantics, release parent BCSO:0014 Process, tier 2.
Release definition (RC-3.0 draft): "A process in which a state variable varies repetitively about a central value, characterised by period, amplitude and oscillation phase."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process. Parent Process fits. Oscillations may be self-sustained (endogenous rhythm), forced by a periodic input, or damped after a perturbation. [authoring judgment]

## 3. Scope and distinctions
An instance names the variable, the system, the period, amplitude and phase reference, and the source: "heart rate rising in inspiration and falling in expiration at the breathing frequency (respiratory sinus arrhythmia)".
- Endogenous rhythm BCSO:0465 (Tier 2): a self-sustained subtype.
- Trend BCSO:0223: non-repetitive change.
- Noise BCSO:0107: unstructured variation; an oscillation has a period.
- Phase BCSO:0229: a stage of a process; Oscillation phase BCSO:0468 is a position within a cycle.
- Regulated variability BCSO:0319 (Tier 2): a quality of which oscillations are one form.
- Limit cycle BCSO:0506 (Tier 2): the dynamical object behind self-sustained oscillation.

## 4. Necessary conditions
- A declared state variable.
- Repeated excursions about a central value.
- A characteristic period (exact or approximate), amplitude and phase.

## 5. Required attributes
- `variable_ref`, `system_ref`, `period` or frequency, `amplitude`, `phase_reference`, `source` (endogenous, forced, damped), `window` (A02), `procedure_ref` (A44), `scale` (A53).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- has state variable (BCSOR:007) BCSO:0017 State variable.
- process of (BCSOR:002) BCSO:0001 System.
- has quality (BCSOR:117) BCSO:0319 Regulated variability.
- Incoming: Oscillation phase BCSO:0468 is a quality of it.

## 7. Domain profile bindings
Not warranted: oscillation is a general dynamical concept; clinical profiles code specific rhythms and waveforms, not oscillation itself.

## 8. Physiological exemplar
Respiratory sinus arrhythmia: heart rate oscillates at the breathing frequency, its amplitude rising with deeper and slower breathing, mediated mainly by vagal modulation [S1, high]. Its power falls in the high-frequency band of heart rate variability, 0.15 to 0.4 Hz, while slower oscillations near 0.1 Hz (low-frequency band, 0.04 to 0.15 Hz) relate to baroreflex activity [S2, high]. In haemorrhage, respiratory variation in arterial pulse pressure grows with hypovolaemia in ventilated patients [authoring judgment].

## 9. Failure and pathophysiology
Loss of normal oscillation (reduced heart rate variability after myocardial infarction and in diabetic autonomic neuropathy) and pathological oscillation (periodic breathing such as Cheyne-Stokes, tremor) both carry information. Reasoning fails when oscillation is averaged away as noise or when an oscillating variable is sampled at a rate that aliases it [S2, high] [authoring judgment].

## 10. Observables and measurement
Period or frequency, amplitude and phase from time-domain or spectral analysis; sampling must exceed twice the highest frequency of interest; for heart rate variability, standardized recording lengths of 5 minutes or 24 hours [S2, high].

## 11. Temporal behaviour
Physiological oscillations span seconds (cardiac, respiratory), about 10 seconds (Mayer waves near 0.1 Hz), hours (ultradian hormone pulses) and days (circadian) [S2, high] [authoring judgment].

## 12. Clinical reasoning use
Question: is this variation periodic, and what does its period, amplitude and loss tell me? Ignoring the class discards information (respiratory variation as a fluid-responsiveness signal, loss of heart rate variability as a sign of autonomic failure). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: oscillation as a general process class is not itself a target; specific rhythms and their modulators carry the intervention evidence in their own records.

## 14. Non-biological realization
Clock signals in digital circuits, periodic training schedules (cyclical learning rates), and oscillatory activity in recurrent models [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
x(t) = x̄ + A(t) cos(ωt + φ(t)) + r(t), period T = 2π/ω; spectral power S(f) concentrated near f = 1/T. Damped: A(t) = A_0 e^{−t/τ}. Self-sustained: a limit cycle of dx/dt = f(x). Forced: x driven at the input frequency [S2, high] [authoring judgment].

## 16. Parameters and ranges
- HRV high-frequency band (respiratory sinus arrhythmia) | f_HF | 0.15 to 0.4 | Hz | [S2, high]
- HRV low-frequency band | f_LF | 0.04 to 0.15 | Hz | [S2, high]

## 17. Computational realization
An `Oscillation` descriptor `{variable_ref, f, A, phase_ref, source, window}` produced by RT11 (monitor) spectral or cycle detection; RT04 (type and unit checker) refuses frequency analysis when the sampling rate is below twice the declared band; RT07 (reasoning engine) uses amplitude changes as evidence when the profile defines them. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Oscillation; oscillation descriptors are inputs to profile-specific channels, not predicate arguments.

## 19. Executable check
`detect_oscillation(series)` refuses series shorter than several periods of the target frequency, refuses sampling below the Nyquist rate for the band, and refuses to label variation an oscillation when no spectral peak or repeated cycle exceeds the noise floor.

## 20. Falsifier
If the variation showed no consistent period across cycles and no spectral concentration, it is not an oscillation and the descriptor is wrong.

## 21. Competency questions
- Is this variable oscillating, at what period and amplitude?
- Is the oscillation endogenous, forced or damped?
- Has a normal oscillation been lost?

## 22. Axiom bindings
- A02 State-time binding: oscillation is defined over a time window.
- A44 Procedure dependence: sampling rate and window length change what is detected.
- A53 Scale binding: cellular and organism oscillations are stated at their scale.

## 23. Source register
- S1: Hirsch JA and Bishop B, 1981, Respiratory sinus arrhythmia in humans: how breathing pattern modulates heart rate, American Journal of Physiology 241(4):H620 to H629.
- S2: Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology, 1996, Heart rate variability: standards of measurement, physiological interpretation, and clinical use, Circulation 93(5):1043 to 1065.

## 24. Known gaps and limitations
Release finding: the definition includes "characterised by ... oscillation phase", which makes the parent class depend on its own Tier 2 quantity kind; fine, but the link from oscillation to its phase is "quality of", while BCSO:0468's parent is Quantity kind, a mismatch in the release. Having Regulated variability as a quality of a process stretches BCSOR:117, whose domain includes process. The pulse pressure variation remark in field 8 relies on the Predictive indicator record's source.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
