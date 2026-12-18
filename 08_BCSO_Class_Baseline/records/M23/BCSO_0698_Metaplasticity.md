---
id: BCSO:0698
label: Metaplasticity
module: M23
parent: BCSO:0675
constraints: A02, A53, A56
predicates: none
links:
  - BCSOR:121 BCSO:0672 | modulates: metaplasticity shifts the threshold, capacity or direction of the plastic change that later learning produces
  - BCSOR:007 BCSO:0017 | the metaplastic state is carried by a slow state variable (sliding modification threshold, NMDA receptor subunit ratio, per-parameter step size)
  - BCSOR:025 BCSO:0694 | a sliding modification threshold contributes to holding activity near a set-point, the job of homeostatic plasticity
  - BCSOR:020 BCSO:0062 | responds to: acute stress and prior activity history shift later LTP and LTD thresholds
---
# BCSO:0698 Metaplasticity

## 1. Identity
ID BCSO:0698, label Metaplasticity, module M23 Cognition & Learning, parent BCSO:0675 Plasticity. Tier 2, RC-3.0 draft addition.
Definition: "Activity-dependent change in the capacity, threshold or direction of subsequent plasticity, without itself altering current connection strength (plasticity of plasticity)."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
The definition names a change (a process-like occurrence), while the parent Plasticity is a disposition. Read as the second-order disposition that the change leaves behind (a shifted readiness to undergo plasticity), it fits the parent; read as the priming event itself it is a process and the parent strains (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer (synapse, neuron, network, trainable model), a priming history (prior activity, deprivation, stress, gradient history), and a measurable change in how a later standard induction or update is expressed, with no change in present strength. Prior weak afferent activity that blocks LTP induced an hour later at the same hippocampal synapses is one [S3, high]; dark rearing that moves the LTP-LTD crossover point in visual cortex is another [S4, high]; Adam's running second-moment estimate, which shrinks the step for parameters with large past gradients, is a third [S7, high].
- Plasticity BCSO:0675: the first-order disposition to change strength or structure. Test: did the priming itself change current weights? If yes, it is plasticity (or learning), not metaplasticity.
- Homeostatic plasticity BCSO:0694: changes current strengths (synaptic scaling) to hold activity near a set-point. A sliding threshold contributes to the same end without changing strength now.
- Learning-rate modulation BCSO:0632: moment-to-moment neuromodulatory scaling of update size per unit error. Test: does the effect outlast the modulatory signal and depend on prior activity history? Then metaplasticity.
- Three-factor plasticity gating BCSO:0657: a signal in the eligibility window decides whether this change is kept; metaplasticity changes how future changes will be expressed.

## 4. Necessary conditions
- A priming event or history that precedes the later plasticity. Without a prior history there is only plasticity.
- No change in current connection strength attributable to the priming. Remove this and the change is ordinary plasticity.
- A measurable difference in the threshold, magnitude or sign of later induced change compared with an unprimed control.

## 5. Required attributes
- `bearer_ref`, `scale` (synapse, cell, circuit, model parameter group) (A53).
- `priming_history` with times (A02); `probe_protocol` (the later standard induction or update).
- `shift_kind` (threshold, capacity, direction), `magnitude`, `persistence`, `state_variable` carrying it (θ_M, NMDA subunit ratio, second-moment estimate).

## 6. Connections
- is_a BCSO:0675 Plasticity: plasticity of plasticity.
- modulates (BCSOR:121) BCSO:0672 Learning: it sets how later learning is expressed.
- has state variable (BCSOR:007) BCSO:0017 State variable: θ_M, receptor subunit composition, optimizer moment estimates.
- contributes to (BCSOR:025) BCSO:0694 Homeostatic plasticity: the BCM sliding threshold stabilizes activity.
- responds to (BCSOR:020) BCSO:0062 Stressor: stress shifts later LTP and LTD.
- Incoming (from the Tier 1 record): Plasticity BCSO:0675 names this class as a wanted subclass.

## 7. Domain profile bindings
Not warranted: metaplasticity is a laboratory and computational construct with no clinical, laboratory or device terminology code.

## 8. Physiological exemplar
The term was introduced for changes in the ability of synapses to undergo later LTP or LTD caused by prior activity, without change in baseline transmission [S1, high]. In hippocampal CA1, prior afferent stimulation that did not itself change synaptic strength inhibited the induction of LTP [S3, high]. In rat visual cortex, dark rearing lowered the stimulation frequency at which LTD turns into LTP, and light exposure reversed the shift, as the BCM sliding threshold predicts [S4, high] [S5, high]. Visual experience and deprivation change NMDA receptor subunit composition (NR2A relative to NR2B), one proposed carrier of the shifted threshold [S6, moderate].

## 9. Failure and pathophysiology
Acute stress and glucocorticoids impair hippocampal LTP and favour LTD, a metaplastic shift proposed to underlie stress-related memory impairment [S8, moderate]. A threshold that slides too slowly lets Hebbian potentiation run away; one that slides too fast prevents any lasting learning [S5, high]. Reasoning failure: attributing a later learning deficit to the learning episode itself when it was set by prior history (sleep loss, stress, prior training) [authoring judgment]. In machines, a mis-tuned adaptive optimizer stalls learning (step sizes collapse) or diverges [S7, moderate].

## 10. Observables and measurement
Not observed directly; inferred by comparing a standard probe induction after priming against an unprimed control: LTP or LTD amplitude and the frequency-response (crossover) curve [S4, high]; receptor subunit ratios in tissue [S6, moderate]. In models: per-parameter effective step size and its history [S7, high]. [authoring judgment]

## 11. Temporal behaviour
Priming effects in slices last from tens of minutes to hours, and deprivation-induced threshold shifts in vivo over days [S1, moderate] [S4, moderate]; metaplastic effects can spread beyond the primed synapses to neighbouring synapses and networks [S2, moderate]. The threshold variable moves more slowly than the activity it averages, which is what stabilizes the BCM rule [S5, high].

## 12. Clinical reasoning use
Question: did prior state (stress, sleep loss, sensory deprivation, earlier training) change the capacity to learn now? It matters for timing rehabilitation and training after stress or deprivation, and for interpreting a learning failure as history-dependent rather than fixed. Ignoring it attributes poor learning to the patient or the method when the conditions before learning set it. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Glucocorticoid and stress exposure shift hippocampal plasticity thresholds in animal preparations [Evidence: mechanistic] [S8, moderate].
- No drug is established to act on humans specifically through metaplasticity. D-cycloserine, an NMDA receptor partial agonist used to augment exposure therapy, gave at most a small benefit in an individual-participant meta-analysis, and whether its action is metaplastic is not established [Evidence: RCT] [S9, moderate] [authoring judgment].

## 14. Non-biological realization
Adaptive optimizers whose per-parameter step depends on gradient history (Adam's second-moment estimate) [S7, high]; meta-learning, where an outer loop learns an initialization or update rule so that later inner-loop learning is fast [S10, high]; per-parameter plasticity gates. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
BCM rule with sliding threshold: dw/dt = η·x·y·(y − θ_M), τ_θ·dθ_M/dt = ⟨y²⟩ − θ_M; the threshold, not w, carries the metaplastic state [S5, high]. Generic form: Δw_t = η_eff(h_t)·g(pre, post, m) with h_t a history summary that does not enter w directly. Adam: v_t = β₂·v_{t−1} + (1 − β₂)·g_t², step = α·m̂_t / (√v̂_t + ε) [S7, high]. MAML outer update: θ ← θ − β·∇_θ Σ_tasks L(θ − α·∇_θ L_task(θ)) [S10, high].

## 16. Parameters and ranges
- persistence of priming effects in hippocampal slices | T_prime | tens of minutes to hours | time | [S1, moderate]
- BCM modification threshold | θ_M | form: running average of y² over τ_θ | activity units squared | [S5, high]
- Adam default second-moment decay | β2_Adam | 0.999 | dimensionless | [S7, high]
- Adam default first-moment decay | β1_Adam | 0.9 | dimensionless | [S7, high]

## 17. Computational realization
A `MetaplasticState` attached to a `PlasticitySpec`: the history variable (θ_M, moment estimates, subunit ratio), the priming record and the rule that maps history to effective rate, threshold or sign. RT06 (event-sourced state store) keeps the priming history so the effective rate at any time is reconstructable. RT09 (assurance kernel) treats changes to an optimizer state or meta-learned rule of a governed model as a model change, not a runtime detail. RT05 (semantic validator) refuses a metaplasticity claim when the priming changed current weights. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P014 VersionClosed should treat optimizer or meta-learned state as part of a model version, since it changes how the model will learn after release.

## 19. Executable check
Given an instance, verify a priming history that precedes the probe, an unprimed comparison, a declared shift kind and scale. It refuses a claim where the priming itself changed current strength (that is plasticity), refuses one with no comparison condition, and refuses one where the priming time follows the probe.

## 20. Falsifier
If prior activity that leaves baseline transmission unchanged never altered the threshold or magnitude of later LTP or LTD across preparations, the class would have no instances; if dark rearing did not shift the LTD-LTP crossover, the BCM sliding-threshold reading in fields 8 and 15 would be wrong [S4, high].

## 21. Competency questions
- Has this substrate's capacity or threshold for change been shifted by its recent history?
- Is a learning deficit set by prior state (stress, deprivation, training) rather than by the current episode?
- Which state variable carries the shift, and how long will it persist?

## 22. Axiom bindings
- A02 State-time binding: priming and probe carry times; priming must precede the probe.
- A53 Scale binding: synaptic metaplasticity and network-level or optimizer-level analogues are different claims.
- A56 Regime awareness: the same input produces LTP in one metaplastic regime and LTD in another.

## 23. Source register
- S1: Abraham WC and Bear MF, 1996, Metaplasticity: the plasticity of synaptic plasticity, Trends in Neurosciences 19(4):126 to 130.
- S2: Abraham WC, 2008, Metaplasticity: tuning synapses and networks for plasticity, Nature Reviews Neuroscience 9(5):387.
- S3: Huang YY, Colino A, Selig DK and Malenka RC, 1992, The influence of prior synaptic activity on the induction of long-term potentiation, Science 255(5045):730 to 733.
- S4: Kirkwood A, Rioult MG and Bear MF, 1996, Experience-dependent modification of synaptic plasticity in visual cortex, Nature 381(6582):526 to 528.
- S5: Bienenstock EL, Cooper LN and Munro PW, 1982, Theory for the development of neuron selectivity: orientation specificity and binocular interaction in visual cortex, Journal of Neuroscience 2(1):32 to 48.
- S6: Philpot BD, Sekhar AK, Shouval HZ and Bear MF, 2001, Visual experience and deprivation bidirectionally modify the composition and function of NMDA receptors in visual cortex, Neuron 29(1):157 to 169.
- S7: Kingma DP and Ba J, 2015, Adam: a method for stochastic optimization, International Conference on Learning Representations (arXiv:1412.6980).
- S8: Kim JJ and Diamond DM, 2002, The stressed hippocampus, synaptic plasticity and lost memories, Nature Reviews Neuroscience 3(6):453 to 462.
- S9: Mataix-Cols D et al., 2017, D-cycloserine augmentation of exposure-based cognitive behavior therapy for anxiety, obsessive-compulsive, and posttraumatic stress disorders: a systematic review and meta-analysis of individual participant data, JAMA Psychiatry 74(5):501 to 510.
- S10: Finn C, Abbeel P and Levine S, 2017, Model-agnostic meta-learning for fast adaptation of deep networks, Proceedings of the 34th International Conference on Machine Learning, PMLR 70:1126 to 1135.

## 24. Known gaps and limitations
- Release finding: the definition says "change" (an occurrence) while the parent Plasticity is a disposition; the record reads the class as the second-order disposition the change leaves. A definition such as "a disposition, set by prior activity, that determines the capacity, threshold or direction of subsequent plasticity" would fit the parent.
- Relation wished: "primes / primed by" (a prior event that changes a later disposition without itself being the change); BCSOR:020 responds to and BCSOR:121 modulates were used instead.
- The S9 page range and the exact pooled effect should be checked before any quantitative use.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
