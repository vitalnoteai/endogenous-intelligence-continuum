---
id: BCSO:0633
label: Modulatory signal
module: M22
parent: BCSO:0854
constraints: A01, A02, A04, A53
predicates: none
links:
  - BCSOR:121 BCSO:0312 | modulates: a modulatory signal changes the gain of a receiver's input-output function
  - BCSOR:121 BCSO:0675 | modulates: modulatory signals set how readily lasting change occurs
  - BCSOR:003 BCSO:0631 | a modulatory signal participates in gain modulation
  - BCSOR:003 BCSO:0632 | a modulatory signal participates in learning-rate modulation
  - BCSOR:001 BCSO:0634 | part of: the tonic levels of modulatory signals make up the modulatory state
  - BCSOR:102 BCSO:0104 | indicator of: cholinergic and noradrenergic levels track estimated uncertainty
  - BCSOR:120 BCSO:0635 | binds: a modulatory signal acts by binding receptors on its receivers
---
# BCSO:0633 Modulatory signal

## 1. Identity
ID BCSO:0633, label Modulatory signal, module M22 Signalling & Neuromodulation, parent BCSO:0854 Signal (RC-3.0 draft addition, Tier 1).
Definition: "Signal that alters how receivers process driver signals, changing gain, excitability, plasticity or timing rather than conveying content (neuromodulator in neural realization)."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A signal, individuated by its functional role rather than its physical form: the same molecule can be a driver at one synapse and a modulator at another. Parent Signal BCSO:0854 fits; the driver-modulator distinction is a role distinction (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is a signal whose effect on a receiver is a change in how that receiver processes its other inputs: noradrenaline from the locus coeruleus setting cortical gain, acetylcholine from the basal forebrain setting the weight of sensory evidence against prior expectation, dopamine gating plasticity, cortisol permitting catecholamine action.
- Driver signal BCSO:0640 (Tier 2): carries the content the receiver computes with. Test: remove it and the output has no input, as opposed to the same input processed differently.
- Reference signal BCSO:0028: the target a controller tracks. A modulatory signal changes the controller, not its set point, unless it moves the set point explicitly.
- Signalling messenger BCSO:0637: the entity released. The modulatory signal is the varying quantity it carries.
- Control action BCSO:0033: a first-order action on the plant. Modulation is second order, acting on the mapping from input to action.
- Prediction error BCSO:0677: a content-bearing error signal; it is a driver for learning, though phasic dopamine serves both roles.

## 4. Necessary conditions
- A receiver that processes other (driver) signals. With nothing to modulate, there is no modulatory role.
- An effect on a processing property (gain, threshold, excitability, plasticity, timing), not on the content of the output alone.
- Selectivity-preserving: it changes how much or how readily, not what the receiver is selective for (otherwise it is reconfiguration, BCSO:0646).

## 5. Required attributes
- `carrier_ref` (messenger), `source_ref` (emitter), `receivers[]`, `modulated_property` (gain, threshold, plasticity, timing).
- `tonic_level` and `phasic_component`, `scale` of action (synapse, circuit, whole system; A53), `time` (A02).

## 6. Connections
- is_a BCSO:0854 Signal (parent).
- modulates (BCSOR:121) BCSO:0312 Gain: noradrenaline raises the slope of the input-output function of its receivers.
- modulates (BCSOR:121) BCSO:0675 Plasticity: dopamine and acetylcholine set how readily lasting change occurs.
- participates in (BCSOR:003) BCSO:0631 Gain modulation: the signal is the agent of that process.
- participates in (BCSOR:003) BCSO:0632 Learning-rate modulation: the same signal can set the update size.
- part of (BCSOR:001) BCSO:0634 Modulatory state: the joint tonic levels form the state.
- indicator of (BCSOR:102) BCSO:0104 Uncertainty: cholinergic and noradrenergic levels have been proposed to track expected and unexpected uncertainty.
- binds (BCSOR:120) BCSO:0635 Receptor: adrenergic, cholinergic and dopaminergic receptors are the sites of action.

## 7. Domain profile bindings
Not warranted: the modulatory role is assigned per circuit and per receptor, so no terminology code names it; the carrying substances have codes that belong to the messenger class instead.

## 8. Physiological exemplar
Locus coeruleus noradrenaline is the canonical modulatory signal: a small nucleus projecting diffusely, with tonic and phasic modes, raising the responsiveness of its targets without supplying their content [S1, moderate] [S2, moderate]. In haemorrhage the same molecule is a driver of vascular tone at alpha-1 receptors in the periphery and a modulator of cortical processing centrally, which shows that the distinction is role-based, not molecular [S3, high] [authoring judgment].

## 9. Failure and pathophysiology
Too little modulatory signal gives an unresponsive, low-gain system (sedation, hypoactive delirium); too much gives distractibility, instability and noise amplification; the dose-performance relation is non-monotonic (inverted-U) [S2, moderate] [S4, moderate]. A specific failure is loss of phasic contrast: raising the tonic level compresses the dynamic range available for event-locked signals, so an agent that raises baseline can impair the signal it was meant to strengthen [S2, moderate].

## 10. Observables and measurement
In humans, indirect: pupil diameter (mm) covaries with noradrenergic activity and is used as a proxy; plasma or CSF metabolite levels (MHPG, HVA) are coarse; receptor occupancy by PET is available in research [S2, moderate] [S5, moderate]. All of these are proxies and must not be identified with the signal (A03). [authoring judgment]

## 11. Temporal behaviour
Two components: a tonic level varying over minutes to hours (and with the sleep-wake cycle) and phasic transients lasting hundreds of milliseconds to seconds locked to events [S2, moderate]. Volume transmission makes the spatial reach broad and the offset slow relative to synaptic transmission [S1, moderate].

## 12. Clinical reasoning use
Question: is this patient's processing failure a content failure or a modulatory one? The error from ignoring the class is treating delirium, sedation or inattention as a deficit of specific functions rather than as a shifted operating mode, and missing that the fix is to move the modulatory state rather than to repair a module [S4, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Drugs act directly on modulatory signals: noradrenaline reuptake inhibitors and stimulants raise catecholaminergic signalling, alpha-2 agonists such as dexmedetomidine reduce locus coeruleus output, and anticholinergic burden reduces cholinergic signalling and is associated with delirium in older patients [Evidence: observational] [S6, moderate]. Dexmedetomidine produces sedation with retained arousability, consistent with a modulatory rather than a driver action [Evidence: mechanistic] [S7, moderate]. Guidelines recommend avoiding deliriogenic anticholinergic agents in critical illness [Evidence: guideline] [S8, moderate].

## 14. Non-biological realization
A hyperparameter or control signal broadcast to computation modules: softmax inverse temperature, an optimiser step-size schedule, or a gating scalar, each changing how a module processes its inputs without supplying them [authoring judgment]. Mapping kind: functional; TM0. The honest counterparts are inverse temperature for gain, learning-rate schedule for plasticity, and attention temperature for selectivity sharpness; the mapping breaks where neuromodulators also change set points and network configuration, which a hyperparameter does not.

## 15. Mathematical representation
For a receiver with driver input x and output y = f(w·x + b), a modulatory signal m enters as y = f(g(m)·(w·x) + b − θ(m)), with g the gain function and θ a threshold shift; a plasticity-modulating signal enters the update rule Δw = α(m)·e·δ with e an eligibility trace and δ a prediction error. The defining property is ∂y/∂x depending on m, while the selectivity direction w/|w| does not.

## 16. Parameters and ranges
- gain multiplier set by a modulatory signal | g(m) | 0.5 to 2 relative to baseline (illustrative modelling range) | dimensionless | [authoring judgment]
- threshold shift | theta(m) | profile-specific, signed | same unit as driver input | [authoring judgment]
- phasic transient duration | tau_phasic | 0.1 to 1 | s | [S2, moderate]
- tonic level time scale | tau_tonic | minutes to hours | min | [S2, moderate]
- pupil diameter as noradrenergic proxy | d_pupil | about 2 to 8 | mm | [S5, moderate]

## 17. Computational realization
A `ModulatorySignal` channel `{id, carrier, source, receivers[], property, tonic, phasic, scale}` held outside the data path and read by the modules it tunes. RT03 resolves the channel and its receivers; RT05 refuses a modulatory claim whose declared effect is on output content rather than on a processing property, and refuses a channel with no receivers; RT06 records tonic and phasic components separately so that loss of phasic contrast at a high tonic level is detectable; RT09 treats a change in a modulatory channel as a parameter change needing the same authority as any other state mutation (A25 is not bound here, but the kernel rule follows the same logic). [authoring judgment]

## 18. Predicate roles
No predicate names Modulatory signal in its source basis. Modulatory signals set the gain of the compensatory effectors that P002 Compensated reads, and a modulatory explanation of nonresponse (for example receptor-level blunting) is one of the reassessment grounds in P017 ReassessmentRequired [S9, high]. [authoring judgment]

## 19. Executable check
`validate_modulatory_signal(m)` refuses a signal with no declared receiver, refuses one whose declared effect is a change in output content rather than in a processing property, refuses a gain claim without the operating point, and refuses to add a phasic component that exceeds the declared dynamic range above the tonic level.

## 20. Falsifier
If clamping the signal at a fixed level left every receiver's input-output slope, threshold and plasticity unchanged while the receivers' outputs still tracked their drivers, the signal was not modulatory for those receivers.

## 21. Competency questions
- Which processing property does this signal change, in which receivers, and at what scale?
- Is a behavioural change due to a changed input or to a changed way of processing inputs?
- Does raising the tonic level reduce the phasic contrast this task needs?

## 22. Axiom bindings
- A01 Contextualized identity: the driver-modulator role is assigned inside a declared circuit and context.
- A02 State-time binding: tonic and phasic levels are time indexed.
- A04 Targeted regulation: where the signal moves a set point, that target is declared separately from the gain change.
- A53 Scale binding: the scale at which the signal acts (synapse, circuit, system) is declared, since diffuse signals act across scales.

## 23. Source register
- S1: Agnati LF, Fuxe K et al., 1995 and later reviews on volume transmission; see Fuxe K et al., 2007, From the Golgi-Cajal mapping to the transmitter-based characterization of the neuronal networks leading to two modes of brain communication, Brain Research Reviews 55(1):17 to 54.
- S2: Aston-Jones G and Cohen JD, 2005, An integrative theory of locus coeruleus-norepinephrine function: adaptive gain and optimal performance, Annual Review of Neuroscience 28:403 to 450.
- S3: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenergic agonists chapter; edition and page to confirm.
- S4: Arnsten AFT, 2009, Stress signalling pathways that impair prefrontal cortex structure and function, Nature Reviews Neuroscience 10(6):410 to 422.
- S5: Joshi S and Gold JI, 2020, Pupil size as a window on neural substrates of cognition, Trends in Cognitive Sciences 24(6):466 to 480.
- S6: Campbell N et al., 2009, The cognitive impact of anticholinergics: a clinical review, Clinical Interventions in Aging 4:225 to 233.
- S7: Nelson LE et al., 2003, The alpha2-adrenoceptor agonist dexmedetomidine converges on an endogenous sleep-promoting pathway to exert its sedative effects, Anesthesiology 98(2):428 to 436.
- S8: Devlin JW et al., 2018, Clinical practice guidelines for the prevention and management of pain, agitation/sedation, delirium, immobility, and sleep disruption in adult patients in the ICU, Critical Care Medicine 46(9):e825 to e873.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P002 and P017.

## 24. Known gaps and limitations
The driver-modulator distinction is a role, but the release makes Modulatory signal and Driver signal BCSO:0640 sibling subclasses of Signal, which forces a molecule to be typed rather than its role in a circuit; BCSOR:110 bears role would express it better. The clause "rather than conveying content" is too strong for phasic dopamine and noradrenaline, which carry prediction-error and salience content while also modulating. Wanted links (Tier 2): BCSOR:121 modulates BCSO:0640 Driver signal; BCSOR:001 has part BCSO:0658 Tonic signalling and BCSO:0649 Phasic signalling.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
