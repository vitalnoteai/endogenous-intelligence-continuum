---
id: BCSO:0508
label: Refractory state
module: M18
parent: BCSO:0016
constraints: A02, A19, A37, A45
predicates: none
links:
  - BCSOR:111 BCSO:0503 | inhibits: while the system is refractory, the excitable disposition is suspended or attenuated
  - BCSOR:018 BCSO:0228 | constrained by: its duration is set by the recovery time constants of the underlying channels or resources
  - BCSOR:025 BCSO:0081 | contributes to: heterogeneous refractoriness is one of the conditions re-entrant arrhythmia requires
  - BCSOR:111 BCSO:0327 | inhibits: refractoriness caps the maximum rate at which excursions can be produced
  - BCSOR:109 BCSO:0229 | has phase: it divides into an absolute and a relative phase with different behaviour
  - BCSOR:064 BCSO:0470 | maps to: it is the extreme case of phase-dependent responsiveness, where responsiveness is zero
---
# BCSO:0508 Refractory state

## 1. Identity
ID BCSO:0508, label Refractory state, module M18 Multiscale, Network & Regime Dynamics, release parent BCSO:0016 System state, tier 2.
Release definition (RC-3.0 draft): "A post-excursion state of an excitable system during which threshold is raised or a further excursion cannot be triggered."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A system state over an interval, consistent with the parent System state BCSO:0016, and strictly a consequence of a preceding excursion, so its identity conditions include that excursion (A19). It is a state, not a disposition: the disposition is Excitability BCSO:0503, and the refractory state is a temporary alteration of it. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the preceding excursion, the absolute and relative phases with their durations, the threshold elevation during the relative phase, and the mechanism of recovery. Instances: the cardiac effective and relative refractory periods; the neuronal refractory period; the refractory period of a synapse after vesicle release; by extension, a cooldown in an engineered trigger.
- Excitability BCSO:0503: the disposition that the refractory state suspends; the two are defined in terms of each other and are kept separate so that threshold elevation can be time-resolved.
- Tolerance BCSO:0076 and Desensitization BCSO:0328 (M05): reduced response after repeated or sustained exposure, developing over many events and over minutes to days. The refractory state follows a single excursion and lasts milliseconds to seconds; the release's why_needed line says this distinction explicitly and it is the separating test.
- Phase-dependent responsiveness BCSO:0470 (M12): responsiveness varying with the phase of an ongoing cycle; the refractory state is the limiting case where responsiveness falls to zero.
- Saturation BCSO:0072: output at a ceiling because the input cannot drive it further. The refractory state is not a ceiling on amplitude but a prohibition on initiation, which is why rate rather than amplitude is what it limits.
- Exhaustion BCSO:0073: resource depletion with no further function. A refractory state resolves by itself with no resupply beyond local recovery kinetics.
- Fatigue BCSO:0333 (M05): a graded, recoverable state over minutes to days; the refractory state is all-or-none and brief.

## 4. Necessary conditions
- A preceding excursion in an excitable system: without it the state has no antecedent and the term does not apply (A19).
- A raised threshold or an absolute inability to trigger a further excursion, which is the definitional test.
- Spontaneous resolution over a time scale set by recovery kinetics, without external resupply.
- A declared stimulus form, since "threshold raised" is only measurable relative to a stimulus waveform (A45 for the reference).

## 5. Required attributes
- `system_ref`, `preceding_excursion_ref`, `absolute_phase_duration`, `relative_phase_duration`, `threshold_elevation_profile`, `stimulus_form` for which the threshold is stated, `recovery_mechanism`, `rate_dependence` (restitution), `scale` (A37), `time` (A02).

## 6. Connections
- is_a BCSO:0016 System state (release parent).
- inhibits (BCSOR:111) BCSO:0503 Excitability: the disposition is suspended during the absolute phase and attenuated during the relative phase.
- constrained by (BCSOR:018) BCSO:0228 Time constant: its duration is set by the recovery kinetics of the underlying channels or resources.
- contributes to (BCSOR:025) BCSO:0081 Pathological process: dispersion of refractoriness is one of the conditions for re-entry, together with slowed conduction and unidirectional block.
- inhibits (BCSOR:111) BCSO:0327 Throughput: the maximum rate of excursions is approximately the reciprocal of the refractory period, which is a hard rate ceiling.
- has phase (BCSOR:109) BCSO:0229 Phase: the absolute and relative phases are ordered intervals within the state.
- maps to (BCSOR:064) BCSO:0470 Phase-dependent responsiveness: the limiting case of that class.
- Incoming: Excitability BCSO:0503 is constrained by it; Limit cycle BCSO:0506 and Entrainment BCSO:0466 depend on it for their phase response structure.

## 7. Domain profile bindings
A clinical profile binds the measured intervals: the effective refractory period and relative refractory period are standard electrophysiology-study measurements in milliseconds at a stated drive cycle length, and the surface QT interval is their aggregate surrogate with its own LOINC-coded observation [S1, high]. The state itself is not coded; the intervals are.

## 8. Physiological exemplar
Cardiac muscle. During most of the ventricular action potential a second stimulus of any strength cannot produce a propagated response, because fast sodium channels are inactivated and recover only as the membrane repolarizes; this is the effective or absolute refractory period, lasting on the order of 200 to 250 milliseconds in ventricular myocardium, with a shorter relative refractory period of a few tens of milliseconds following it during which a stronger than normal stimulus can produce a weak, slowly conducted response [S2, high] [S3, high]. Atrial muscle has a considerably shorter refractory period than ventricular muscle, which is why the atria can sustain much higher rates, and the atrioventricular node's own long refractory period is what protects the ventricle during atrial fibrillation, a direct clinical use of the class [S2, high] [S3, high]. In neurons, the absolute refractory period of about 1 to 2 milliseconds sets a maximum firing rate of several hundred per second, and the mechanism is the same: sodium channel inactivation plus residual potassium conductance [S4, high]. Refractory period is rate-dependent, shortening as the drive rate rises (restitution), which couples it to arrhythmia at high rates [S3, high].

## 9. Failure and pathophysiology
Too short or too heterogeneous: dispersion of refractoriness across neighbouring tissue lets a wavefront find recovered tissue behind it, which with slowed conduction and unidirectional block completes the re-entry circuit; the condition is that the path length exceed the wavelength, conduction velocity multiplied by refractory period, so shortening refractoriness is pro-arrhythmic for re-entry [S3, high]. Too long, or prolonged inhomogeneously: a long action potential with regional dispersion permits early afterdepolarizations and torsade de pointes, which is the hazard of QT-prolonging drugs, so both directions are dangerous and in different ways [S3, high]. The reasoning failure is to treat prolongation of refractoriness as simply antiarrhythmic, which was the premise of class III drug development and is contradicted by the proarrhythmia of exactly that action.

## 10. Observables and measurement
Programmed stimulation: a drive train at a fixed cycle length followed by progressively earlier extrastimuli, with the effective refractory period reported as the longest coupling interval that fails to capture, at a stated stimulus strength and drive cycle length, since the value depends on both [S1, high] [S3, high]. In devices, the refractory period is a programmed blanking parameter. Aggregate surrogates on the surface electrocardiogram (QT, QTc) summarize repolarization across the whole ventricle and carry the dispersion information only indirectly, which is a scale limitation rather than a measurement error (A37).

## 11. Temporal behaviour
Milliseconds. Ventricular effective refractory period of roughly 200 to 250 milliseconds, atrial shorter, neuronal absolute refractory period of 1 to 2 milliseconds with a relative period of several more [S2, high] [S4, high]. The duration itself is rate-dependent through restitution and is shortened by catecholamines and by rapid pacing, and lengthened by class III antiarrhythmics and by hypokalaemia-associated repolarization changes, so an instance is a statement about conditions and not a constant [S3, high].

## 12. Clinical reasoning use
Question: can this tissue respond to the next stimulus, and does the pattern of recovery across the tissue permit excitation to feed itself? The error from ignoring the class is to treat a non-captured beat or a non-conducted P wave as pathology when it is normal protective refractoriness; the error from over-applying it is to assume that lengthening refractoriness everywhere is safe, when it is a proarrhythmic action in its own right [S3, high].

## 13. Intervention and pharmacological evidence
Class III antiarrhythmics (amiodarone, sotalol) prolong repolarization and refractoriness, and amiodarone reduces arrhythmic events but not all-cause mortality in most settings, while sotalol in the SWORD trial increased mortality after myocardial infarction, which is the clearest evidence that prolonging refractoriness is not in itself protective [Evidence: RCT] [S5, high]. Atrioventricular nodal blocking agents exploit the node's refractory period to control the ventricular rate in atrial fibrillation, which is the deliberate therapeutic use of the class [Evidence: guideline] [S6, high]. Overdrive pacing and extrastimulus techniques use refractoriness to terminate re-entrant circuits [Evidence: guideline] [S6, high].

## 14. Non-biological realization
Cooldown and rate-limiting windows, and spike refractoriness in neuromorphic hardware: after an event is emitted, a declared interval during which no further event can be emitted, imposed to prevent self-excitation and alert storms. The structural role is identical, to make the maximum event rate a property of the emitter rather than of the input, and to break cascades by denying immediate re-triggering. Mapping kind: mechanism-preserving for the post-event lockout structure; TM0. [authoring judgment]

## 15. Mathematical representation
In a conductance model, the refractory state is the region of state space in which the fast regenerative current cannot be recruited: for Hodgkin-Huxley-type kinetics, the inactivation variable h is near zero after a spike and recovers with its own time constant, so the stimulus current needed to reach threshold rises as a function of the time since the excursion, I_th(t) = I_th_infinity * g(t), with g diverging as t approaches the end of the absolute phase from above. In the FitzHugh-Nagumo reduction the refractory state is the part of the trajectory on the recovery branch where the slow variable w is elevated, so the system cannot cross the threshold manifold until w decays.
Two consequences are used operationally. First, the maximum excursion rate is f_max is approximately 1 divided by the total refractory period. Second, the re-entry condition is a geometric one: wavelength = conduction velocity multiplied by refractory period, and a circuit can sustain re-entry only if its path length exceeds the wavelength, which is why both a shortened refractory period and a slowed conduction velocity are proarrhythmic for re-entry [S3, high].

## 16. Parameters and ranges
- ventricular effective refractory period in healthy myocardium | ERP_v | about 200 to 250 | ms | [S2, high]
- relative refractory period of ventricular muscle | RRP_v | about 50 | ms | [S2, high]
- neuronal absolute refractory period | ARP_n | about 1 to 2 | ms | [S4, high]
- maximum excursion rate implied by a refractory period | f_max | approximately the reciprocal of the total refractory period | Hz | [authoring judgment]
- re-entry wavelength | lambda_reentry | conduction velocity multiplied by refractory period | cm | [S3, high]

## 17. Computational realization
A `RefractoryState` record `{system, preceding_excursion, absolute_phase, relative_phase, threshold_profile, stimulus_form, drive_cycle_length, restitution}`. RT05 (semantic validator) refuses to compare refractory-period values measured at different drive cycle lengths or stimulus strengths and refuses to read a non-captured stimulus as a failure of the effector when the tissue was refractory; RT07 (reasoning engine) uses the rate ceiling when predicting whether a stimulus train can be followed; RT11 (monitor) tracks measured refractory periods and their dispersion, which is the arrhythmia-relevant quantity, rather than the mean alone. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It qualifies P007 ActionAdmissible for any stimulating action, since an action delivered into the absolute refractory phase cannot have its intended effect and one delivered into the relative phase can be proarrhythmic, which is the formal basis of synchronized cardioversion. [authoring judgment]

## 19. Executable check
`validate_refractory(record)` refuses a refractory-period value stated without a stimulus strength and drive cycle length, refuses to classify a state as refractory with no preceding excursion recorded, and refuses to treat a graded recoverable performance decline over minutes as this class, returning fatigue or tolerance as candidates. `admissible_stimulus(t, record)` refuses a stimulus timed into the relative refractory phase where a synchronized alternative exists.

## 20. Falsifier
If a stimulus of ordinary strength delivered immediately after an excursion reliably produced a full, normally conducted further excursion, the system has no refractory state in this class's sense. If the measured interval did not shorten as the drive rate rose, the restitution behaviour attributed here does not hold for that tissue and the rate-dependence claim is wrong.

## 21. Competency questions
- Can this tissue respond to a stimulus now, and if not, when will it be able to?
- What is the maximum rate at which this system can produce excursions?
- Is refractoriness here uniform, or dispersed enough to support re-entry?

## 22. Axiom bindings
- A02 State-time binding: the state exists over an interval measured from the preceding excursion, and is meaningless without that time reference.
- A19 Sequence semantics: the preceding excursion is part of the identity conditions of the state, not merely context.
- A37 Multi-scale consistency: a cell-level refractory period and a surface-electrocardiogram repolarization interval are different-scale quantities and are not substituted for one another.
- A45 Reference contextuality: threshold elevation is relative to a declared stimulus form, strength and drive cycle length.

## 23. Source register
- S1: Josephson ME, 2015, Clinical Cardiac Electrophysiology: Techniques and Interpretations, 5th edition, Wolters Kluwer; measurement of refractory periods by programmed stimulation; edition and page to confirm.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; refractory period of cardiac muscle and of the conduction system; chapter and page to confirm.
- S3: Zipes DP, Jalife J and Stevenson WG (editors), 2018, Cardiac Electrophysiology: From Cell to Bedside, 7th edition, Elsevier; refractoriness, restitution, dispersion and re-entry; edition and page to confirm.
- S4: Hodgkin AL and Huxley AF, 1952, A quantitative description of membrane current and its application to conduction and excitation in nerve, Journal of Physiology 117(4):500 to 544.
- S5: Waldo AL, Camm AJ, deRuyter H et al., 1996, Effect of d-sotalol on mortality in patients with left ventricular dysfunction after recent and remote myocardial infarction (SWORD), Lancet 348(9019):7 to 12.
- S6: January CT, Wann LS, Alpert JS et al., 2014, AHA/ACC/HRS guideline for the management of patients with atrial fibrillation, Journal of the American College of Cardiology 64(21):e1 to e76; rate control and atrioventricular nodal refractoriness.

## 24. Known gaps and limitations
Release finding: the definition covers both "threshold is raised" and "a further excursion cannot be triggered", which are the relative and absolute phases, so the class contains two states with different behaviour under one name; the record splits them in the required attributes and links them through Phase BCSO:0229, but a reviewer may prefer two subclasses, since a stimulus into the relative phase is dangerous and one into the absolute phase is merely ineffective. The definition also omits rate dependence, which is the property that makes refractoriness arrhythmogenic, and omits dispersion across tissue, which is a population-of-units property rather than a property of one unit, so the clinically important quantity cannot be stated at the scale this class is written at. Wanted relation: a "dispersed across" or variance-over-units relation to express heterogeneity of a state across a tissue; nothing in the release expresses it, and BCSOR:025 contributes to Pathological process BCSO:0081 is the nearest available and loses the heterogeneity that does the causal work.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
