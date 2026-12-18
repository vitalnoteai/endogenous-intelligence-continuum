---
id: BCSO:0649
label: Phasic signalling
module: M22
parent: BCSO:0638
constraints: A02, A03, A56
predicates: none
links:
  - BCSOR:003 BCSO:0708 | phasic dopamine bursts and pauses participate in carrying the reward prediction error
  - BCSOR:105 BCSO:0657 | triggers: a phasic modulator transient is the third factor that gates eligible plasticity
  - BCSOR:121 BCSO:0658 | modulated by: a raised tonic level compresses the contrast available to phasic events
  - BCSOR:117 BCSO:0370 | has quality: phasic encoding depends on the transient's signal-to-noise ratio against the tonic baseline
---
# BCSO:0649 Phasic signalling

## 1. Identity
ID BCSO:0649, label Phasic signalling, module M22 Signalling & Neuromodulation, parent BCSO:0638 Signalling process (RC-3.0 draft addition, Tier 2).
Definition: "Brief, event-locked transient increase or pause in a signal encoding a discrete event, error or salience."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process: a short, time-locked episode of signalling, defined against a baseline. Parent Signalling process BCSO:0638 fits, although the definition reads as a description of the signal's time course rather than of a release-recognition process. [authoring judgment]

## 3. Scope and distinctions
An instance names the signal, the event it is locked to, its duration and the baseline it departs from: a midbrain dopamine burst after an unexpected reward; a dopamine pause after omission; a locus coeruleus phasic response to a target stimulus.
- Tonic signalling BCSO:0658: sustained baseline encoding context. Test: is the episode time-locked to a discrete event and brief relative to the baseline's variation?
- Pulsatile signalling (Tier 3, BCSO:0666): regular pulses whose frequency encodes information, not event-locked transients.
- Prediction error BCSO:0677 and Reward prediction error BCSO:0708: the quantity encoded; phasic signalling is one way to carry it.

## 4. Necessary conditions
- Brief departure from baseline, time-locked to an identified event.
- Return towards baseline; an episode that does not return is a tonic shift.
- A declared baseline against which the transient is defined.

## 5. Required attributes
- `signal_ref`, `event_ref`, `direction` (burst or pause), `amplitude` relative to baseline, `duration` with unit, `baseline level`, `time` (A02).

## 6. Connections
- is_a BCSO:0638 Signalling process (parent).
- participates in (BCSOR:003) BCSO:0708 Reward prediction error: phasic dopamine responses carry it bidirectionally, bursts for better than predicted and pauses for worse.
- triggers (BCSOR:105) BCSO:0657 Three-factor plasticity gating: the transient is the gating factor read by eligible synapses.
- modulated by (BCSOR:121) BCSO:0658 Tonic signalling: a raised tonic level reduces the relative contrast of transients.
- has quality (BCSOR:117) BCSO:0370 Signal-to-noise ratio: detectability of the transient against baseline fluctuation.

## 7. Domain profile bindings
Not warranted: phasic signalling is a temporal pattern of a signal and has no clinical terminology code in any current domain profile.

## 8. Physiological exemplar
Midbrain dopamine neurons fire brief bursts, lasting on the order of 100 to 200 milliseconds, to rewards that are better than predicted, show no change when reward matches prediction, and pause when expected reward is omitted; this pattern matches a reward prediction error signal [S1, high]. Locus coeruleus neurons show phasic responses to task-relevant stimuli that are largest at intermediate tonic firing rates [S2, high].

## 9. Failure and pathophysiology
Raised tonic levels compress phasic contrast, blunting event encoding; loss of phasic bursts impairs learning from outcomes [S1, moderate] [S2, moderate]. Reasoning fails when a drug that raises tonic levels is expected to improve event-driven learning, because it may reduce the relative size of phasic events [authoring judgment].

## 10. Observables and measurement
Electrophysiological unit recording (firing rate against time, impulses per second) and fast-scan cyclic voltammetry or fluorescent sensors for transmitter transients (nanomolar changes over hundreds of milliseconds); in humans, only indirect task-locked imaging surrogates exist [S1, moderate] [S3, moderate].

## 11. Temporal behaviour
Hundreds of milliseconds for neural transients, with recovery to baseline within a second or so; the event lock is the defining temporal property [S1, high].

## 12. Clinical reasoning use
Question: is the system's learning signal (events) or its context signal (baseline) at fault? Ignoring the distinction leads to treating an event-encoding deficit with an agent that raises baseline levels and further reduces contrast [S2, moderate]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Psychostimulants and dopamine transporter blockade raise extracellular dopamine and alter the ratio of phasic to tonic signalling, which is the mechanistic basis for their state-dependent cognitive effects [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
An event-triggered update pulse: a temporal-difference error delivered at an event, an interrupt, or an attention-capture spike, defined against a running average [authoring judgment]. Mapping kind: mechanism-preserving for the event-locked error signal; TM0.

## 15. Mathematical representation
s(t) = s_tonic(t) + sum_k a_k·h(t − t_k), where h is a brief kernel of width tau_phasic, t_k the event times and a_k signed amplitudes; the encoded quantity is a_k, and contrast is a_k/s_tonic. [authoring judgment]

## 16. Parameters and ranges
- duration of a midbrain dopamine phasic burst | tau_phasic_DA | about 0.1 to 0.2 | s | [S1, moderate]
- phasic to tonic contrast | R_pt | a_k divided by s_tonic | dimensionless | [authoring judgment]

## 17. Computational realization
An event-stamped series `{signal, baseline, events[{t, amplitude, duration}]}`. RT06 stores events separately from the baseline estimate so contrast is computable; RT05 refuses a phasic claim with no declared baseline or no event lock; RT07 uses contrast rather than absolute amplitude when predicting the effect of a tonic-raising agent. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names Phasic signalling in its source basis, and no predicate reads sub-second signal transients.

## 19. Executable check
`validate_phasic(e)` refuses a transient with no declared baseline, refuses one not locked to an identified event, and refuses a sustained level shift recorded as a phasic episode.

## 20. Falsifier
If the declared transient occurred with the same amplitude and timing when the identified event did not occur, it is not event-locked and the phasic claim is wrong.

## 21. Competency questions
- Which events does this signal mark, and with what sign?
- Does a drug change the amplitude of events, the baseline, or their ratio?

## 22. Axiom bindings
- A02 State-time binding: a transient is defined only with a time index and a baseline interval.
- A03 Observation-state separation: a recorded transient is evidence about the encoded quantity, not the quantity.
- A56 Regime awareness: the same transient amplitude means different things at different tonic baselines.

## 23. Source register
- S1: Schultz W, 2007, Multiple dopamine functions at different time courses, Annual Review of Neuroscience 30:259 to 288.
- S2: Aston-Jones G, Cohen JD, 2005, An integrative theory of locus coeruleus-norepinephrine function: adaptive gain and optimal performance, Annual Review of Neuroscience 28:403 to 450.
- S3: Grace AA, 2016, Dysregulation of the dopamine system in the pathophysiology of schizophrenia and depression, Nature Reviews Neuroscience 17(8):524 to 532.

## 24. Known gaps and limitations
The parent is Signalling process, but the definition describes a time course of a signal rather than an emitter-messenger-receiver process; Signal BCSO:0854 with a temporal qualifier would fit the wording better. "Brief" is not quantified and is only meaningful relative to the baseline's own variation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
