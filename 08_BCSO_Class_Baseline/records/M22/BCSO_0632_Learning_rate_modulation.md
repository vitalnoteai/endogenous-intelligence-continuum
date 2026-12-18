---
id: BCSO:0632
label: Learning-rate modulation
module: M22
parent: BCSO:0525
constraints: A01, A02, A12, A39
predicates: none
links:
  - BCSOR:121 BCSO:0675 | modulates: learning-rate modulation changes how much lasting change a given error produces
  - BCSOR:121 BCSO:0672 | modulates: the size of the update per unit experience is set by this process
  - BCSOR:026 BCSO:0633 | mediated by: cholinergic and noradrenergic signals carry the change
  - BCSOR:001 BCSO:0038 | part of: adjusting the update size from estimated volatility is part of adaptive control
  - BCSOR:102 BCSO:0104 | indicator of: the learning rate a system uses reveals the uncertainty it has estimated
  - BCSOR:027 BCSO:0677 | moderated by: the effect of an error on parameters depends on the prevailing learning rate
---
# BCSO:0632 Learning-rate modulation

## 1. Identity
ID BCSO:0632, label Learning-rate modulation, module M22 Signalling & Neuromodulation, parent BCSO:0525 Modulation (RC-3.0 draft addition, Tier 1).
Definition: "Neuromodulation that changes the magnitude of parameter update per unit prediction error according to estimated volatility or uncertainty."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process that changes a parameter of a learning process. Parent Modulation BCSO:0525 fits: it tunes plasticity rather than performing the learning. [authoring judgment]

## 3. Scope and distinctions
An instance has a learner with an update rule, a prediction error stream, and a change in update magnitude per unit error traceable to an estimate of volatility or uncertainty. The behavioural signature is faster belief revision after a change point and slower revision in a stable but noisy environment [S1, moderate] [S2, moderate].
- Gain modulation BCSO:0631: changes the present input-output slope; this changes how much the parameters move.
- Precision weighting BCSO:0676: weights errors by reliability before they update beliefs. The two are closely related: in a Kalman-type learner the learning rate is a function of relative precision, so precision weighting is the normative account and learning-rate modulation the implementation (field 24).
- Plasticity BCSO:0675: the disposition that is modulated.
- Three-factor plasticity gating BCSO:0657 (Tier 2): gates whether a particular change is consolidated; this scales how much.
- Adaptive control BCSO:0038: the control pattern that contains this as a part.

## 4. Necessary conditions
- A learner whose update is proportional to a prediction error.
- A change in the proportionality factor (the learning rate), not only in the error.
- A basis for the change in estimated volatility or uncertainty, rather than a fixed schedule. Remove this and the process is a preset decay, not modulation.

## 5. Required attributes
- `learner_ref`, `error_channel`, `alpha_before`, `alpha_after` (dimensionless), `uncertainty_estimate` with its type (expected or unexpected uncertainty, volatility).
- `modulator_ref` where a signalling channel carries it; `time` (A02); `basis` for the estimate, including what is unknown (A12).

## 6. Connections
- is_a BCSO:0525 Modulation (parent).
- modulates (BCSOR:121) BCSO:0675 Plasticity: the disposition to lasting change is scaled.
- modulates (BCSOR:121) BCSO:0672 Learning: the update per unit experience is what changes.
- mediated by (BCSOR:026) BCSO:0633 Modulatory signal: acetylcholine and noradrenaline are the proposed carriers.
- part of (BCSOR:001) BCSO:0038 Adaptive control: adjusting the update size from estimated volatility is one of its mechanisms.
- indicator of (BCSOR:102) BCSO:0104 Uncertainty: the learning rate a system uses is a readout of the uncertainty it has estimated.
- moderated by (BCSOR:027) BCSO:0677 Prediction error: the same error produces a different parameter change at a different learning rate.

## 7. Domain profile bindings
Not warranted: the class names a computational property of a learner, and no clinical terminology encodes learning rates; cognitive-profile instruments measure task behaviour from which the rate is inferred.

## 8. Physiological exemplar
Human learning rates rise after an environmental change point and fall again as the environment proves stable, which is the behavioural signature this class names; pupil-linked arousal covaries with the periods of high learning rate [S1, moderate] [S3, moderate]. The proposal that acetylcholine signals expected uncertainty and noradrenaline unexpected uncertainty is the mechanistic account most often cited, and it remains a model rather than an established fact [S2, moderate]. For the shared exemplar: a clinician who sees a patient deteriorate despite a confident initial assessment should raise their own revision rate, which is the same operation at the level of the reasoner rather than the circuit [authoring judgment].

## 9. Failure and pathophysiology
A rate too high gives overreaction to noise, unstable beliefs and, at the level of inference, overweighting of each new observation; a rate too low gives failure to revise after a real change, which in clinical reasoning is anchoring on the initial diagnosis despite accumulating contrary evidence (A11, A20) [S1, moderate] [authoring judgment]. Aberrant precision and learning-rate control have been proposed in psychosis and autism, as models rather than established mechanisms [S4, moderate].

## 10. Observables and measurement
Inferred, not measured: a learning rate is fitted from choice or estimation behaviour with a model (a delta rule or a hierarchical volatility model), so it is model-dependent and carries model uncertainty (A39) [S1, moderate] [S5, moderate]. Pupil diameter and noradrenergic proxies are correlates, not measures [S3, moderate].

## 11. Temporal behaviour
Rate changes follow change points within a few trials in laboratory tasks, and the relaxation back toward a low rate takes tens of trials as stability accumulates [S1, moderate]. The neuromodulatory substrate acts on seconds for phasic transients and minutes for tonic shifts [S2, moderate].

## 12. Clinical reasoning use
Question: how fast should this belief be revised given how volatile the situation is? Ignoring the class produces the two classic errors of monitoring a deteriorating patient: revising too slowly (anchoring on the admission diagnosis as the trajectory changes) and revising too fast (chasing a single noisy measurement). A20 makes nonresponse a reassessment trigger precisely because the revision rate must rise when predictions fail. [authoring judgment]

## 13. Intervention and pharmacological evidence
Cholinergic and noradrenergic drugs change uncertainty-related learning in human studies, with effects on how strongly surprising outcomes drive updating [Evidence: RCT] [S6, moderate]. Clinically, anticholinergic burden is associated with cognitive impairment and delirium in older adults, consistent with cholinergic signalling being needed for normal evidence weighting, though the association is observational [Evidence: observational] [S7, moderate]. No agent is given in order to set a learning rate, so the therapeutic reading of this class remains indirect [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
Online adjustment of an optimiser step size from estimated volatility, with the Kalman gain as the normative case: K_t = P_t/(P_t + R) is exactly a learning rate set by the ratio of state uncertainty to observation noise [authoring judgment]. Mapping kind: causal/mechanistic for the Kalman case, where the biological account is explicitly derived from the same filtering problem, and functional for learning-rate schedules in general; TM0. A preset decay schedule is not an instance, because it is not driven by an uncertainty estimate.

## 15. Mathematical representation
For a delta-rule learner, x̂_{t+1} = x̂_t + α_t·δ_t with δ_t the prediction error; modulation makes α_t a function of estimated uncertainty, α_t = σ²_state/(σ²_state + σ²_obs) in the Kalman case, so α rises with volatility and falls with observation noise. In hierarchical formulations the rate is set by the posterior precision ratio across levels [S5, moderate].

## 16. Parameters and ranges
- learning rate | alpha | 0 to 1 | dimensionless | [S1, moderate]
- Kalman-gain form of the modulated rate | K | sigma_state squared divided by the sum of sigma_state squared and sigma_obs squared | dimensionless | [authoring judgment]
- direction of change after a change point | d_alpha | increase, then decay toward baseline over tens of trials | dimensionless per trial | [S1, moderate]
- time scale of the carrying modulatory signal | tau_mod | seconds (phasic) to minutes (tonic) | s | [S2, moderate]

## 17. Computational realization
A `LearningRateModulation` operation `{learner, error_channel, alpha, uncertainty_estimate, basis}` applied to the learner's update rule. RT05 refuses an alpha outside [0, 1] for a convex-update learner and refuses a rate change asserted with no uncertainty estimate behind it (that is a schedule, not modulation); RT06 versions the rate with the updates it produced, so a later replay can reproduce them (P013); RT11 raises the rate when monitored predictions fail, which is the runtime form of A20; RT09 requires authority for a rate change in a loop whose parameters bear on safety. [authoring judgment]

## 18. Predicate roles
No predicate names Learning-rate modulation in its source basis. It is the mechanism behind the reassessment obligation in P017 ReassessmentRequired: nonresponse or a response outside the expected window should raise the revision rate, and a system that leaves the rate unchanged satisfies the predicate's letter while defeating its purpose [S8, high]. It also bears on P013 ReplayValid, since a varying rate must be recorded to reproduce an update [S8, high]. [authoring judgment]

## 19. Executable check
`validate_learning_rate_modulation(lr)` refuses a rate change with no declared uncertainty estimate, refuses a rate outside its admissible range, refuses an unversioned rate change used in a replayable decision path, and refuses a claim of adaptive learning where the rate follows a fixed schedule independent of observed volatility.

## 20. Falsifier
If a system's update magnitude per unit error were identical before and after a genuine change point, across conditions where volatility was manipulated and detected, then no learning-rate modulation is occurring in that system, whatever the modulatory signals do.

## 21. Competency questions
- How much should this belief move per unit of surprise, given the volatility estimated?
- Is slow revision justified by stability, or is it anchoring?
- Which signal or parameter sets the current rate, and is it recorded?

## 22. Axiom bindings
- A01 Contextualized identity: the learner, error channel and environment are declared.
- A02 State-time binding: the rate is time indexed, because it changes with volatility.
- A12 Uncertainty explicitness: the uncertainty estimate that sets the rate is represented explicitly, including what is unknown.
- A39 Model-error allowance: learning rates are fitted with a model, so model inadequacy is representable.

## 23. Source register
- S1: Behrens TEJ, Woolrich MW, Walton ME and Rushworth MFS, 2007, Learning the value of information in an uncertain world, Nature Neuroscience 10(9):1214 to 1221.
- S2: Yu AJ and Dayan P, 2005, Uncertainty, neuromodulation, and attention, Neuron 46(4):681 to 692.
- S3: Nassar MR et al., 2012, Rational regulation of learning dynamics by pupil-linked arousal systems, Nature Neuroscience 15(7):1040 to 1046.
- S4: Adams RA, Stephan KE, Brown HR, Frith CD and Friston KJ, 2013, The computational anatomy of psychosis, Frontiers in Psychiatry 4:47.
- S5: Mathys C, Daunizeau J, Friston KJ and Stephan KE, 2011, A Bayesian foundation for individual learning under uncertainty, Frontiers in Human Neuroscience 5:39.
- S6: Marshall L et al., 2016, Pharmacological fingerprints of contextual uncertainty, PLOS Biology 14(11):e1002575.
- S7: Campbell N et al., 2009, The cognitive impact of anticholinergics: a clinical review, Clinical Interventions in Aging 4:225 to 233.
- S8: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P013 and P017.

## 24. Known gaps and limitations
This class and Precision weighting BCSO:0676 describe the same quantity from two directions: a learning rate set by relative precision is precision weighting applied to an update. The release gives them different parents (Modulation and Process) and no relation between them; a mapping relation or an explicit statement that one is the normative description of the other is needed, and this record links them only indirectly through Prediction error and Plasticity. The definition also fixes the mechanism as neuromodulation, while the same operation occurs in a reasoner with no neuromodulatory substrate. Wanted links (Tier 2): BCSOR:001 has part BCSO:0641 Eligibility trace; BCSOR:026 mediated by BCSO:0657 Three-factor plasticity gating.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
