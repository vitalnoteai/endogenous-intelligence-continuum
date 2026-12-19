---
id: BCSO:0503
label: Excitability
module: M18
parent: Disposition
constraints: A30, A37, A56
predicates: none
links:
  - BCSOR:005 BCSO:0014 | realized in: the disposition is realized in the stereotyped excursion that a supra-threshold perturbation triggers
  - BCSOR:018 BCSO:0508 | constrained by: immediately after an excursion the refractory state suspends or raises the threshold
  - BCSOR:117 BCSO:0003 | quality of: excitability inheres in the component or tissue that bears it
  - BCSOR:024 BCSO:0091 | causes: in a coupled medium, supra-threshold excitation propagates as a cascade of excursions
  - BCSOR:027 BCSO:0634 | moderated by: modulatory state shifts the threshold and the shape of the excursion
  - BCSOR:028 BCSO:0081 | manifests as: pathologically it appears as re-entrant arrhythmia, seizure and other self-sustaining excitation
---
# BCSO:0503 Excitability

## 1. Identity
ID BCSO:0503, label Excitability, module M18 Multiscale, Network & Regime Dynamics, release parent Disposition (upper level), tier 2.
Release definition (RC-3.0 draft): "A system quality whereby a perturbation exceeding a threshold triggers a large stereotyped excursion before return to rest, while subthreshold perturbations decay."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A disposition, as the release parent states, although the definition calls it a quality: it is a standing property of a system that is realized only when a sufficient perturbation arrives. The excursion it produces is a process, and the post-excursion window is a state (Refractory state BCSO:0508); the three together are what makes an excitable medium behave as it does. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the state variables, the resting state, the threshold in stated units, the excursion (amplitude, duration, shape) and the return to rest. Instances: the neuronal and cardiac action potential; calcium waves; immune activation cascades; an epidemic above the threshold for spread.
- Bistability and regime shift BCSO:0287: after a supra-threshold perturbation a bistable system stays in the new state. An excitable system returns to rest by itself, which is the separating test and the reason excitability is not the same as a tipping point.
- Limit cycle BCSO:0506: self-sustained periodic excursions with no trigger. An excitable system is quiescent until perturbed; raise a parameter and many excitable systems become oscillatory, so the two are neighbours across a bifurcation rather than variants of each other.
- Refractory state BCSO:0508: the post-excursion window. It is what makes the excursion a one-shot event and what gives an excitable medium its wave behaviour.
- Positive feedback BCSO:0036: the mechanism of the upstroke; excitability is the system-level consequence of fast positive feedback with slower negative feedback.
- Sensitization BCSO:0330: a change in responsiveness over exposures. Excitability is the all-or-none threshold structure at one moment, and sensitization changes it.
- Amplification BCSO:0651 (M22): gain on a graded signal; excitability is explicitly not graded, which is the reason the class exists.

## 4. Necessary conditions
- A stable resting state to which the system returns: without it the system is oscillatory or bistable, not excitable.
- A threshold: subthreshold perturbations decay, which is the second half of the definition and is as much a part of it as the excursion.
- A stereotyped, largely perturbation-independent excursion: if the response scales with the input it is a graded response, not an excitable one.
- Separation of time scales, with fast positive feedback and slower recovery, which is what produces both the excursion and the refractory window.

## 5. Required attributes
- `system_ref`, `state_variables[]` with units, `resting_state`, `threshold` with unit and the stimulus form it is defined for, `excursion` (amplitude, duration, shape), `refractory_period` (absolute and relative), `coupling` where the medium is spatial, `modulators[]`, `scale` (A37), `time` (A02).

## 6. Connections
- is_a Disposition (release parent, upper level).
- realized in (BCSOR:005) BCSO:0014 Process: the excursion, for example an action potential, is the realizing process.
- constrained by (BCSOR:018) BCSO:0508 Refractory state: the disposition is suspended or attenuated immediately after an excursion.
- quality of (BCSOR:117) BCSO:0003 Component: it inheres in a bearer, a cell or tissue, and is attributed at that scale.
- causes (BCSOR:024) BCSO:0091 Cascade: in a coupled medium each excursion excites its neighbours, which is wave propagation (A14: asserted under the reaction-diffusion model in field 15).
- moderated by (BCSOR:027) BCSO:0634 Modulatory state: neuromodulators, electrolytes, temperature and drugs shift the threshold.
- manifests as (BCSOR:028) BCSO:0081 Pathological process: re-entry and seizure are excitability plus a geometry and a refractory structure that let excitation feed itself.
- Incoming: Refractory state BCSO:0508 inhibits it; Limit cycle BCSO:0506 is its oscillatory neighbour across a bifurcation.

## 7. Domain profile bindings
A clinical profile can bind the measured electrophysiological quantities: pacing threshold, strength-duration curves, chronaxie and rheobase have established units and procedures in cardiac and neurophysiology, and device profiles already carry capture threshold in volts at a stated pulse width [S1, high]. The disposition itself has no code, and the record binds the measurements rather than the quality.

## 8. Physiological exemplar
The cardiac ventricular action potential. At rest the membrane sits near minus 85 to minus 90 millivolts; a depolarizing stimulus that brings the membrane to about minus 65 to minus 70 millivolts opens fast sodium channels, whose regenerative current carries the upstroke at several hundred volts per second to about plus 20 millivolts, followed by a plateau carried by L-type calcium current opposed by potassium currents, then repolarization, with a total duration of roughly 200 to 400 milliseconds in ventricular myocardium [S2, high] [S3, high]. Subthreshold stimuli produce only a local electrotonic response that decays. The neuronal case is the Hodgkin-Huxley squid axon, where the same structure was first measured and modelled: fast regenerative sodium conductance, slower potassium conductance and inactivation producing an all-or-none spike and a refractory period [S4, high]. In the haemorrhage case excitability enters through the electrolyte and perfusion derangements of massive transfusion and shock: hyperkalaemia raises resting potential and inactivates sodium channels, flattening the upstroke and slowing conduction, hypocalcaemia from citrate changes the plateau, and both change the threshold rather than the clinician's management of the bleeding [S3, high] [authoring judgment].

## 9. Failure and pathophysiology
Two directions of failure. Too little: conduction block, bradyarrhythmia, failure of capture, where threshold has risen or regenerative current is lost (hyperkalaemia, sodium-channel blockade, ischaemia). Too much, or more precisely badly organized: re-entry, where a region of unidirectional block and slowed conduction lets a wavefront re-excite tissue that has recovered, requiring that the path length exceed the wavelength, which is conduction velocity multiplied by refractory period; this is the mechanism of most sustained tachyarrhythmias [S3, high]. Seizure is the cortical counterpart, with loss of inhibitory restraint over an excitable network [S5, moderate]. The reasoning failure is to treat excitability as a single dial, so that "more excitable" is assumed to mean "more arrhythmia", when the arrhythmia substrate depends on the interaction of excitability, conduction velocity, refractoriness and geometry (A37 keeps the cell and tissue claims separate).

## 10. Observables and measurement
Threshold: the strength-duration relation, summarized by rheobase (the minimum current for an infinitely long pulse) and chronaxie (the duration at twice rheobase), and in clinical devices as capture threshold in volts at a stated pulse width [S1, high] [S3, high]. The excursion: action potential amplitude, upstroke velocity (dV/dt max), duration at 90 per cent repolarization (APD90), measured by microelectrode or optical mapping. Conduction velocity in the tissue, in centimetres per second. The surface electrocardiogram gives only aggregate surrogates (QRS duration for conduction, QT interval for repolarization) and these are population-level summaries of a cell-level property, which is where scale errors enter.

## 11. Temporal behaviour
Milliseconds: the cardiac ventricular excursion lasts about 200 to 400 milliseconds with an absolute refractory period covering most of it, and the neuronal spike about 1 to 2 milliseconds with a refractory period of a few milliseconds [S2, high] [S4, high]. Threshold itself changes over longer times with modulation, electrolytes, ischaemia and drugs, so an instance must state when the threshold was measured. The rate dependence is itself diagnostic: action potential duration shortens as rate rises (restitution), which couples this class to Refractory state BCSO:0508 and to rate-dependent arrhythmia.

## 12. Clinical reasoning use
Question: will this tissue respond to a stimulus at all, and if it does, will the excitation stay organized? The error from ignoring the class is treating a conduction problem and a repolarization problem as one "arrhythmia risk"; the error from over-applying it is predicting arrhythmia from a cell-level change without the tissue-level substrate that re-entry requires [S3, high].

## 13. Intervention and pharmacological evidence
Antiarrhythmic drugs act directly on the determinants of this class: sodium-channel blockers reduce upstroke velocity and conduction, potassium-channel blockers prolong repolarization and refractoriness, and the Vaughan Williams classes are organized around exactly these actions [Evidence: mechanistic] [S3, high]. The clinical lesson is that the mechanism does not predict the outcome: in CAST, class I agents suppressed ectopy and increased mortality after myocardial infarction, which is the standing warning against treating an excitability variable as the endpoint [Evidence: RCT] [S6, high]. Correcting hyperkalaemia with calcium stabilizes the membrane and restores conduction within minutes, a mechanistically direct intervention [Evidence: expert consensus] [S3, high].

## 14. Non-biological realization
Spiking neural units, event triggers with debounce, and cascading alert systems: a threshold, an all-or-none output, and a cooldown that prevents re-triggering. The structure transfers exactly, which is why spiking network models and neuromorphic hardware are built from it; what does not transfer is the biophysical origin of the threshold, so parameter values do not carry over. Mapping kind: mechanism-preserving for the threshold-excursion-refractory structure; TM0. [authoring judgment]

## 15. Mathematical representation
The canonical reduced model is FitzHugh-Nagumo: dv/dt = v - v^3/3 - w + I, dw/dt = epsilon * (v + a - b * w), with epsilon much smaller than 1 giving the fast-slow separation. For I below the threshold the system has a stable fixed point and small perturbations decay; a perturbation that crosses the middle branch of the v-nullcline produces a large excursion around the slow manifold before return, which is excitability. Raising I past a Hopf bifurcation converts the resting state into a limit cycle, which is the formal statement of the neighbour relation with BCSO:0506. In space, the reaction-diffusion form dv/dt = D * laplacian(v) + f(v, w) supports travelling waves with velocity set by D and by the upstroke kinetics, and the re-entry condition is that the path length exceed the wavelength, wavelength = conduction velocity multiplied by refractory period. The full biophysical form is Hodgkin-Huxley: C * dV/dt = -g_Na * m^3 * h * (V - E_Na) - g_K * n^4 * (V - E_K) - g_L * (V - E_L) + I [S4, high].

## 16. Parameters and ranges
- resting membrane potential of ventricular myocardium | V_rest | about -85 to -90 | mV | [S2, high]
- threshold potential for the fast sodium upstroke in ventricular myocardium | V_thresh | about -65 to -70 | mV | [S2, high]
- ventricular action potential duration | APD | about 200 to 400 | ms | [S2, high]
- neuronal action potential duration | APD_neuron | about 1 to 2 | ms | [S4, high]
- fast-slow separation parameter in the FitzHugh-Nagumo model | epsilon | much less than 1 (for example 0.08 in the classical parameterization) | dimensionless | [authoring judgment]
- re-entry condition | cond_reentry | path length greater than conduction velocity multiplied by refractory period | cm | [S3, high]

## 17. Computational realization
An `Excitability` record `{system, variables, resting_state, threshold with stimulus form, excursion, refractory_period, coupling, modulators, scale}`, with a simulatable model reference where one exists. RT07 (reasoning engine) uses it to decide whether a stimulus will produce a response at all before reasoning about the response; RT05 (semantic validator) refuses to carry a cell-level threshold claim to a tissue-level propagation claim without the conduction and refractoriness terms (A37); RT11 (monitor) tracks the measured threshold over time, since a rising capture threshold is a device and tissue warning. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It conditions P001 Viable in profiles where electrical excitability is a hard invariant (a heart that cannot be excited is not viable), and it supplies the threshold term that any alerting or stimulation action in P007 ActionAdmissible depends on. [authoring judgment]

## 19. Executable check
`validate_excitability(record)` refuses a record with no threshold or no stimulus form for which the threshold is defined, refuses one whose response amplitude scales with stimulus strength, which is a graded response and not this class, and refuses a re-entry claim that does not state conduction velocity and refractory period. It returns UNKNOWN rather than FALSE when only subthreshold stimuli were tested.

## 20. Falsifier
If stimuli of increasing strength produced responses whose amplitude increased smoothly with stimulus strength, with no threshold and no stereotyped excursion, the system is not excitable in this class's sense. If, after a supra-threshold excursion, the system did not return to the resting state without further input, it is bistable rather than excitable and the record is wrong about it.

## 21. Competency questions
- Will a stimulus of this strength and duration produce a response, or decay?
- Once excitation starts, will it stay organized or can it re-excite tissue behind it?
- Which modulator, electrolyte or drug has moved the threshold in this patient?

## 22. Axiom bindings
- A30 Counterexample obligation: a graded response to graded stimuli is the stated counterexample that would remove a system from this class.
- A37 Multi-scale consistency: a cell-level threshold claim is not projected to tissue-level propagation without conduction and refractoriness.
- A56 Regime awareness: excitable, oscillatory and bistable regimes are neighbours in parameter space, so a model fitted in one does not extrapolate into another.

## 23. Source register
- S1: Geddes LA and Bourland JD, 1985, The strength-duration curve, IEEE Transactions on Biomedical Engineering 32(6):458 to 459.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; cardiac muscle action potential, refractory period and rhythmical excitation; chapter and page to confirm.
- S3: Zipes DP, Jalife J and Stevenson WG (editors), 2018, Cardiac Electrophysiology: From Cell to Bedside, 7th edition, Elsevier; excitability, conduction, refractoriness and re-entry; edition and page to confirm.
- S4: Hodgkin AL and Huxley AF, 1952, A quantitative description of membrane current and its application to conduction and excitation in nerve, Journal of Physiology 117(4):500 to 544.
- S5: Izhikevich EM, 2007, Dynamical Systems in Neuroscience: The Geometry of Excitability and Bursting, MIT Press; excitability classes and bifurcations; chapter and page to confirm.
- S6: Echt DS, Liebson PR, Mitchell LB et al., 1991, Mortality and morbidity in patients receiving encainide, flecainide, or placebo: the Cardiac Arrhythmia Suppression Trial, New England Journal of Medicine 324(12):781 to 788.

## 24. Known gaps and limitations
Release finding: the definition calls excitability a "system quality" while the release parent is Disposition; quality and disposition are different upper-level categories, and the record follows the parent and notes the mismatch, which a reviewer should resolve one way or the other. The definition requires return to rest, which correctly excludes bistability but also excludes bursting and the oscillatory regime that the same tissue enters when a parameter changes, so the class cannot describe the transition that matters most clinically (quiescent myocardium becoming an automatic focus); the neighbour relation to Limit cycle BCSO:0506 carries that instead. Threshold is in the definition without a stimulus form, and a threshold is only defined relative to a stimulus waveform, which the record adds as a required attribute. Wanted link: to Oscillation BCSO:0467 and Endogenous oscillator BCSO:0464 in M12, both Tier 2 and in scope, through a "becomes under parameter change" relation that the release does not have; BCSOR:066 has boundary condition is the nearest and was not used because it would misstate the direction.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
