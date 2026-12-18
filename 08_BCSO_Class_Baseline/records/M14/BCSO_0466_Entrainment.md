---
id: BCSO:0466
label: Entrainment
module: M14
parent: BCSO:0870
constraints: A02, A14, A56
predicates: none
links:
  - BCSOR:002 BCSO:0464 | process of: entrainment is a process of an endogenous oscillator
  - BCSOR:020 BCSO:0854 | responds to: the oscillator responds to an external periodic signal (zeitgeber: light, melatonin, meals, pacing stimuli)
  - BCSOR:026 BCSO:0470 | entrainment is mediated by phase-dependent responsiveness: daily phase shifts of the right sign and size correct the period mismatch
---
# BCSO:0466 Entrainment

## 1. Identity
ID BCSO:0466, label Entrainment, module M14 Temporal Semantics, release parent BCSO:0870 Synchronization, tier 2.
Release definition (RC-3.0 draft): "Process by which an endogenous oscillator's phase and period become synchronised to an external periodic cue (zeitgeber)."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process. Parent Synchronization (Tier 2, M28) fits: entrainment is synchronization of a driven oscillator to an external periodic signal. [authoring judgment]

## 3. Scope and distinctions
An instance names the oscillator, the zeitgeber, the period of each, and the resulting phase angle of entrainment: "human circadian clock (τ about 24.2 h) entrained by the 24 h light-dark cycle, with melatonin onset a few hours before habitual sleep".
- Synchronization BCSO:0870: includes mutual synchronization of coupled oscillators; entrainment is one-way, to an external cue.
- Masking: a cue directly changes the measured variable without moving the clock (light suppressing melatonin acutely). Test: does the phase stay shifted after the cue is removed?
- Endogenous rhythm BCSO:0465: what is entrained.
- Phase response curve BCSO:0469: the description that predicts entrainment.

## 4. Necessary conditions
- An endogenous oscillator with its own period.
- An external periodic cue within the oscillator's range of entrainment.
- A stable phase relation and a period equal to the cue's period while the cue persists, lost (free-running) when it is removed.

## 5. Required attributes
- `oscillator_ref`, `zeitgeber` (type, period, strength, timing), `tau` (free-running period), `T` (cue period), `phase_angle` of entrainment, `range_of_entrainment`, `stability`, `time` (A02).

## 6. Connections
- is_a BCSO:0870 Synchronization (release parent).
- process of (BCSOR:002) BCSO:0464 Endogenous oscillator.
- responds to (BCSOR:020) BCSO:0854 Signal.
- mediated by (BCSOR:026) BCSO:0470 Phase-dependent responsiveness.
- Incoming: Endogenous rhythm BCSO:0465 is moderated by it.

## 7. Domain profile bindings
Not warranted: entrainment is a dynamical process; sleep medicine codes its failures (circadian rhythm sleep-wake disorders) as conditions, not the process.

## 8. Physiological exemplar
Light is the main human zeitgeber: bright light in the biological evening and early night delays the clock and light in the late night and morning advances it [S1, high]. Totally blind people without light perception often free-run; nightly melatonin entrained most such subjects to 24 h in a small study [S2, moderate]. In cardiology, a pacemaker's stimuli capture the heart and override the sinoatrial node; that is forcing rather than entrainment of the node in this sense [authoring judgment].

## 9. Failure and pathophysiology
Loss of entrainment (non-24-hour sleep-wake disorder in the blind), misalignment (jet lag, shift work, delayed sleep phase), and weak zeitgebers in intensive care (constant dim light, nocturnal care) that flatten and shift rhythms [S2, moderate] [authoring judgment].

## 10. Observables and measurement
Phase markers (dim-light melatonin onset, core temperature minimum) measured repeatedly; entrained if the marker keeps a stable clock time, free-running if it drifts by about τ − 24 h per day [S3, high] [S4, high].

## 11. Temporal behaviour
Re-entrainment after a shift of the cue takes days; after jet travel the clock moves by roughly an hour or so per day, typically faster for westward (delaying) than eastward (advancing) shifts [authoring judgment].

## 12. Clinical reasoning use
Question: is this person's internal clock aligned to the schedule they are living, and what cue at what time would realign it? Ignoring the class leads to sedatives for what is a timing problem, or to light at the wrong time that worsens it. [authoring judgment]

## 13. Intervention and pharmacological evidence
In a small study, nightly melatonin entrained free-running circadian rhythms in most totally blind subjects [Evidence: observational] [S2, moderate]. Timed bright light shifts circadian phase in the direction predicted by the light phase response curve [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Synchronizing a system's internal update schedule to external demand cycles, or a local clock disciplined by an external time reference (phase-locked loop) [authoring judgment]. Mapping kind: control (comparable phase-locking dynamics); TM0.

## 15. Mathematical representation
Discrete phase map for a once-per-cycle zeitgeber of period T: φ_{n+1} = φ_n + (T − τ) · (2π/τ) + PRC(φ_n) (mod 2π). Entrainment is a stable fixed point φ* with PRC(φ*) = −(T − τ) · (2π/τ) and |1 + PRC′(φ*)| < 1; the range of entrainment is the set of T for which such a φ* exists [S5, high].

## 16. Parameters and ranges
- daily phase correction needed to entrain a 24.18 h clock to 24 h | dphi_req | about 0.18 | h advance per day | [S3, high]
- range of entrainment | T_range | oscillator- and zeitgeber-specific | h | [S5, high]

## 17. Computational realization
An `Entrainment` state `{oscillator_ref, zeitgeber_ref, T, tau, phase_angle, stable}` estimated by RT07 (reasoning engine) from repeated phase markers; RT08 (planner) proposes cue timing from the phase response curve; RT05 (semantic validator) refuses a cue plan without a measured or estimated current phase. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Entrainment; it is a dynamical process informing timing plans, not a predicate argument.

## 19. Executable check
`is_entrained(phase_markers, T)` refuses fewer than two marker measurements over separate cycles, refuses a cue period outside the declared range of entrainment as entraining, and refuses to call an acute masking effect entrainment when phase returns after the cue is removed.

## 20. Falsifier
If the phase relation to the cue did not depend on the cue's timing and the rhythm did not free-run when the cue was removed, the process is masking or direct driving, not entrainment.

## 21. Competency questions
- Is this oscillator entrained, and to what?
- What phase angle does it hold relative to the cue?
- When should a cue be given to shift it in the needed direction?

## 22. Axiom bindings
- A02 State-time binding: entrainment is judged from phase over time.
- A14 Causal-claim burden: claiming a cue entrains requires the free-running counterfactual.
- A56 Regime awareness: inside and outside the range of entrainment the system behaves in different regimes.

## 23. Source register
- S1: Khalsa SBS, Jewett ME, Cajochen C and Czeisler CA, 2003, A phase response curve to single bright light pulses in human subjects, Journal of Physiology 549(Pt 3):945 to 952.
- S2: Sack RL, Brandes RW, Kendall AR and Lewy AJ, 2000, Entrainment of free-running circadian rhythms by melatonin in blind people, New England Journal of Medicine 343(15):1070 to 1077.
- S3: Czeisler CA, Duffy JF, Shanahan TL et al., 1999, Stability, precision, and near-24-hour period of the human circadian pacemaker, Science 284(5423):2177 to 2181.
- S4: Lewy AJ and Sack RL, 1989, The dim light melatonin onset as a marker for circadian phase position, Chronobiology International 6(1):93 to 102.
- S5: Winfree AT, 2001, The Geometry of Biological Time, 2nd edition, Springer (edition and page to confirm).

## 24. Known gaps and limitations
The design of S2 (placebo control and blinding) is to confirm; its evidence tag is set conservatively to observational. The jet-lag re-entrainment rate in field 11 is marked authoring judgment; a source is wanted. Field 16's 0.18 h per day is arithmetic from S3's mean period, not a measured requirement. The release definition says phase and period "become synchronised", which fits; the parent Synchronization is in M28 and Tier 2, so the M14 record depends on a physics-module class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
