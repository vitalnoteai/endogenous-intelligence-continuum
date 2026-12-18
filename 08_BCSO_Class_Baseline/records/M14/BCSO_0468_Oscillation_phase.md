---
id: BCSO:0468
label: Oscillation phase
module: M14
parent: BCSO:0240
constraints: A02, A34, A42, A43
predicates: none
links:
  - BCSOR:117 BCSO:0467 | quality of: an oscillation phase is the position within a cycle of a declared oscillation
  - BCSOR:079 BCSO:0242 | has unit: phase is stated in radians, degrees, fraction of cycle or circadian hours
  - BCSOR:102 BCSO:0097 | indicated by: circadian phase is indicated by measurement records of a phase marker such as dim-light melatonin onset
---
# BCSO:0468 Oscillation phase

## 1. Identity
ID BCSO:0468, label Oscillation phase, module M14 Temporal Semantics, release parent BCSO:0240 Quantity kind, tier 2.
Release definition (RC-3.0 draft): "The position within one cycle of an oscillation, expressed as an angle or fraction of the period at a given time."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quantity kind (a circular, dimensionless quantity). Parent Quantity kind fits for the kind; a particular phase at time t is a quantity value. Phase is circular: 359° and 1° are 2° apart. [authoring judgment]

## 3. Scope and distinctions
An instance names the oscillation, the reference point (phase zero), the unit and the time: "circadian phase of 22:00 clock time for dim-light melatonin onset (phase zero) in a patient, measured on day 3".
- Phase BCSO:0229: a stage of a process or lifecycle (an interval); oscillation phase is a position within a repeating cycle. The release notes this homonym explicitly.
- Critical period BCSO:0463: a developmental interval, not a cycle position.
- Time constant BCSO:0228 and Latency BCSO:0227: durations, not positions.
- Phase angle of entrainment: the difference between an oscillator's phase and its zeitgeber's phase, a derived quantity of this kind.

## 4. Necessary conditions
- A declared oscillation with a period.
- A declared reference event defining phase zero.
- A time at which the position is stated.

## 5. Required attributes
- `oscillation_ref`, `reference_event` (phase zero), `unit` (rad, degree, cycle fraction, circadian hour), `value`, `time` (A02), `estimation_method` and uncertainty.

## 6. Connections
- is_a BCSO:0240 Quantity kind (release parent).
- quality of (BCSOR:117) BCSO:0467 Oscillation.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- indicated by (BCSOR:102) BCSO:0097 Measurement record.
- Incoming: Phase-dependent responsiveness BCSO:0470 is moderated by it.

## 7. Domain profile bindings
Not warranted: phase is a general quantity; the SI treats plane angle in radians, and no clinical terminology codes oscillation phase as such.

## 8. Physiological exemplar
Circadian phase is commonly measured by dim-light melatonin onset, the time at which evening salivary or plasma melatonin rises above a threshold under dim light [S1, high]. Within the cardiac cycle, phase is referenced to the R wave of the ECG; synchronized cardioversion times the shock to the R wave to avoid the vulnerable period of repolarization [authoring judgment].

## 9. Failure and pathophysiology
Reasoning fails when phase is confused with clock time in a shifted person (night-shift worker whose biological night is during the day), when circular values are averaged linearly (mean of 23:00 and 01:00 is not 12:00), and when phase zero is not declared so values cannot be compared [authoring judgment].

## 10. Observables and measurement
A marker event (melatonin onset, core temperature minimum, R wave, inspiration onset) defines phase zero; phase at time t is (t − t_0)/T of the cycle; circular statistics give mean phase and dispersion [S1, high] [S2, high].

## 11. Temporal behaviour
Phase advances at 2π per period; it shifts when the oscillator is perturbed (phase advance or delay) and drifts when free-running [S2, high].

## 12. Clinical reasoning use
Question: where in the cycle is this person or organ now? Timing of light, drugs, sampling and shocks depends on phase, not clock time. Ignoring the class times interventions to the wall clock in patients whose internal phase differs. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: phase is a quantity kind; interventions timed by phase are covered in Phase response curve and Phase-dependent responsiveness.

## 14. Non-biological realization
Phase of a clock signal or carrier in communications (phase-shift keying), and positional encodings in sequence models built from sinusoids [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
φ(t) = 2π · ((t − t_0) / T mod 1), φ ∈ [0, 2π). Circular mean of phases φ_i: φ̄ = atan2(Σ sin φ_i, Σ cos φ_i); resultant length R = |Σ e^{iφ_i}| / n measures concentration [S2, high].

## 16. Parameters and ranges
- phase range per cycle | phi | 0 to 2π | rad | [S2, high]
- circadian phase expressed in circadian hours | phi_circ | 0 to 24 | h (circadian time) | [S2, high]

## 17. Computational realization
A circular `Phase` value type `{oscillation_ref, reference_event, unit, value, t, uncertainty}`. RT04 (type and unit checker) refuses linear arithmetic on phase and converts units; RT05 (semantic validator) refuses comparison of phases with different reference events. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Oscillation phase; it is an attribute used by timing rules rather than a predicate argument.

## 19. Executable check
`phase(oscillation, t)` refuses when no reference event or period is declared, refuses linear averaging of phase values, and refuses values outside one cycle without wrapping.

## 20. Falsifier
If responses and marker timings were equally well predicted by clock time as by estimated phase in shifted or free-running individuals, phase would not be carrying separate information.

## 21. Competency questions
- What is this person's circadian phase, by which marker?
- How far apart in phase are two events, using circular difference?
- What phase zero is this value relative to?

## 22. Axiom bindings
- A02 State-time binding: a phase is stated at a time.
- A34 Semantic determinacy: unit and reference event are required.
- A42 Measurement determinacy: phase declares its quantity kind and unit.
- A43 Unit compatibility: radians, degrees and circadian hours are converted before comparison.

## 23. Source register
- S1: Lewy AJ and Sack RL, 1989, The dim light melatonin onset as a marker for circadian phase position, Chronobiology International 6(1):93 to 102.
- S2: Winfree AT, 2001, The Geometry of Biological Time, 2nd edition, Springer (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: parent Quantity kind fits the kind, but the release links oscillation to its phase through BCSOR:117 has quality, whose range is Quality; the record uses "quality of" with that tension. The cardioversion rationale in field 8 is a standard teaching point marked authoring judgment; a resuscitation guideline citation is wanted.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
