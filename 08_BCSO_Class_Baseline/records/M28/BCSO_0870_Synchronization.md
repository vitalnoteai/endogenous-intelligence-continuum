---
id: BCSO:0870
label: Synchronization
module: M28
parent: BCSO:0279
constraints: A02, A31, A37, A53
predicates: none
links:
  - BCSOR:118 BCSO:0464 | has member: the coupled units are endogenous oscillators (sinoatrial pacemaker cells, suprachiasmatic neurons)
  - BCSOR:002 BCSO:0467 | has process: each synchronized unit undergoes oscillation; synchronization relates their phases and frequencies
  - BCSOR:117 BCSO:0468 | has quality: the locked phase difference (and the order parameter r) is the quality synchronization produces
  - BCSOR:027 BCSO:0469 | the phase response curve of each unit, with coupling strength, sets which frequency mismatches can lock
  - BCSOR:126 BCSO:0133 | counteracted by: pathological neural synchrony (parkinsonian beta oscillations) is counteracted by deep brain stimulation and dopaminergic therapy
---
# BCSO:0870 Synchronization

## 1. Identity
ID BCSO:0870, label Synchronization, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0279 Coupling, tier 2.
Release definition (RC-3.0 draft): "Adjustment of the rhythms of coupled or driven oscillators into a stable phase or frequency relation, including entrainment by an external periodic signal."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
The definition reads as a process ("adjustment"), while the parent Coupling BCSO:0279 is a relational entity. The record treats synchronization as the coupling relation in its locked state together with the process of reaching it; profiles must declare which is meant (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the oscillators, their natural frequencies, the coupling (mutual or one-way drive), the locking ratio (1:1, n:m), the phase relation and its stability, and the order parameter. Sinoatrial pacemaker cells firing as one, circadian entrainment of the suprachiasmatic nucleus by light, capture of the heart by an artificial pacemaker, and parkinsonian beta-band synchrony are instances.
- Entrainment BCSO:0466 (Tier 2, M14): the subclass where an external periodic signal drives the oscillator.
- Coupling BCSO:0279: the parent; coupling without locking (drifting phases) is not synchronization.
- Oscillation BCSO:0467 and Endogenous oscillator BCSO:0464 (Tier 2, M14): the units; synchronization needs at least two rhythms, or a rhythm and a drive.
- Correlation of two signals: two oscillations can correlate by common input without coupling adjusting either; synchronization requires adjustment of rhythms.
- Resonance BCSO:0878 (Tier 3): frequency-selective amplification of a driven response; no phase locking of an autonomous rhythm needed.

## 4. Necessary conditions
- At least two oscillators, or one oscillator and a periodic drive.
- Coupling or drive that changes at least one oscillator's phase or frequency.
- A stable phase or frequency relation (bounded phase difference) over a declared interval.

## 5. Required attributes
- `oscillators[]` with natural frequencies, `coupling_type` (mutual, unidirectional, pulse, diffusive), `coupling_strength`, `locking_ratio` n:m, `phase_difference` and its variability, `order_parameter` r with window, `interval` (A02), `scale` (A53: cell, tissue, organ, organism), `pathological` flag.

## 6. Connections
- is_a BCSO:0279 Coupling (release parent).
- has member (BCSOR:118) BCSO:0464 Endogenous oscillator.
- has process (BCSOR:002) BCSO:0467 Oscillation.
- has quality (BCSOR:117) BCSO:0468 Oscillation phase: locked phase relation.
- moderated by (BCSOR:027) BCSO:0469 Phase response curve.
- counteracted by (BCSOR:126) BCSO:0133 Intervention: deep brain stimulation, levodopa.
- Incoming: Entrainment BCSO:0466 is a subclass.

## 7. Domain profile bindings
Not warranted: synchronization is a domain-neutral dynamical relation; cardiac pacing modes and EEG findings that involve it are coded in device and clinical profiles, not at this class.

## 8. Physiological exemplar
Cardiac pacemaker: the sinoatrial node discharges at about 70 to 80 per minute, faster than the AV node (40 to 60) and Purkinje fibres (15 to 40); because it is fastest, it drives the others (overdrive suppression), and within the node thousands of pacemaker cells mutually synchronize to a common rhythm [S1, high] [S2, moderate]. Circadian: the human intrinsic circadian period is about 24.2 hours, so daily light exposure must advance the clock slightly to entrain it to 24 hours; the suprachiasmatic nucleus synchronizes peripheral clocks [S3, high] [S4, high]. Pathological synchrony: excessive beta-band (about 13 to 30 Hz) synchronization in basal ganglia circuits is associated with bradykinesia and rigidity in Parkinson's disease [S5, moderate].

## 9. Failure and pathophysiology
Loss of synchrony: sinus node dysfunction and atrial fibrillation (loss of organized atrial activation); circadian misalignment with shift work and jet lag [S1, high] [S4, high]. Excess synchrony: epileptic seizures and parkinsonian beta oscillations [S5, moderate]. Failure to entrain: when the drive frequency lies outside the locking range (Arnold tongue) the oscillator drifts (phase walk-through). Reasoning failure: calling common-input correlation synchronization. [authoring judgment]

## 10. Observables and measurement
Phase difference and its variance, phase-locking value, Kuramoto order parameter r (0 for incoherence, 1 for full locking), frequency ratio, spectral coherence [S6, high]. Clinically: ECG rhythm and pacemaker capture (paced complex follows each stimulus), EEG and local field potential beta power, dim-light melatonin onset as circadian phase marker [S1, high] [S4, high].

## 11. Temporal behaviour
Locking develops over several cycles; phase relations re-establish after perturbations with a time course set by coupling strength and phase response curve [S6, high]. Circadian re-entrainment after a time-zone shift takes days, roughly about a day per hour of shift, faster for delays than advances [S4, moderate]. Pacemaker capture is beat-to-beat. [S1, high]

## 12. Clinical reasoning use
Question: are these rhythms locked, to what, and is the locking healthy or pathological? It explains pacemaker hierarchy and capture, circadian disruption, and why disrupting synchrony can be therapeutic (DBS). Ignoring it leads to misreading pacemaker non-capture or treating all synchrony as desirable. [authoring judgment]

## 13. Intervention and pharmacological evidence
Deep brain stimulation of the subthalamic nucleus improved motor symptoms and quality of life compared with medical management in advanced Parkinson's disease [Evidence: RCT] [S10, high]; both DBS and levodopa reduce excessive beta synchrony in basal ganglia recordings, which supports synchrony as the target mechanism [Evidence: observational] [S5, moderate]. Artificial pacing captures the ventricles by delivering stimuli faster than the intrinsic escape rhythm, a one-way entrainment [Evidence: guideline] [S7, moderate]. Timed bright light shifts circadian phase according to the human phase response curve [Evidence: mechanistic] [S4, moderate].

## 14. Non-biological realization
Clock synchronization in distributed systems (NTP, Precision Time Protocol), coordinated timing among agents, phase-locked loops in electronics, power grid generators synchronized to grid frequency [authoring judgment]. Mapping kind: identity/reuse for coupled electronic or mechanical oscillators (the Kuramoto and phase-oscillator models apply directly); functional for protocol-based clock synchronization (message exchange, not physical coupling), TM0 for claims carried from biology.

## 15. Mathematical representation
Kuramoto model: dθ_i/dt = ω_i + (K/N) Σ_j sin(θ_j − θ_i) [S8, high] [S6, high]. Order parameter: r e^{iψ} = (1/N) Σ_j e^{iθ_j}; incoherence r ≈ 0, locking r → 1 [S6, high]. Critical coupling for a symmetric unimodal frequency density g(ω): K_c = 2/(π g(0)); for a Lorentzian of half-width γ, K_c = 2γ [S6, high]. Two oscillators or drive: phase difference φ obeys dφ/dt = Δω − K sin φ, locking iff |Δω| ≤ K (Adler equation) [S6, high]. Entrainment through a phase response curve: φ_{n+1} = φ_n + T_drive/T_0 · 2π − PRC(φ_n) mod 2π (phase map) [S9, high]. Pulse-coupled oscillators (Peskin, Mirollo-Strogatz) synchronize for concave rise functions with excitatory coupling. [authoring judgment]

## 16. Parameters and ranges
- intrinsic sinoatrial node rate | f_SA | about 70 to 80 | beats/min | [S1, high]
- intrinsic AV node rate | f_AV | about 40 to 60 | beats/min | [S1, high]
- intrinsic Purkinje fibre rate | f_Purk | about 15 to 40 | beats/min | [S1, high]
- intrinsic human circadian period | T_circ | about 24.2 | h | [S3, high]
- parkinsonian pathological synchrony band | f_beta | about 13 to 30 | Hz | [S5, moderate]
- Kuramoto critical coupling, unimodal frequency density | K_c | 2/(π g(0)) | rad/s | [S6, high]

## 17. Computational realization
A `Synchronization` relation `{oscillators[], coupling_type, coupling_strength, locking_ratio, phase_difference, order_parameter, window, interval, pathological}`. RT07 (reasoning engine) evaluates locking conditions (|Δω| ≤ K, K > K_c) and predicts re-entrainment times; RT11 (monitor) computes order parameters or capture ratios from signals and alarms on loss of capture; RT05 (semantic validator) refuses to label as synchronization any co-variation without declared coupling or drive. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Synchronization in its source basis; rhythm states enter predicates only through declared state variables such as heart rhythm in a profile.

## 19. Executable check
`check_sync(s)` refuses an instance with fewer than two rhythms (or no drive), no declared coupling, or a phase difference that is unbounded over the declared interval (drift); it refuses a 1:1 locking claim when measured frequencies differ beyond tolerance.

## 20. Falsifier
If the phase difference between declared synchronized oscillators drifted without bound over the declared interval, or removing the coupling left their phase relation unchanged (indicating common input, not coupling), the instance is not synchronization as recorded.

## 21. Competency questions
- Is the pacemaker capturing every beat, or is the intrinsic rhythm competing?
- How long will circadian re-entrainment take after this shift, and which light timing speeds it?
- Is this oscillatory synchrony physiological or pathological, and should it be disrupted?

## 22. Axiom bindings
- A02 State-time binding: locking is asserted over a declared interval.
- A31 Boundary-condition obligation: the locking range (coupling versus frequency mismatch) is stated.
- A37 Multi-scale consistency: cell-level synchrony is not projected to organ rhythm without aggregation (order parameter).
- A53 Scale binding: the scale of the oscillators is declared.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapter on rhythmical excitation of the heart; chapter/page to confirm.
- S2: Michaels DC, Matyas EP and Jalife J, 1987, Mechanisms of sinoatrial pacemaker synchronization: a new hypothesis, Circulation Research 61(5):704 to 714.
- S3: Czeisler CA, Duffy JF, Shanahan TL et al., 1999, Stability, precision, and near-24-hour period of the human circadian pacemaker, Science 284(5423):2177 to 2181.
- S4: Reppert SM and Weaver DR, 2002, Coordination of circadian timing in mammals, Nature 418(6901):935 to 941.
- S5: Hammond C, Bergman H and Brown P, 2007, Pathological synchronization in Parkinson's disease: networks, models and treatments, Trends in Neurosciences 30(7):357 to 364.
- S6: Strogatz SH, 2000, From Kuramoto to Crawford: exploring the onset of synchronization in populations of coupled oscillators, Physica D 143(1 to 4):1 to 20.
- S7: Glikson M, Nielsen JC, Kronborg MB et al., 2021, 2021 ESC Guidelines on cardiac pacing and cardiac resynchronization therapy, European Heart Journal 42(35):3427 to 3520.
- S8: Kuramoto Y, 1984, Chemical Oscillations, Waves, and Turbulence, Springer.
- S9: Winfree AT, 2001, The Geometry of Biological Time, 2nd edition, Springer; chapters on phase resetting; page to confirm.
- S10: Deuschl G, Schade-Brittinger C, Krack P et al., 2006, A randomized trial of deep-brain stimulation for Parkinson's disease, New England Journal of Medicine 355(9):896 to 908.

## 24. Known gaps and limitations
Release finding: the definition is a process ("adjustment ... into"), but the parent Coupling BCSO:0279 is a relational entity; the locked state and the process of locking need separate handling, and Entrainment BCSO:0466 inherits the same tension. That DBS works by reducing beta synchrony is supported by recordings (S5), not established by the trial (S10), which tested clinical benefit only. The re-entrainment rate (about a day per hour of shift) is a rule of thumb graded moderate. Wanted link: Resonance BCSO:0878 (Tier 3) as a contrast class. Wanted relation: "locked to" between an oscillator and a drive or another oscillator, with ratio and phase; BCSOR:118 and BCSOR:117 are used as nearest fits.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
