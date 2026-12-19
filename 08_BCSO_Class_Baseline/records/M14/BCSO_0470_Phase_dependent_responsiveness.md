---
id: BCSO:0470
label: Phase-dependent responsiveness
module: M14
parent: Quality
constraints: A02, A15, A21, A45
predicates: none
links:
  - BCSOR:117 BCSO:0001 | quality of: the responding system (oscillator, organ or patient) bears phase-dependent responsiveness
  - BCSOR:027 BCSO:0468 | moderated by: the response to an identical input changes in size or sign with the oscillation phase at which it arrives
  - BCSOR:025 BCSO:0148 | phase-dependent responsiveness contributes to the observed response to a timed intervention differing by time of administration
---
# BCSO:0470 Phase-dependent responsiveness

## 1. Identity
ID BCSO:0470, label Phase-dependent responsiveness, module M14 Temporal Semantics, release parent Quality (upper level), tier 2.
Release definition (RC-3.0 draft): "Dependence of response magnitude or direction to an identical input on the oscillatory phase at which it arrives."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality (dispositional in character) of a system with an oscillation. Parent Quality fits; it could equally be a Disposition, since it is realized only when an input arrives (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the input, the oscillation and the response's dependence on phase: "human circadian clock: bright light delays the clock in the biological evening and advances it in the late night".
- Phase response curve BCSO:0469 (Tier 2): the representation of this quality for phase-shift responses.
- Sensitization BCSO:0330 and Desensitization BCSO:0328 (Tier 1): changes in responsiveness with prior exposure, not with cycle phase.
- Effect modifier BCSO:0257: any variable that changes an effect; phase is a specific, periodic one.
- Refractory state BCSO:0508 (Tier 2): a post-excursion state of raised threshold; a special case of phase dependence in excitable systems.

## 4. Necessary conditions
- A system with a declared oscillation.
- An identical input (same type, dose, duration) applied at different phases.
- A response that differs in magnitude or direction by phase, beyond noise.

## 5. Required attributes
- `system_ref`, `oscillation_ref`, `input` (type, dose), `response_variable`, `response_by_phase` (curve or table with uncertainty), `phase_reference`, `evidence_ref`, `population`.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0001 System.
- moderated by (BCSOR:027) BCSO:0468 Oscillation phase.
- contributes to (BCSOR:025) BCSO:0148 Observed response.
- Incoming: Entrainment BCSO:0466 is mediated by it; Phase response curve BCSO:0469 is about it.

## 7. Domain profile bindings
Not warranted: phase-dependent responsiveness is a general dynamical quality; no clinical terminology codes it.

## 8. Physiological exemplar
Circadian clock and chronopharmacology: light given in the biological evening delays and in the late night advances the human clock [S1, high]; drug absorption, metabolism and target sensitivity vary over the day through the circadian clock, so the same dose can have different effects by time of administration [S2, high]. In the cardiac cycle, an electrical stimulus during the vulnerable period of repolarization can trigger ventricular fibrillation, which is why cardioversion is synchronized to the R wave [authoring judgment].

## 9. Failure and pathophysiology
Reasoning fails when time-of-dosing effects are claimed from a single trial without replication, or ignored where they are large; when clock time is used instead of internal phase in shift workers; and when a response difference by time of day is attributed to phase although it reflects routines (meals, posture) [S3, high] [S4, high] [authoring judgment].

## 10. Observables and measurement
Response to a standardized input given at several phases, with phase estimated by a marker, under controlled conditions; randomized timing comparisons in trials [S1, high] [S4, high].

## 11. Temporal behaviour
Responsiveness cycles with the oscillation's period (seconds for cardiac, about 24 h for circadian); it follows the oscillator when the oscillator shifts [authoring judgment].

## 12. Clinical reasoning use
Question: will the same input give a different effect depending on when in the cycle it is given? Ignoring the class misattributes time-of-day variation to drug failure, or gives a timed therapy at the wrong phase. [authoring judgment]

## 13. Intervention and pharmacological evidence
Bedtime versus morning antihypertensive dosing: the Hygia trial reported fewer cardiovascular events with bedtime dosing [Evidence: RCT] [S3, moderate], but the larger pragmatic TIME trial found no difference in major cardiovascular outcomes between evening and morning dosing [Evidence: RCT] [S4, high]. Time-of-day claims therefore need replication before they guide dosing [authoring judgment].

## 14. Non-biological realization
The same update or prompt yields a different effect depending on when in a cyclic process it is applied (for example a learning-rate schedule phase, or a periodic batch job's state) [authoring judgment]. Mapping kind: structural; TM0.

## 15. Mathematical representation
Response to input u at phase φ: y = G(φ) · u, or y = g(u, φ) for nonlinear systems, with G periodic in φ (G(φ + 2π) = G(φ)). Phase dependence exists if Var_φ[G(φ)] exceeds measurement noise; for phase-shift responses G is the phase response curve [S1, high] [authoring judgment].

## 16. Parameters and ranges
- phase-dependent gain of response to a fixed input | G_phi | G(phi), periodic in phi; system- and input-specific | response units per input unit | [authoring judgment]

## 17. Computational realization
A `PhaseDependence` property on a system-input pair `{system_ref, input_ref, oscillation_ref, response_by_phase, evidence_ref}`; RT08 (planner) uses it to time interventions; RT07 (reasoning engine) adjusts expected response by phase before judging nonresponse; RT05 (semantic validator) refuses a timing recommendation whose evidence is a single unreplicated trial when the profile requires replication. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Phase-dependent responsiveness; it adjusts the expected response that P017 ReassessmentRequired compares against, without being an argument.

## 19. Executable check
`expected_response(system, input, phase)` refuses when phase is unknown and the declared dependence is material (returns UNKNOWN), refuses to apply a dependence measured for a different input, and refuses to treat clock time as phase for a declared shifted subject.

## 20. Falsifier
If identical inputs given at different phases produced responses that did not differ beyond noise in a controlled protocol, the system lacks phase-dependent responsiveness for that input.

## 21. Competency questions
- Does the effect of this input depend on when in the cycle it is given?
- Is the evidence for timing replicated?
- Should expected response be adjusted for phase before calling nonresponse?

## 22. Axiom bindings
- A02 State-time binding: responsiveness is indexed to phase and time.
- A15 Association non-equivalence: a time-of-day association is not proof of phase dependence.
- A21 Adverse response monitoring: timing can change harm as well as benefit.
- A45 Reference contextuality: response references are phase-specific.

## 23. Source register
- S1: Khalsa SBS, Jewett ME, Cajochen C and Czeisler CA, 2003, A phase response curve to single bright light pulses in human subjects, Journal of Physiology 549(Pt 3):945 to 952.
- S2: Dallmann R, Brown SA and Gachon F, 2014, Chronopharmacology: new insights and therapeutic implications, Annual Review of Pharmacology and Toxicology 54:339 to 361.
- S3: Hermida RC, Crespo JJ, Domínguez-Sardiña M et al., 2020, Bedtime hypertension treatment improves cardiovascular risk reduction: the Hygia Chronotherapy Trial, European Heart Journal 41(48):4565 to 4576.
- S4: Mackenzie IS, Rogers A, Poulter NR et al., 2022, Cardiovascular outcomes in adults with hypertension with evening versus morning dosing of usual antihypertensives in the UK (TIME study): a prospective, randomised, open-label, blinded-endpoint clinical trial, Lancet 400(10361):1417 to 1425.

## 24. Known gaps and limitations
Release finding: parent Quality is workable, but the class is realized only when an input arrives, which fits Disposition better. The cardiac vulnerable-period statement is marked authoring judgment; a resuscitation guideline citation is wanted. Hygia's results have been questioned; the record grades it moderate and pairs it with TIME. No release relation reads "timed by" from an intervention to the phase at which it is given.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
