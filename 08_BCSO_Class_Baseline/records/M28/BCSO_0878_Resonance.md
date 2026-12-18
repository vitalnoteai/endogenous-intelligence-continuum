---
id: BCSO:0878
label: Resonance
module: M28
parent: BCSO:0280
constraints: A02, A31, A43, A56
predicates: none
links:
  - BCSOR:117 BCSO:0317 | quality of: a resonant system acts as a band-pass filter, amplifying inputs near its natural frequency and attenuating others
  - BCSOR:025 BCSO:0470 | frequency-selective amplification contributes to phase- and frequency-dependent responsiveness: the same input produces a larger response when its timing matches the system's own rhythm
  - BCSOR:019 BCSO:0061 | perturbed by: resonance appears only under a periodic perturbation; its amplitude peaks when the driving frequency approaches the natural frequency
  - BCSOR:103 BCSO:0666 | is about: pulsatile signalling exploits frequency selectivity, so hormone pulse frequency, not only amount, determines the response
  - BCSOR:098 BCSO:0288 | resonance is a hazard where an oscillating input can be amplified into damage (arterial pressure monitoring overshoot, mechanical vibration, pathological neural synchrony)
  - BCSOR:066 BCSO:0213 | has boundary condition: a sharp resonance requires low damping and approximate linearity; strongly damped or nonlinear systems show broad or distorted peaks and subharmonic responses
---
# BCSO:0878 Resonance

## 1. Identity
ID BCSO:0878, label Resonance, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0280 Emergent property, tier 3.
Release definition (RC-3.0 draft): "Frequency-selective amplification of a system's response when driven near its natural frequency."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A property of a driven system: how its steady-state response amplitude depends on the frequency of the input. Parent Emergent property BCSO:0280 fits in the sense that resonance arises from the interaction of storage and restoring elements (mass and spring, compliance and inertance, capacitance and inductance) rather than from any one of them; it is nonetheless a standard, reducible linear-system property, so "emergent" is a loose fit (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the input and output variables, the natural (or resonant) frequency, the damping ratio or quality factor Q, and the peak gain. The pressure-monitoring catheter-transducer system, the respiratory system's mechanical resonant frequency, frequency-selective responses of a hormone axis to pulse frequency, and an electrical tuned circuit are instances.
Confusable classes:
- Synchronization BCSO:0870 and Entrainment BCSO:0466: an autonomous oscillator locks its phase and frequency to a drive; resonance needs no autonomous oscillation, only a damped restoring system, and produces amplitude gain rather than phase locking.
- Oscillation BCSO:0467: the behaviour; resonance is the frequency-selective amplification of a driven oscillation.
- Phase-dependent responsiveness BCSO:0470: dependence on phase within a cycle; resonance is dependence on frequency.
- Filter BCSO:0317: the functional role; a resonant system is a band-pass filter, but filters can be non-resonant.
- Positive feedback BCSO:0036: amplification by loop gain regardless of frequency; resonance is selective.
- Stochastic resonance: a different phenomenon (noise improving detection of a subthreshold signal); not this class unless the frequency selectivity is declared.

## 4. Necessary conditions
- A system with at least two energy-storage or state elements producing a restoring tendency (a second-order or higher dynamic).
- A periodic input.
- A response amplitude that peaks at a frequency band rather than falling monotonically with frequency; damping low enough for a peak to exist (damping ratio below about 0.707 for a second-order system).

## 5. Required attributes
- `system_ref`, `input_variable`, `output_variable`, `natural_frequency` f_n (Hz) or ω_n (rad/s), `damping_ratio` ζ or `quality_factor` Q, `peak_gain`, `bandwidth`, `linearity_range`, `measurement_method` (frequency sweep, step response, flush test), `time` index when properties change (A02).

## 6. Connections
- is_a BCSO:0280 Emergent property (release parent; loose fit, see field 2).
- quality of (BCSOR:117) BCSO:0317 Filter: band-pass behaviour.
- contributes to (BCSOR:025) BCSO:0470 Phase-dependent responsiveness.
- perturbed by (BCSOR:019) BCSO:0061 Perturbation: periodic drive.
- is about (BCSOR:103) BCSO:0666 Pulsatile signalling: frequency decoding.
- has hazard (BCSOR:098) BCSO:0288 Hazard: amplified oscillations.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: low damping and approximate linearity.
- Incoming (named in a Tier 2 record): Synchronization BCSO:0870 cites resonance as its contrast class.

## 7. Domain profile bindings
Not warranted: resonance is a domain-neutral dynamic property; device-specific frequency responses are specified in equipment standards within a monitoring profile, not coded at this class.

## 8. Physiological exemplar
Invasive arterial pressure monitoring, used in the shock exemplar to titrate noradrenaline to a mean arterial pressure target: the catheter-tubing-transducer system is a second-order mechanical system whose natural frequency and damping determine whether the displayed waveform overshoots (underdamping, falsely high systolic pressure) or is blunted (overdamping, falsely low systolic pressure); mean pressure is comparatively robust to both, which is one reason mean arterial pressure is the titration target [S1, high] [S2, moderate]. Damping and natural frequency are checked at the bedside with the fast-flush (square-wave) test [S2, moderate]. Endocrine frequency decoding: the response of the gonadotrope to GnRH depends on pulse frequency, so continuous (non-pulsatile) GnRH agonist exposure suppresses gonadotropin secretion while pulsatile delivery stimulates it [S3, high]. Respiratory mechanics: the resonant frequency of the respiratory system measured by forced oscillation technique is typically around 10 Hz in healthy adults and is shifted upward in obstructive disease [S4, moderate].

## 9. Failure and pathophysiology
Measurement failure: an underdamped arterial line overestimates systolic pressure and may prompt unnecessary reduction of vasopressor support, while an overdamped line (clot, air bubble, kinked tubing) underestimates it and may prompt escalation; mean pressure and the flush test distinguish them [S2, moderate] [authoring judgment]. Pathological amplification: excessive synchrony in the basal ganglia beta band accompanies parkinsonian motor signs, and mechanical resonance damages structures in engineering settings [S5, moderate] [authoring judgment]. Reasoning failure: calling any amplified response resonance without showing frequency selectivity. [authoring judgment]

## 10. Observables and measurement
Frequency response by sweeping input frequency and recording output amplitude and phase (Bode plot), giving f_n, peak gain and bandwidth; step or impulse response giving damping from overshoot and ringing; the fast-flush test for pressure monitoring systems; forced oscillation technique for respiratory impedance [S1, high] [S2, moderate] [S4, moderate].

## 11. Temporal behaviour
The response reaches steady amplitude after a transient lasting of the order of Q cycles; at low damping the build-up is slow and large. System properties change when the medium changes (air bubbles, clot, tubing length in a pressure line; airway calibre in respiratory mechanics), so natural frequency and damping are time-indexed (A02) [S2, moderate] [S4, moderate].

## 12. Clinical reasoning use
Question: does this system amplify inputs at some frequencies, and is the signal I am reading distorted by that? It governs the trustworthiness of waveform measurements and explains why pulse frequency, not only amount, matters in hormone signalling and in some stimulation therapies. Ignoring it turns an artefact of the measuring system into a physiological finding. [authoring judgment]

## 13. Intervention and pharmacological evidence
Continuous (non-pulsatile) GnRH agonist administration down-regulates pituitary gonadotropin secretion and is used therapeutically for that purpose, whereas pulsatile administration stimulates it: the response depends on the frequency of exposure, not only the dose [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
Band-pass and notch filters, tuned circuits, mechanical structures with resonant modes, and vulnerability of a control system to periodic adversarial inputs at its resonant frequency [authoring judgment]. Mapping kind: identity/reuse for physical and electrical resonance (the same second-order dynamics); functional for frequency-selective responses of signalling systems, whose mechanism is kinetic rather than mechanical, TM0 until the frequency response is measured in the target system.

## 15. Mathematical representation
Driven damped harmonic oscillator: ẍ + 2·ζ·ω_n·ẋ + ω_n²·x = (F0/m)·cos(ω·t); steady-state amplitude A(ω) = (F0/m)/√((ω_n² − ω²)² + (2·ζ·ω_n·ω)²) [S6, high]. Amplitude peaks at ω_peak = ω_n·√(1 − 2·ζ²) for ζ < 1/√2; no peak exists for larger ζ [S6, high]. Quality factor Q = 1/(2·ζ); peak gain at resonance ≈ Q for small ζ; bandwidth at half power ≈ f_n/Q [S6, high]. Natural frequency f_n = ω_n/(2π). Transfer function H(s) = ω_n²/(s² + 2·ζ·ω_n·s + ω_n²) [S6, high].

## 16. Parameters and ranges
- damping ratio above which no amplitude peak exists | zeta_crit | about 0.707 (1/√2) | dimensionless | [S6, high]
- quality factor from damping ratio | Q_factor | 1/(2·ζ) | dimensionless | [S6, high]
- resonant frequency of the respiratory system, healthy adults (forced oscillation) | f_res_resp | about 10 | Hz | [S4, moderate]
- steady-state amplitude of a driven damped oscillator | A_omega | (F0/m)/√((ω_n² − ω²)² + (2·ζ·ω_n·ω)²) | same unit as x | [S6, high]

## 17. Computational realization
A `ResonanceProfile` `{system_ref, input_variable, output_variable, f_n, zeta, Q, peak_gain, bandwidth, linearity_range, time}` attached to measurement chains and to driven physiological models. RT04 (type and unit checker) keeps Hz and rad/s apart and refuses a damping ratio outside 0 to 1 being treated as underdamped; RT05 (semantic validator) refuses interpreting a systolic pressure from a monitoring system whose declared damping is out of range, and refuses calling an amplification resonance without a frequency response; RT11 (monitor) flags waveform ringing consistent with underdamping. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Resonance in its source basis; its effect on measurement trust reaches P006 EvidenceSufficient through measurement validity classes, not directly.

## 19. Executable check
`check_resonance(r)` refuses an instance with no declared input and output variables, a claimed resonant peak with damping ratio above 1/√2, frequency given without a unit (Hz versus rad/s), and a clinical waveform measurement interpreted as physiological when the system's damping or natural frequency is outside the declared acceptable range.

## 20. Falsifier
If a system declared resonant showed a response amplitude that fell monotonically with input frequency (no peak) under careful frequency sweep, or if the measured peak frequency differed substantially from ω_n·√(1 − 2·ζ²) for a system verified to be linear and second order, the record's representation would be wrong.

## 21. Competency questions
- Does this measurement chain amplify or blunt the waveform it reports, and at what frequency?
- Does this system respond to the frequency of an input, not only its magnitude?
- Is an observed amplification frequency-selective, or is it broadband gain?

## 22. Axiom bindings
- A02 State-time binding: natural frequency and damping are time-indexed system properties, not constants of the patient.
- A31 Boundary-condition obligation: low damping and approximate linearity are stated as conditions.
- A43 Unit compatibility: Hz and rad/s are not mixed; damping ratio and Q are distinct.
- A56 Regime awareness: underdamped, critically damped and overdamped regimes behave qualitatively differently.

## 23. Source register
- S1: Nichols WW, O'Rourke MF and Vlachopoulos C (eds), 2011, McDonald's Blood Flow in Arteries, 6th edition, Hodder Arnold; chapters on pressure measurement and the frequency response of catheter-manometer systems; page to confirm.
- S2: Marino PL, 2014, Marino's The ICU Book, 4th edition, Lippincott Williams and Wilkins; chapter on arterial blood pressure monitoring (damping and the fast-flush test); edition and page to confirm.
- S3: Belchetz PE, Plant TM, Nakai Y, Keogh EJ and Knobil E, 1978, Hypophysial responses to continuous and intermittent delivery of hypothalamic gonadotropin-releasing hormone, Science 202(4368):631 to 633.
- S4: Oostveen E, MacLeod D, Lorino H, Farré R, Hantos Z, Desager K and Marchal F, 2003, The forced oscillation technique in clinical practice: methodology, recommendations and future developments, European Respiratory Journal 22(6):1026 to 1041.
- S5: Brown P, 2003, Oscillatory nature of human basal ganglia activity: relationship to the pathophysiology of Parkinson's disease, Movement Disorders 18(4):357 to 363.
- S6: Ogata K, 2010, Modern Control Engineering, 5th edition, Prentice Hall; chapter on transient and frequency response of second-order systems; page to confirm.

## 24. Known gaps and limitations
Release finding: the parent Emergent property BCSO:0280 is a loose fit. Resonance in a linear second-order system is fully reducible to its parameters, which is the opposite of the "not reducible to a single component" wording of Emergent property; a parent such as System quality or Response function BCSO:0314 would fit better. The definition speaks of "natural frequency", which in a damped system differs from the frequency of peak amplitude (ω_n·√(1 − 2·ζ²)); the record states the distinction. Frequency decoding in endocrine systems (field 8, S3) is frequency-selective but not a mechanical resonance; the mapping is functional. The respiratory resonant frequency figure is a typical value from a methods review and is graded moderate. Wanted relation: "amplifies / amplified by" with a frequency band argument; BCSOR:117 quality of Filter is the nearest fit.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
