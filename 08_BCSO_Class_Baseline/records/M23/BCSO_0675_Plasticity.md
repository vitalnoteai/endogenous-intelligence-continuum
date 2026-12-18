---
id: BCSO:0675
label: Plasticity
module: M23
parent: Disposition
constraints: A53, A56
predicates: none
links:
  - BCSOR:005 BCSO:0672 | plasticity is realized in learning when experience drives the change
  - BCSOR:005 BCSO:0157 | plasticity is realized in recovery when reorganization restores function after injury (for example stroke rehabilitation)
  - BCSOR:005 BCSO:0075 | plasticity is realized in maladaptation when the lasting change harms (phantom limb pain, central sensitization)
  - BCSOR:121 BCSO:0633 | modulated by: neuromodulatory signals (dopamine, acetylcholine, noradrenaline) gate whether and how much plastic change occurs
---
# BCSO:0675 Plasticity

## 1. Identity
ID BCSO:0675, label Plasticity, module M23 Cognition & Learning, parent Disposition. Tier 1, RC-3.0 draft addition.
Definition: "A disposition of a system to undergo lasting activity- or experience-dependent change in its structure or functional parameters."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A disposition: it exists whether or not it is currently realized, and is realized in processes (learning, recovery, maladaptation). Parent Disposition fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer (synapse, circuit, organism, model), a kind of change it can undergo (strength, structure, excitability, parameters), the triggering condition (activity or experience), and the lasting character of the change. Glutamatergic synapses in hippocampus that can be potentiated by correlated activity bear it; so do the unfrozen layers of a model being fine-tuned.
- Adaptability BCSO:0045: an outcome-oriented ability to modify behaviour to preserve viability; plasticity is substrate-level and neutral to outcome. Test: could the change make things worse and still count? Yes for plasticity.
- Learning BCSO:0672: a process that realizes plasticity.
- Recovery process BCSO:0157: may realize plasticity (reorganization) or not (resolution of oedema).
- Sensitization BCSO:0330 and Desensitization BCSO:0328: changes in responsiveness to an agent; they are realizations of plasticity only when the change is lasting and activity-dependent.
- Wanted Tier 2 subclasses: Homeostatic plasticity BCSO:0694, Metaplasticity BCSO:0698, Structural plasticity BCSO:0711 (field 24).

## 4. Necessary conditions
- A bearer with modifiable structure or parameters. A fixed (frozen) substrate lacks it.
- Activity or experience as the trigger. Change caused only by injury or ageing is not plasticity.
- Lasting change when realized. Transient modulation (a drug effect present only while the drug is) is not plasticity.

## 5. Required attributes
- `bearer_ref` and `scale` (synapse, circuit, region, organism, model layer) (A53).
- `modifiable_parameters[]` and the `rule` or kind (Hebbian, STDP, homeostatic, structural).
- `magnitude_or_rate` (maximum plastic change, learning rate), `window` (developmental or post-injury period), `gating_signals[]`, `time`.

## 6. Connections
- is_a Disposition (upper level).
- realized in (BCSOR:005) BCSO:0672 Learning: experience-driven realization.
- realized in (BCSOR:005) BCSO:0157 Recovery process: reorganization after injury.
- realized in (BCSOR:005) BCSO:0075 Maladaptation: harmful lasting change.
- modulated by (BCSOR:121) BCSO:0633 Modulatory signal: neuromodulators gate plasticity.

## 7. Domain profile bindings
Not warranted: plasticity is a dispositional property of substrates with no clinical terminology or laboratory code.

## 8. Physiological exemplar
Synaptic plasticity takes several forms, NMDA-receptor-dependent LTP and LTD, metabotropic forms and homeostatic scaling, with distinct mechanisms [S1, high]. In cultured hippocampal neurons, presynaptic spikes preceding postsynaptic spikes within about 20 ms produced potentiation, and the reverse order depression (spike-timing-dependent plasticity) [S2, high]. Visual cortex shows a critical period in development during which deprivation reshapes circuits, after which the same deprivation has little effect [S3, high]. After stroke there is a period of heightened plasticity in the first weeks to months, during which rehabilitation is thought most effective [S4, moderate].

## 9. Failure and pathophysiology
Too little: closure of critical periods (amblyopia not corrected in childhood) [S3, high]; age-related decline. Too much or misdirected: phantom limb pain is associated with cortical reorganization after amputation [S5, moderate]; chronic pain sensitization; runaway Hebbian potentiation if homeostatic mechanisms fail [S6, high]. In artificial systems: the stability-plasticity dilemma, where high plasticity overwrites prior learning [S7, high].

## 10. Observables and measurement
Not observed directly; inferred from the magnitude and persistence of induced change: LTP or LTD amplitude after a standard induction protocol [S1, high]; map reorganization on functional imaging or stimulation mapping; behavioural gains with training; in models, which parameters are trainable and their learning rates. [authoring judgment]

## 11. Temporal behaviour
Plasticity varies over the lifespan (critical periods) [S3, high] and after injury (an early window of heightened plasticity after stroke) [S4, moderate]. It is gated moment to moment by neuromodulatory state. Realized changes run on milliseconds (induction) to days (structural). [authoring judgment]

## 12. Clinical reasoning use
Question: is there capacity for this system to change, and when is it greatest? It drives timing of rehabilitation and of treatment for amblyopia, and explains why some changes after injury are maladaptive. Ignoring it treats deficits as fixed, or treats all change as recovery when some is maladaptive reorganization (A56). [authoring judgment]

## 13. Intervention and pharmacological evidence
- Constraint-induced movement therapy, which forces use of the affected arm, improved arm motor function at 12 months compared with usual care in patients 3 to 9 months after stroke [Evidence: RCT] [S8, high].
- Fluoxetine was proposed to enhance post-stroke plasticity on the basis of a small trial; a large randomized trial of fluoxetine 20 mg daily for 6 months found no improvement in functional outcome and more fractures [Evidence: RCT] [S9, high].
- Neuromodulators gate plasticity in experimental systems [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Trainable versus frozen parameters, per-layer learning rates, architecture mutability; adapters added to a frozen model; elastic weight consolidation, which reduces plasticity of parameters important to earlier tasks [S7, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Disposition as a per-parameter plasticity coefficient: θ_i may change only if η_i > 0; dθ_i/dt = η_i(t)·g(pre, post, M) with η_i(t) = η_max,i·m(t)·w_crit(t), gated by modulation m and a window w_crit. STDP: Δw = A₊·exp(−Δt/τ₊) for Δt > 0 and Δw = −A₋·exp(Δt/τ₋) for Δt < 0, Δt = t_post − t_pre [S10, high]. BCM: dw/dt = η·x·y·(y − θ_M), with sliding threshold τ_θ·dθ_M/dt = y² − θ_M [S11, high]. Stability-plasticity trade-off (EWC): L(θ) = L_B(θ) + Σ_i (λ/2)·F_i·(θ_i − θ*_{A,i})² [S7, high].

## 16. Parameters and ranges
- STDP potentiation and depression time constants | τ₊, τ₋ | about 20 | ms | [S10, high]
- STDP timing window for potentiation in culture | Δt_window | about 0 to 20 (pre before post) | ms | [S2, high]
- post-stroke window of heightened plasticity | T_window | weeks to about 3 months | time | [S4, moderate]
- fluoxetine dose tested for plasticity enhancement after stroke | D_flx | 20 | mg per day | [S9, high]

## 17. Computational realization
A `PlasticitySpec` on each modifiable component: which parameters are trainable, rule, rate, window, gates. RT03 (ontology and profile resolver) holds the spec. RT09 (assurance kernel) enforces that parameters of a validated, governed model are frozen (η = 0) unless an authorized update is in progress. RT05 (semantic validator) refuses a learning event on a component whose spec says frozen. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P014 VersionClosed is only guaranteed for components with zero plasticity between versions; a plastic deployed component must emit versions.

## 19. Executable check
Given an instance, verify bearer, scale, modifiable parameters and trigger. It refuses a plasticity claim for a component declared frozen, refuses to count a transient drug effect as plastic change, and returns UNKNOWN for a lasting-change claim without a retention measurement.

## 20. Falsifier
If standard induction protocols produced no lasting change in a synapse class across preparations and ages, that synapse class would not bear plasticity; if rehabilitation outcomes were independent of time after stroke, the claimed post-injury window would be wrong.

## 21. Competency questions
- Which parts of this system can change with experience, by what rule and how fast?
- Is the system inside a window of heightened plasticity?
- Is an observed reorganization restorative or maladaptive?

## 22. Axiom bindings
- A53 Scale binding: synaptic, circuit and organism plasticity are different claims.
- A56 Regime awareness: closure of critical periods and maladaptive reorganization are not reversible by reversing the input.

## 23. Source register
- S1: Citri A and Malenka RC, 2008, Synaptic plasticity: multiple forms, functions, and mechanisms, Neuropsychopharmacology 33(1):18 to 41.
- S2: Bi GQ and Poo MM, 1998, Synaptic modifications in cultured hippocampal neurons: dependence on spike timing, synaptic strength, and postsynaptic cell type, Journal of Neuroscience 18(24):10464 to 10472.
- S3: Hensch TK, 2005, Critical period plasticity in local cortical circuits, Nature Reviews Neuroscience 6(11):877 to 888.
- S4: Murphy TH and Corbett D, 2009, Plasticity during stroke recovery: from synapse to behaviour, Nature Reviews Neuroscience 10(12):861 to 872.
- S5: Flor H, Nikolajsen L and Jensen TS, 2006, Phantom limb pain: a case of maladaptive CNS plasticity?, Nature Reviews Neuroscience 7(11):873 to 881.
- S6: Turrigiano GG and Nelson SB, 2004, Homeostatic plasticity in the developing nervous system, Nature Reviews Neuroscience 5(2):97 to 107.
- S7: Kirkpatrick J et al., 2017, Overcoming catastrophic forgetting in neural networks, Proceedings of the National Academy of Sciences 114(13):3521 to 3526.
- S8: Wolf SL et al., 2006, Effect of constraint-induced movement therapy on upper extremity function 3 to 9 months after stroke: the EXCITE randomized clinical trial, JAMA 296(17):2095 to 2104.
- S9: FOCUS Trial Collaboration, 2019, Effects of fluoxetine on functional outcomes after acute stroke (FOCUS): a pragmatic, double-blind, randomised, controlled trial, Lancet 393(10168):265 to 274.
- S10: Song S, Miller KD and Abbott LF, 2000, Competitive Hebbian learning through spike-timing-dependent synaptic plasticity, Nature Neuroscience 3(9):919 to 926.
- S11: Bienenstock EL, Cooper LN and Munro PW, 1982, Theory for the development of neuron selectivity: orientation specificity and binocular interaction in visual cortex, Journal of Neuroscience 2(1):32 to 48.

## 24. Known gaps and limitations
- Wanted links (Tier 2): subclasses BCSO:0694 Homeostatic plasticity, BCSO:0698 Metaplasticity, BCSO:0711 Structural plasticity; BCSOR:059 BCSO:0702 Plasticity rule; and BCSOR:121 to BCSO:0632 Learning-rate modulation (in scope, but placed on Learning BCSO:0672 to avoid duplication), Tier 2 for the first four.
- The class sits in M23 but plasticity also underlies receptor-level adaptation in M20 and M22; cross-module links to Desensitization and Sensitization are only textual.
- Relation wished: "has disposition / disposition of" to attach plasticity to its bearer.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
