---
id: BCSO:0640
label: Driver signal
module: M22
parent: BCSO:0854
constraints: A01, A02, A03
predicates: none
links:
  - BCSOR:121 BCSO:0633 | modulated by: a modulatory signal changes how the receiver processes the driver signal without supplying its content
  - BCSOR:003 BCSO:0656 | driver signals are typically carried by fast, addressed synaptic transmission
  - BCSOR:003 BCSO:0034 | baroreceptor afferent firing is the driver signal carrying arterial pressure information around the baroreflex
  - BCSOR:117 BCSO:0370 | has quality: a driver signal has a signal-to-noise ratio on its channel
---
# BCSO:0640 Driver signal

## 1. Identity
ID BCSO:0640, label Driver signal, module M22 Signalling & Neuromodulation, parent BCSO:0854 Signal (RC-3.0 draft addition, Tier 2).
Definition: "Signal that conveys the primary content a receiver processes, directly determining its output (fast ionotropic neurotransmission in neural realization)."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A signal (a time-varying quantity carrying information), distinguished by its role at a receiver. The parent Signal BCSO:0854 fits; "driver" is relative to a declared receiver, so the same fibre can drive one target and modulate another. [authoring judgment]

## 3. Scope and distinctions
An instance names the receiver and the content conveyed: retinal input to thalamic relay cells of the lateral geniculate nucleus, carrying the visual image; baroreceptor afferent firing into the nucleus tractus solitarius, carrying arterial pressure.
- Modulatory signal BCSO:0633: changes gain, excitability, plasticity or timing of the receiver's processing; removing it alters how, not what, the receiver signals. Test: does the receiver's output track the signal's content (receptive field) or only scale?
- Reference signal BCSO:0028: a set point compared with a measurement; a driver is the measured content itself.
- Synaptic transmission BCSO:0656: the transmission mode; drivers usually but not always use it.

## 4. Necessary conditions
- The receiver's output content is determined by the signal: removing it abolishes the receiver's information-bearing response. Without this it is modulatory.
- A declared receiver; driver status is relational.

## 5. Required attributes
- `receiver_ref`, `content` (what is encoded), `channel` (synaptic, line, bus), `timescale`, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0854 Signal (parent).
- modulated by (BCSOR:121) BCSO:0633 Modulatory signal: cholinergic and noradrenergic inputs change thalamic relay mode without supplying the image.
- participates in (BCSOR:003) BCSO:0656 Synaptic transmission: retinogeniculate synapses are fast ionotropic glutamatergic synapses.
- participates in (BCSOR:003) BCSO:0034 Feedback: baroreceptor afferents drive the baroreflex controller.
- has quality (BCSOR:117) BCSO:0370 Signal-to-noise ratio: the fidelity of driver content on its channel.

## 7. Domain profile bindings
Not warranted: driver signal is a functional role distinction from systems neuroscience with no clinical terminology code in any current domain profile.

## 8. Physiological exemplar
Sherman and Guillery distinguished drivers, such as retinal afferents to the lateral geniculate nucleus, which determine relay-cell receptive fields and act through ionotropic receptors with large synaptic potentials, from modulators, such as layer 6 corticothalamic and brainstem inputs, which act partly through metabotropic receptors and change response mode [S1, high]. In the circulation, carotid sinus and aortic baroreceptor firing is the driver content of the baroreflex, whose loss after denervation leaves arterial pressure highly variable [S2, moderate].

## 9. Failure and pathophysiology
Loss of the driver removes content: a deafferented relay has no receptive field; baroreceptor denervation (for example after carotid surgery or radiotherapy) gives labile blood pressure [S2, moderate]. Reasoning fails when a modulator change (sedation lowering responsiveness) is interpreted as loss of the driver content itself [authoring judgment].

## 10. Observables and measurement
Driver content is measured as the signal itself in its channel: afferent nerve firing (impulses per second), sensory evoked potentials, or in clinical practice the physiological variable the driver encodes [S2, moderate]. Driver versus modulator status is established experimentally by receptive-field and receptor-pharmacology tests [S1, high].

## 11. Temporal behaviour
Drivers are fast, with millisecond synaptic latencies and responses that follow input transients; modulatory effects develop and persist over hundreds of milliseconds to minutes [S1, high].

## 12. Clinical reasoning use
Question: is a changed output due to changed content (the driver) or changed processing (a modulator)? Ignoring the distinction leads to treating, for example, sedation-related blunting of reflex responses as loss of the sensed variable [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: drugs act on drivers only through the transmission mechanism or receptor, which Synaptic transmission BCSO:0656 and Receptor BCSO:0635 carry, not on the driver role.

## 14. Non-biological realization
The input activations or data flowing through a network's main computation, as distinct from hyperparameters or gating signals that scale it [authoring judgment]. Mapping kind: functional; TM0. The neural criterion based on receptor type (ionotropic versus metabotropic) has no counterpart.

## 15. Mathematical representation
Receiver output y(t) = g_m(t) · F(x_d(t)) + b_m(t), where x_d is the driver input and F the receiver's content mapping; modulators enter through gain g_m and offset b_m. A signal is a driver for this receiver when ∂y/∂x_d carries the receptive-field structure (y's information about the source is mainly mutual information with x_d). [authoring judgment]

## 16. Parameters and ranges
Not warranted: driver signals have no class-level constants; their parameters are those of the specific channel and receiver, which a profile declares.

## 17. Computational realization
A `Signal` with `role = driver` and `receiver_ref`. RT07 (reasoning engine) attributes output changes first to driver content, then to modulators; RT05 refuses an instance with no receiver or with a declared role that contradicts the content mapping. [authoring judgment]

## 18. Predicate roles
No predicate names Driver signal in its source basis. Driver content (the sensed variable) is the observable input to P002 Compensated and P004 Decompensated through the indicators it carries [S3, high]. [authoring judgment]

## 19. Executable check
`validate_driver(s)` refuses an instance with no receiver, refuses a driver role when removing the signal leaves the receiver's content-bearing output unchanged, and refuses the same signal being typed both driver and modulator for the same receiver without a stated condition.

## 20. Falsifier
If silencing the declared driver left the receiver's receptive field or content-bearing output intact while only gain fell, the signal was modulatory for that receiver, not a driver.

## 21. Competency questions
- Which input determines what this receiver signals?
- Is the observed change a change of content or of processing?

## 22. Axiom bindings
- A01 Contextualized identity: driver status exists only relative to a declared receiver.
- A02 State-time binding: the driver is a time-indexed signal.
- A03 Observation-state separation: a measured afferent rate is evidence about the encoded variable, not the variable itself.

## 23. Source register
- S1: Sherman SM, Guillery RW, 1998, On the actions that one nerve cell can have on another: distinguishing "drivers" from "modulators", Proceedings of the National Academy of Sciences USA 95(12):7121 to 7126.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; nervous regulation of the circulation chapter; edition and page to confirm.
- S3: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P002 and P004.

## 24. Known gaps and limitations
The parenthetical "fast ionotropic neurotransmission" ties a functional definition to one neural mechanism; some drivers are not ionotropic and some ionotropic inputs are modulatory, so the record treats the parenthetical as typical, not necessary. Relation wished for: "drives / driven by" (signal to receiver), which participates in only approximates.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
