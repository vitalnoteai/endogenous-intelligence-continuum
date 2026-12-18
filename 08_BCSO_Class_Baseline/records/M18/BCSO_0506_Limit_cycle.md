---
id: BCSO:0506
label: Limit cycle
module: M18
parent: BCSO:0500
constraints: A30, A31, A37, A56
predicates: none
links:
  - BCSOR:101 BCSO:0303 | derived from: a limit cycle is computed from, or inferred against, a declared dynamical model
  - BCSOR:064 BCSO:0467 | maps to: the observed oscillation is the physiological realization of the model's closed orbit
  - BCSOR:064 BCSO:0464 | maps to: an endogenous oscillator is a system whose dynamics possess a limit cycle
  - BCSOR:117 BCSO:0043 | has quality: a limit cycle has orbital stability, with a rate of return to the orbit
  - BCSOR:066 BCSO:0285 | has boundary condition: the cycle is born and destroyed at bifurcations in parameter space
  - BCSOR:019 BCSO:0061 | perturbed by: a perturbation shifts phase without changing amplitude, which is what makes entrainment possible
---
# BCSO:0506 Limit cycle

## 1. Identity
ID BCSO:0506, label Limit cycle, module M18 Multiscale, Network & Regime Dynamics, release parent BCSO:0500 Attractor, tier 2.
Release definition (RC-3.0 draft): "An isolated closed trajectory to which neighbouring trajectories converge, producing self-sustained oscillation of fixed period and amplitude."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a closed orbit in the state space of a model, inheriting the model-object reading recorded for Attractor BCSO:0500. The rhythm it describes is a process in the world; the limit cycle is the formal object that explains why that rhythm has a preferred period and amplitude and recovers them after a disturbance. [authoring judgment]

## 3. Scope and distinctions
An instance names the model, the parameter values, the orbit (period, amplitude, waveform), its orbital stability, and the parameter range in which it exists. Instances: the sinoatrial node's spontaneous depolarization; the circadian oscillator; the respiratory rhythm generator; glycolytic and calcium oscillations; central pattern generators.
- Attractor BCSO:0500: the parent. A stable limit cycle is a one-dimensional attractor.
- Fixed point BCSO:0504: the point case. A limit cycle typically encircles an unstable fixed point, and the transition between the two regimes is a Hopf bifurcation, so the classes are neighbours in parameter space rather than alternatives.
- Oscillation BCSO:0467 and Endogenous rhythm BCSO:0465 (M12): the observed phenomena. A measured oscillation is not evidence of a limit cycle: a damped oscillator driven by noise, or a system driven by an external periodic input, produces oscillation without one. The separating tests are amplitude restoration after perturbation and persistence in constant conditions.
- Endogenous oscillator BCSO:0464 (M12): the system that bears it.
- Excitability BCSO:0503: the quiescent neighbour; the same tissue crosses between excitable and oscillatory regimes when a parameter moves, which is how a latent pacemaker becomes an ectopic focus.
- Entrainment BCSO:0466 and Phase response curve BCSO:0469 (M12): what happens when a limit cycle is driven; the phase response curve is a property of the cycle and is the bridge to those classes.

## 4. Necessary conditions
- A declared dynamical model of dimension at least two for a continuous autonomous system, since the Poincare-Bendixson theorem rules out closed orbits in one dimension and no scalar autonomous equation can oscillate.
- Isolation: the orbit must be isolated, which excludes the continuous families of orbits of a conservative system (a frictionless pendulum or a Lotka-Volterra centre has closed orbits and no limit cycle). This is the content of "isolated" in the definition and is the test most often skipped.
- Orbital stability: neighbouring trajectories converge to it, with a measurable rate.
- Self-sustainment: the oscillation persists without periodic forcing, which is what "self-sustained" requires and what distinguishes an oscillator from a driven system.

## 5. Required attributes
- `model_ref`, `parameter_values`, `period` with unit, `amplitude` with unit, `waveform`, `orbital_stability` (Floquet multipliers or return rate), `parameter_range` of existence, `bifurcation_type` at its boundaries, `phase_response_curve_ref`, `scale` (A37), `evidence_basis`.

## 6. Connections
- is_a BCSO:0500 Attractor (release parent).
- derived from (BCSOR:101) BCSO:0303 Dynamical model: the orbit is computed from the model, so the model and its parameters travel with the claim.
- maps to (BCSOR:064) BCSO:0467 Oscillation: the observed rhythm is the realization of the orbit.
- maps to (BCSOR:064) BCSO:0464 Endogenous oscillator: the bearer system, whose defining property is possessing a limit cycle.
- has quality (BCSOR:117) BCSO:0043 Stability: orbital stability, which is a different thing from point stability and is measured differently.
- has boundary condition (BCSOR:066) BCSO:0285 Tipping point: the cycle appears at a Hopf bifurcation and can be destroyed at another, so existence is parameter-dependent.
- perturbed by (BCSOR:019) BCSO:0061 Perturbation: a perturbation moves the state along or across the orbit, giving a phase shift with amplitude restored, which is the signature behaviour.
- Incoming: Excitability BCSO:0503 is the neighbouring quiescent regime; Entrainment BCSO:0466 and Phase-dependent responsiveness BCSO:0470 in M12 depend on this class.

## 7. Domain profile bindings
Not warranted: a limit cycle is a mathematical object with no clinical terminology code; the rhythms it models (heart rate, respiratory rate, sleep-wake cycle) carry their own codes and bind through Oscillation BCSO:0467.

## 8. Physiological exemplar
The sinoatrial node. Its cells have no stable resting potential: the funny current and the calcium clock produce spontaneous diastolic depolarization to threshold, so the system settles on a self-sustained rhythm rather than a resting state, and after a premature perturbation it recovers its amplitude and resumes with a shifted phase, which is limit-cycle behaviour rather than damped ringing [S1, high] [S2, high]. Autonomic input changes the period rather than abolishing the cycle, giving the physiological rate range. The circadian oscillator is the second canonical instance: a transcription-translation feedback loop in the suprachiasmatic nucleus with a free-running period near but not exactly 24 hours, which persists in constant conditions, which is the operational test for self-sustainment, and which is entrained by light through a phase response curve [S3, high]. Both show the property that distinguishes this class from a driven oscillation: the period is set from inside and the amplitude is restored after a disturbance. In the haemorrhage case the relevant point is negative: tachycardia in shock is a change in the period of an existing cycle, not a new oscillation, and heart rate falling in phase II decompensation is not the cycle being lost but its parameters being driven, which is why rate alone is not a control-effort signal [S4, high] [authoring judgment].

## 9. Failure and pathophysiology
Loss of the cycle: sinus node dysfunction, where the oscillator stops or becomes unreliable and a subsidiary pacemaker, itself a limit cycle with a slower period, takes over. Gain of a cycle where there should be none: an ectopic focus arises when ischaemia or catecholamines move a previously quiescent, excitable tissue across a Hopf bifurcation into the oscillatory regime, which is the formal account of abnormal automaticity [S2, high]. Period or phase pathology with the cycle intact: circadian misalignment in shift work and in intensive care, where the oscillator runs but is out of phase with the environment [S3, high]. The reasoning failure is to infer an oscillator from an oscillation; periodic breathing in heart failure, for example, is better explained by a delayed feedback loop becoming unstable than by a new pacemaker, and the two call for different interventions [authoring judgment].

## 10. Observables and measurement
Period and amplitude from a time series, waveform shape, and the three tests that matter: persistence in constant conditions (free-running), amplitude restoration after a perturbation, and a phase response curve obtained by applying identical perturbations at different phases [S3, high]. Orbital stability is quantified by how fast amplitude returns after a perturbation, formally through Floquet multipliers. Spectral methods alone do not establish a limit cycle, since noise-driven damped oscillators give sharp spectral peaks too, which is a standard source of over-claiming [S5, moderate].

## 11. Temporal behaviour
Periods in physiology span an enormous range: about 1 second for the cardiac cycle, 3 to 5 seconds for respiration, roughly 24 hours for circadian rhythms, and days for some hormonal and cell-cycle rhythms [S1, high] [S3, high]. The practical consequence is that the observation window must cover many cycles for any of the tests in field 10 to be possible, which for a circadian claim means days in constant conditions and is why so few clinical datasets can support one.

## 12. Clinical reasoning use
Question: is this rhythm generated inside the system, and will it keep its period and amplitude if we disturb it? The error from ignoring the class is treating an oscillator as a set point, so that a single value of a cyclic variable is compared with a fixed reference interval without regard to phase; the error from over-applying it is positing an oscillator wherever something is periodic, and treating a delayed-feedback instability as a pacemaker problem [S3, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Interventions act on period, amplitude or phase rather than on the orbit as an object. Ivabradine blocks the funny current and slows the sinoatrial cycle without negative inotropy, which is a direct pharmacological action on the mechanism that generates the cycle, and reduces heart failure hospitalization in patients in sinus rhythm with elevated heart rate [Evidence: RCT] [S6, high]. Timed light and melatonin shift the circadian oscillator according to its phase response curve, which is the clinical use of the phase structure of a limit cycle [Evidence: RCT] [S3, high]. Pacing replaces a failed oscillator with an engineered one [Evidence: guideline] [S2, high].

## 14. Non-biological realization
Clock generators, central pattern generators in robotics, and periodic scheduler loops: a self-sustained rhythm with a preferred period and amplitude that resumes after a disturbance. Engineered oscillators are usually built to be strongly stable and weakly coupled to anything else, whereas biological limit cycles are deliberately entrainable, which is the difference that matters when the mapping is used. Mapping kind: identity or reuse for the mathematical object; TM0. [authoring judgment]

## 15. Mathematical representation
A closed orbit gamma of dx/dt = f(x, mu) with period T, so that phi_T(x) = x for x on gamma, isolated in the sense that no other closed orbit lies in a neighbourhood of it, and orbitally stable when the non-trivial Floquet multipliers lie inside the unit circle. The canonical example is the Poincare oscillator in polar form: dr/dt = r * (1 - r^2), d(theta)/dt = omega, with a stable limit cycle at r = 1 of period T = 2 * pi / omega; the amplitude is restored by the radial equation while the phase is free, which is exactly why a perturbation produces a lasting phase shift and no lasting amplitude change. The van der Pol oscillator, d2x/dt2 - epsilon * (1 - x^2) * dx/dt + x = 0, is the relaxation-oscillator form used for cardiac and respiratory rhythms, with waveform increasingly non-sinusoidal as epsilon grows. The cycle is typically born when a fixed point loses stability at a Hopf bifurcation, where a pair of complex eigenvalues crosses the imaginary axis; in the supercritical case the new cycle's amplitude grows as the square root of the distance past the bifurcation, which is a testable prediction (A30).

## 16. Parameters and ranges
- period of the cardiac cycle at rest | T_cardiac | about 0.8 to 1.0 | s | [S1, high]
- free-running period of the human circadian oscillator in constant conditions | T_circadian | about 24.2 (close to but not exactly 24) | h | [S3, high]
- period of the Poincare oscillator in the canonical form | T_poincare | 2 * pi divided by omega | time | [authoring judgment]
- orbital stability criterion | Floquet | non-trivial multipliers of magnitude below 1 | dimensionless | [authoring judgment]
- amplitude growth past a supercritical Hopf bifurcation | A_hopf | proportional to the square root of the distance past the bifurcation parameter | dimensionless | [authoring judgment]

## 17. Computational realization
A `LimitCycle` record `{model_ref, parameters, period, amplitude, waveform, floquet_multipliers, parameter_range, bifurcation_type, phase_response_curve}`. RT07 (reasoning engine) represents cyclic variables by phase and amplitude rather than by a single current value, so comparisons are phase-aware; RT05 (semantic validator) refuses to assert a limit cycle from a spectral peak alone and refuses to compare a cyclic measurement with a fixed reference interval without declaring phase (A45); RT11 (monitor) tracks period and amplitude separately, since they fail separately. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It conditions P001 Viable in profiles where a rhythm is a hard invariant, since a heart with no cycle and no replacement is not viable, and it bears on P009 Recovered where a recovery criterion includes restoration of a rhythm's period and amplitude rather than merely the presence of some oscillation. [authoring judgment]

## 19. Executable check
`validate_limit_cycle(record)` refuses a claim from a model of dimension below two for a continuous autonomous system, refuses one with no isolation evidence, which rules out conservative systems whose closed orbits come in families, refuses one established only from a spectral peak with no perturbation test, and refuses one whose oscillation disappeared in constant conditions, returning driven oscillation instead. It returns UNKNOWN when the observation window covers too few cycles to test amplitude restoration.

## 20. Falsifier
If identical perturbations delivered at different phases produced lasting amplitude changes rather than phase shifts with amplitude restored, the orbit is not an attracting limit cycle. If the oscillation ceased when a periodic external input was removed, the system is driven and there is no limit cycle. If closed orbits were found at a continuum of amplitudes, the system is conservative and the orbit is not isolated.

## 21. Competency questions
- Is this rhythm generated internally, or is it driven or noise-sustained?
- Will the rhythm return to its own period and amplitude after this disturbance, and how fast?
- At the current parameter values, does the cycle still exist, or has the system crossed into a quiescent or a different regime?

## 22. Axiom bindings
- A30 Counterexample obligation: the record states the observations (amplitude change rather than phase shift, cessation in constant conditions) that would refute the claim.
- A31 Boundary-condition obligation: the parameter range in which the cycle exists is declared, since it is created and destroyed at bifurcations.
- A37 Multi-scale consistency: a cell-level oscillator is not projected to tissue-level rhythm without the coupling and synchronization terms.
- A56 Regime awareness: quiescent, oscillatory and chaotic regimes are neighbours in parameter space, so a model fitted in one does not extrapolate to another.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; rhythmical excitation of the heart and the sinus node; chapter and page to confirm.
- S2: Zipes DP, Jalife J and Stevenson WG (editors), 2018, Cardiac Electrophysiology: From Cell to Bedside, 7th edition, Elsevier; automaticity, the funny current, the calcium clock and abnormal automaticity; edition and page to confirm.
- S3: Czeisler CA, Duffy JF, Shanahan TL et al., 1999, Stability, precision, and near-24-hour period of the human circadian pacemaker, Science 284(5423):2177 to 2181.
- S4: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; circulatory shock and the stages of haemorrhage; chapter and page to confirm.
- S5: Glass L, 2001, Synchronization and rhythmic processes in physiology, Nature 410(6825):277 to 284.
- S6: Swedberg K, Komajda M, Bohm M et al., 2010, Ivabradine and outcomes in chronic heart failure (SHIFT): a randomised placebo-controlled study, Lancet 376(9744):875 to 885.

## 24. Known gaps and limitations
Release finding: the definition's "fixed period and amplitude" is too strong for the biological cases the class is wanted for. Real physiological oscillators show variability that is itself regulated (heart rate variability, and Regulated variability BCSO:0319 in Tier 1 is about exactly this), so a strict reading of the definition would exclude every biological rhythm; the record reads "fixed" as "set by the system rather than by the input" and notes the tension. The parent Attractor BCSO:0500 is correct here, unlike the parent of Fixed point BCSO:0504. The definition also omits the isolation test's purpose, which is to exclude conservative systems, and field 4 has to supply it. Wanted link: to Regulated variability BCSO:0319 (Tier 1, M03) and Synchronization BCSO:0870 (Tier 2, M28); the first could not be made because the honest relation is a qualification of "fixed amplitude" that no release relation expresses, and the second was left out to keep the link set to the orbit's own properties. Field 16 carries two authoring-judgment formulae because the general theory supplies forms rather than values, which is what TEMPLATE v0.3.1 asks for when no sourced number exists.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
