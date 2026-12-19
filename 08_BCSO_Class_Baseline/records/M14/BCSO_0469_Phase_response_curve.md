---
id: BCSO:0469
label: Phase response curve
module: M14
parent: Information content entity
constraints: A31, A44, A45
predicates: none
links:
  - BCSOR:103 BCSO:0464 | is about: a phase response curve describes how a particular oscillator responds to perturbation
  - BCSOR:103 BCSO:0470 | is about: it is the quantitative description of the oscillator's phase-dependent responsiveness
  - BCSOR:101 BCSO:0097 | derived from: the curve is fitted from measured phase shifts at different stimulus phases
  - BCSOR:066 BCSO:0213 | has boundary condition: valid only for the stimulus type, intensity, duration and population studied
---
# BCSO:0469 Phase response curve

## 1. Identity
ID BCSO:0469, label Phase response curve, module M14 Temporal Semantics, release parent Information content entity (upper level), tier 2.
Release definition (RC-3.0 draft): "A representation of the phase shift produced in an oscillator as a function of the timing of a perturbation within its cycle."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact: a function from stimulus phase to phase shift for a declared oscillator and stimulus. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the oscillator, the stimulus (type, intensity, duration), the phase reference, and the curve: "human circadian PRC to a single 6.7 h bright light pulse, delays in the biological evening and early night, advances in the late night and morning".
- Phase-dependent responsiveness BCSO:0470 (Tier 2): the quality of the oscillator that the curve describes. Test: is it the property or its representation?
- Response function BCSO:0314 (Tier 1): maps input magnitude to output magnitude; a PRC maps input timing to phase shift.
- Concentration-response relationship BCSO:0520 (Tier 1): dose dependence; a PRC holds dose fixed and varies timing.
- Oscillation phase BCSO:0468: the axis variable.

## 4. Necessary conditions
- A declared oscillator and stimulus.
- Phase shifts measured or modelled at multiple stimulus phases across the cycle.
- A declared phase reference and sign convention (advance positive or negative).

## 5. Required attributes
- `oscillator_ref`, `stimulus` (type, intensity, duration, wavelength or dose), `phase_reference`, `sign_convention`, `points[]` or fitted function, `uncertainty`, `population`, `protocol_ref` (A44), `boundary_conditions` (A31).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0464 Endogenous oscillator.
- is about (BCSOR:103) BCSO:0470 Phase-dependent responsiveness.
- derived from (BCSOR:101) BCSO:0097 Measurement record.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.

## 7. Domain profile bindings
Not warranted: phase response curves are research and modelling artifacts; no clinical terminology codes them.

## 8. Physiological exemplar
The human PRC to bright light shows phase delays when light falls before the core temperature minimum and phase advances after it [S1, high]. The PRC to exogenous melatonin is roughly 12 hours out of phase with the light PRC: evening melatonin advances and morning melatonin delays the clock [S2, high]; a three-pulse PRC to 3 mg melatonin has been mapped in humans [S3, moderate].

## 9. Failure and pathophysiology
Reasoning fails when a PRC from one stimulus (bright light) is applied to another (dim light, melatonin), when the person's current phase is unknown so the curve cannot be read, and when the dead zone or crossover point is mis-located so the cue shifts the clock the wrong way [S1, high] [authoring judgment].

## 10. Observables and measurement
Phase marker measured before and after a stimulus given at different phases, under controlled light and posture, with a no-stimulus control to remove free-running drift [S1, high] [S3, moderate].

## 11. Temporal behaviour
Not warranted: the curve is a time-invariant description for a declared oscillator and stimulus; its time axis is cycle phase, covered by the representation itself.

## 12. Clinical reasoning use
Question: when should this cue be given to shift the clock in the needed direction and by how much? Ignoring the class gives light or melatonin at a time that shifts the clock the wrong way. [authoring judgment]

## 13. Intervention and pharmacological evidence
Treatment of circadian rhythm sleep-wake disorders times light and melatonin according to their opposite PRCs (evening melatonin and morning light to advance; the reverse to delay) [Evidence: mechanistic] [S1, high] [S2, high].

## 14. Non-biological realization
Timing-dependent effect of an update or control input on a cyclic process, for example how much a correction pulse shifts a phase-locked loop depending on where in the cycle it arrives [authoring judgment]. Mapping kind: identity/reuse (same mathematical object); TM0.

## 15. Mathematical representation
PRC: Δφ = R(φ_s; stimulus), where φ_s is the stimulus phase and Δφ the steady-state phase shift. Type 1 PRCs are continuous with small shifts; type 0 have large resetting with a discontinuity [S4, high]. Entrainment condition uses R: a fixed point with R(φ*) equal to the period mismatch (Entrainment BCSO:0466).

## 16. Parameters and ranges
- phase shift as a function of stimulus phase | dphi_PRC | R(phi_s; stimulus); stimulus-specific | h or rad | [S4, high]
- phase offset between human melatonin and light PRCs | dphi_mel_light | about 12 | h | [S2, high]

## 17. Computational realization
A `PRC` artifact `{oscillator_ref, stimulus, phase_ref, sign_convention, function, uncertainty, population, boundary_conditions}` resolved by RT03 (ontology and profile resolver); RT08 (planner) uses it with an estimated current phase to time cues; RT05 (semantic validator) refuses use of a PRC for a stimulus not matching its declared type and intensity. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Phase response curve; it is used by planning to time interventions, not as a predicate argument.

## 19. Executable check
`phase_shift(prc, stimulus, phase)` refuses when the stimulus differs from the PRC's declared stimulus, refuses when the sign convention is missing, and refuses when current phase is unknown (returns UNKNOWN rather than reading the curve at clock time).

## 20. Falsifier
If phase shifts from the same stimulus did not depend on stimulus phase in a controlled protocol, the curve would be flat and the representation unnecessary for that stimulus.

## 21. Competency questions
- At what phase would this stimulus advance, delay, or not shift the clock?
- Is this PRC valid for the stimulus and population at hand?
- What is the patient's current phase, so the curve can be read?

## 22. Axiom bindings
- A31 Boundary-condition obligation: a PRC holds for one stimulus type and range.
- A44 Procedure dependence: protocol (pulse duration, background light) changes the curve.
- A45 Reference contextuality: the phase reference must be declared.

## 23. Source register
- S1: Khalsa SBS, Jewett ME, Cajochen C and Czeisler CA, 2003, A phase response curve to single bright light pulses in human subjects, Journal of Physiology 549(Pt 3):945 to 952.
- S2: Lewy AJ, Bauer VK, Ahmed S et al., 1998, The human phase response curve (PRC) to melatonin is about 12 hours out of phase with the PRC to light, Chronobiology International 15(1):71 to 83.
- S3: Burgess HJ, Revell VL and Eastman CI, 2008, A three pulse phase response curve to three milligrams of melatonin in humans, Journal of Physiology 586(2):639 to 647.
- S4: Winfree AT, 2001, The Geometry of Biological Time, 2nd edition, Springer (edition and page to confirm).

## 24. Known gaps and limitations
Peak shift magnitudes are omitted because they depend on stimulus intensity and duration and were not confirmed in this session. The release has no relation "describes the response of" more specific than BCSOR:103 is about.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
