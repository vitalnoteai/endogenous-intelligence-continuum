---
id: BCSO:0658
label: Tonic signalling
module: M22
parent: BCSO:0638
constraints: A02, A03, A56
predicates: none
links:
  - BCSOR:001 BCSO:0634 | part of: the tonic levels of modulatory channels constitute the modulatory state
  - BCSOR:121 BCSO:0649 | modulates: the tonic level sets the contrast available to phasic events
  - BCSOR:102 BCSO:0630 | indicator of: tonic noradrenergic level indicates the prevailing arousal state
  - BCSOR:121 BCSO:0653 | modulates: a sustained level changes receiver sensitivity through desensitization and receptor regulation
---
# BCSO:0658 Tonic signalling

## 1. Identity
ID BCSO:0658, label Tonic signalling, module M22 Signalling & Neuromodulation, parent BCSO:0638 Signalling process (RC-3.0 draft addition, Tier 2).
Definition: "Sustained, slowly varying baseline level of a signal encoding persistent context such as average reward, uncertainty or arousal."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process read as a sustained level; the definition describes a level rather than a release-recognition process, so the fit with the parent is by mode rather than by wording. [authoring judgment]

## 3. Scope and distinctions
An instance names the signal, the context encoded and the averaging interval: tonic locus coeruleus firing with arousal; tonic extracellular dopamine with average reward rate; resting sympathetic tone.
- Phasic signalling BCSO:0649: brief event-locked transients against this baseline.
- Modulatory state BCSO:0634: the joint tonic levels of several channels; one tonic channel is a component of it.
- Setting point BCSO:0315: the achieved steady value of a regulated variable, not a signal level encoding context.

## 4. Necessary conditions
- A sustained level, slowly varying relative to the events the channel also carries.
- An encoded context variable, declared.
- A declared averaging interval; without one, tonic and phasic cannot be separated.

## 5. Required attributes
- `signal_ref`, `context encoded`, `level` with unit, `averaging interval`, `variation band`, `time` (A02).

## 6. Connections
- is_a BCSO:0638 Signalling process (parent).
- part of (BCSOR:001) BCSO:0634 Modulatory state: the tonic levels jointly define the operating mode.
- modulates (BCSOR:121) BCSO:0649 Phasic signalling: baseline level sets the relative size of transients.
- indicator of (BCSOR:102) BCSO:0630 Arousal state: tonic noradrenergic activity tracks arousal.
- modulates (BCSOR:121) BCSO:0653 Signal sensitivity: sustained exposure changes receiver responsiveness.

## 7. Domain profile bindings
Not warranted: tonic signalling is a temporal mode of a signal and has no clinical terminology code in any current domain profile.

## 8. Physiological exemplar
Locus coeruleus neurons show tonic firing rates that vary with behavioural state, and performance on focused tasks is best at intermediate tonic rates, with high tonic activity associated with distractibility; phasic target responses are largest at intermediate tonic levels [S1, high]. In the circulation, resting sympathetic tone maintains basal vascular resistance, so withdrawal of tone alone causes hypotension in neurogenic shock [S2, high].

## 9. Failure and pathophysiology
Too low a tonic level gives inattention or loss of basal tone; too high compresses phasic contrast and can produce distractibility or receptor downregulation [S1, high] [S3, moderate]. Reasoning fails when a change of baseline is mistaken for a change in event encoding, or when tonic withdrawal (spinal cord injury, sympatholytic drugs) is treated as hypovolaemia [S2, high].

## 10. Observables and measurement
Mean firing rate over a declared window, mean extracellular concentration by microdialysis, or at the organism level resting heart rate, vascular resistance and plasma noradrenaline [S1, moderate] [S2, moderate]. The separation from phasic activity depends entirely on the declared window (A03) [authoring judgment].

## 11. Temporal behaviour
Varies over minutes to hours (state changes, diurnal rhythm), far slower than the sub-second events the same channel can carry [S1, high].

## 12. Clinical reasoning use
Question: is the baseline context signal adequate, and is a problem at baseline or at events? The error from ignoring it is treating loss of basal sympathetic tone with volume rather than with a vasoconstrictor [S2, high].

## 13. Intervention and pharmacological evidence
In neurogenic shock from loss of sympathetic tone, vasopressors are used to restore vascular tone rather than fluids alone [Evidence: expert consensus] [S2, moderate]. Agents that raise tonic monoamine levels (reuptake inhibitors) change baseline rather than event encoding, which is the mechanistic basis of their slow onset of behavioural effect [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
A slow global hyperparameter or running average, such as an average reward rate or a background temperature, updated on a much longer time scale than the events it conditions [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
s_tonic(t) = low-pass filter of s(t) with time constant tau_avg much greater than the event duration; equivalently ds_tonic/dt = (s(t) − s_tonic)/tau_avg. The phasic component is s(t) − s_tonic(t), so the split is defined only once tau_avg is declared. [authoring judgment]

## 16. Parameters and ranges
- averaging time constant separating tonic from phasic components | tau_avg | much greater than the event duration; declared per channel | s | [authoring judgment]
- resting human heart rate as an organism-level index of autonomic tone | HR_rest | about 60 to 100 | beats per minute | [S2, high]

## 17. Computational realization
A slow state variable per channel `{signal, level, tau_avg, window}` maintained alongside the event series. RT06 stores the baseline estimate; RT05 refuses a tonic or phasic claim with no declared window; RT07 compares baseline and event components before attributing a change to either. [authoring judgment]

## 18. Predicate roles
No predicate names Tonic signalling in its source basis. Basal tone contributes to CompensationActive in P002 Compensated, since loss of tone removes a standing compensatory capacity [S4, high]. [authoring judgment]

## 19. Executable check
`validate_tonic(s)` refuses a level with no declared averaging interval, refuses a tonic claim whose variation is faster than the declared window, and refuses treating a phasic transient as a change of baseline.

## 20. Falsifier
If the declared tonic level varied on the same time scale as the events the channel carries, the tonic and phasic split for that channel is not supportable as declared.

## 21. Competency questions
- What is this channel's baseline level, over what window?
- Is the problem in the baseline or in the events?

## 22. Axiom bindings
- A02 State-time binding: a baseline exists only relative to a declared interval.
- A03 Observation-state separation: the measured mean is an estimate of the baseline, not the baseline.
- A56 Regime awareness: the same event amplitude has different meaning at different baselines.

## 23. Source register
- S1: Aston-Jones G, Cohen JD, 2005, An integrative theory of locus coeruleus-norepinephrine function: adaptive gain and optimal performance, Annual Review of Neuroscience 28:403 to 450.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; nervous regulation of the circulation and circulatory shock chapters; edition and page to confirm.
- S3: Grace AA, 2016, Dysregulation of the dopamine system in the pathophysiology of schizophrenia and depression, Nature Reviews Neuroscience 17(8):524 to 532.
- S4: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P002.

## 24. Known gaps and limitations
As with Phasic signalling, the parent is Signalling process while the definition describes a level of a signal; Signal BCSO:0854 with a temporal qualifier matches the wording better. "Slowly varying" is relative and meaningless without the declared averaging interval, which the definition omits.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
