---
id: BCSO:0702
label: Plasticity rule
module: M23
parent: Information content entity
constraints: A34, A35, A53
predicates: none
links:
  - BCSOR:103 BCSO:0675 | is about: a plasticity rule specifies how the disposition of a substrate to change is realized
  - BCSOR:103 BCSO:0305 | is about: the rule states how connection or unit parameters change as a function of local signals
  - BCSOR:064 BCSO:0855 | maps to: a plasticity rule written as an executable update is an algorithm (structural)
  - BCSOR:066 BCSO:0213 | a rule holds only under boundary conditions (plain Hebbian growth is unstable without normalization or a sliding threshold)
---
# BCSO:0702 Plasticity rule

## 1. Identity
ID BCSO:0702, label Plasticity rule, module M23 Cognition & Learning, parent Information content entity. Tier 2, RC-3.0 draft addition.
Definition: "A specification of how a connection or unit parameter changes as a function of locally available activity, error or modulatory signals, e.g. Hebbian, STDP, delta rule."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An information content entity: a specification, written by a scientist as a model of a biological mechanism or by an engineer as code. Parent fits. The biological mechanism that the rule describes (NMDA-receptor coincidence detection, for example) is not the rule. [authoring judgment]

## 3. Scope and distinctions
An instance needs the parameter changed (weight, threshold, excitability), the local signals it reads (presynaptic activity, postsynaptic activity, spike timing, error, modulator), the functional form, and its constants. Hebb's postulate is one [S1, high]; pair-based STDP with time constants of about 20 ms is another [S2, high] [S3, high]; the Widrow-Hoff delta (LMS) rule is a third [S4, high].
- Plasticity BCSO:0675: the disposition the rule describes. Test: is it a property of a substrate (plasticity) or a written specification (rule)?
- Learning BCSO:0672: the process in which a rule is applied over time.
- Algorithm BCSO:0855: any finite procedure; a plasticity rule becomes one when implemented, but the rule is the update law, not its code.
- Three-factor plasticity gating BCSO:0657: a neuromodulatory process; a three-factor rule is the specification of that gating.
- Backpropagation: an update rule that needs non-local error information; whether it counts as a plasticity rule depends on whether its signals are "locally available" (field 24).

## 4. Necessary conditions
- A named parameter that the rule changes. Without it, the rule specifies nothing.
- Inputs that are available at the site of change (local activity, a broadcast modulator, a delivered error). A rule needing information the site cannot have is not a plasticity rule under this definition.
- A functional form precise enough to compute the change. A verbal tendency ("use strengthens") is a hypothesis, not a rule (A34).

## 5. Required attributes
- `parameter_kind` and `scale` (synapse, unit, layer) (A53).
- `inputs[]` (pre, post, timing, error, modulator, trace), `form` (equation), `constants{}` with units, `stability_conditions`.
- `version` and `source` (A35), `substrate_evidence` when claimed for biology.

## 6. Connections
- is_a Information content entity (upper level).
- is about (BCSOR:103) BCSO:0675 Plasticity: the disposition it specifies.
- is about (BCSOR:103) BCSO:0305 Parameter: what it changes.
- maps to (BCSOR:064) BCSO:0855 Algorithm: implemented form.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: stability limits.
- Incoming: Plasticity BCSO:0675 names "governed by BCSO:0702" as a wanted link.

## 7. Domain profile bindings
Not warranted: plasticity rules are scientific and engineering specifications with no clinical, device or laboratory terminology code.

## 8. Physiological exemplar
In cultured hippocampal neurons, a presynaptic spike preceding a postsynaptic spike within about 20 ms potentiated the synapse and the reverse order depressed it, giving the empirical STDP window [S2, high]. The induction of hippocampal LTP that a Hebbian rule describes depends on NMDA receptors, which act as coincidence detectors of presynaptic glutamate release and postsynaptic depolarization [S5, high]. Neoclassical three-factor rules add a modulatory factor arriving within an eligibility window of seconds, with experimental support from dopaminergic and noradrenergic gating [S6, moderate].

## 9. Failure and pathophysiology
A plain Hebbian rule has positive feedback: weights grow without bound unless normalized (Oja) or stabilized by a sliding threshold (BCM) [S7, high] [S8, high]. A rule whose constants do not match the timing of the signals it reads learns nothing or the wrong association [authoring judgment]. Reasoning failure: inferring a specific rule from behaviour alone, when several rules give the same behavioural learning curve [authoring judgment]. Whether the brain can implement backpropagation-like rules is unresolved [S9, moderate].

## 10. Observables and measurement
A rule is tested, not measured: pairing protocols in slices that vary timing and rate and fit the resulting weight change [S2, high]; comparing learning curves of models implementing different rules against behavioural data. For code: unit tests that the implemented update equals the specified one. [authoring judgment]

## 11. Temporal behaviour
Rules carry time constants: STDP windows of tens of milliseconds [S3, high], eligibility traces of seconds in three-factor rules [S6, moderate], and slower threshold variables in BCM [S8, high]. A rule version is fixed until revised; revisions must be versioned (A35). [authoring judgment]

## 12. Clinical reasoning use
Question: by what rule would this intervention change the substrate, and do the timing and pairing of the therapy match it? It informs the design of paired associative stimulation and of training schedules in rehabilitation, where the timing of paired inputs matters. Ignoring it treats any repetition as equally plastic. [authoring judgment]

## 13. Intervention and pharmacological evidence
- The NMDA receptor antagonist AP5 infused into rat hippocampus blocked LTP and impaired spatial learning, consistent with an NMDA-dependent Hebbian rule underlying that learning [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
Optimizer update rules: stochastic gradient descent, the delta rule, Hebbian and Oja updates in unsupervised networks [S4, high] [S7, high]; backpropagation of errors, which is efficient but non-local [S10, high] [S9, moderate]. Mapping kind: structural (the same equation can run in either substrate); TM0. [authoring judgment]

## 15. Mathematical representation
General: Δw_ij = F(x_j, y_i, e_i, m, z_ij; θ). Hebb: Δw = η·x·y [S1, high]. Oja: Δw = η·y·(x − y·w) [S7, high]. Delta (LMS): Δw = η·(t − y)·x [S4, high]. Pair STDP: Δw = A₊·exp(−Δt/τ₊) for Δt > 0, Δw = −A₋·exp(Δt/τ₋) for Δt < 0, Δt = t_post − t_pre [S3, high]. Three-factor: dw/dt = η·M(t)·z(t), τ_z·dz/dt = −z + f(pre, post) [S6, moderate]. BCM: dw/dt = η·x·y·(y − θ_M) [S8, high].

## 16. Parameters and ranges
- STDP potentiation and depression time constants | τ₊, τ₋ | about 20 | ms | [S3, high]
- eligibility trace time constant in three-factor rules | τ_z | about 1 to several seconds (rule- and system-dependent) | s | [S6, moderate]
- learning rate | η | form: rule- and parameter-specific constant | parameter units per signal unit | [authoring judgment]
- LMS step-size stability bound | μ_max_LMS | form: 2 / λ_max of the input correlation matrix | dimensionless | [authoring judgment]

## 17. Computational realization
A `PlasticityRule` object: name, version, parameter kind, inputs, equation, constants with units, stability conditions, provenance. RT03 (ontology and profile resolver) stores rules and binds them to `PlasticitySpec`s on components; RT04 (type and unit checker) refuses constants with incompatible units; RT09 (assurance kernel) treats a change of rule or constants in a governed model as a model change requiring version and validation (A35). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P014 VersionClosed requires the rule version to be part of the closed model version when a component remains plastic after release.

## 19. Executable check
Given an instance, verify a named parameter, declared inputs, a computable form and constants with units. It refuses a rule whose inputs are not available at the site of change under its own declared locality, refuses one with no stability condition when the form has positive feedback (plain Hebb), and refuses a verbal rule with no equation.

## 20. Falsifier
If weight changes in a preparation did not depend on the relative timing of pre- and postsynaptic spikes, the STDP rule for that synapse type would be wrong [S2, high]; if blocking the proposed coincidence detector left LTP and learning intact, the Hebbian-NMDA mapping would be wrong [S5, high].

## 21. Competency questions
- Which rule governs change in this component, with which inputs and constants?
- Is the rule stable under the expected input statistics?
- Do the timing and pairing of a training or stimulation protocol match the rule's window?

## 22. Axiom bindings
- A34 Semantic determinacy: a rule must be stated precisely enough to compute the change.
- A35 Version provenance: rules and their constants are versioned; changes are model changes.
- A53 Scale binding: a synaptic rule and a network-level learning rule are different claims.

## 23. Source register
- S1: Hebb DO, 1949, The Organization of Behavior: A Neuropsychological Theory, Wiley; page to confirm.
- S2: Bi GQ and Poo MM, 1998, Synaptic modifications in cultured hippocampal neurons: dependence on spike timing, synaptic strength, and postsynaptic cell type, Journal of Neuroscience 18(24):10464 to 10472.
- S3: Song S, Miller KD and Abbott LF, 2000, Competitive Hebbian learning through spike-timing-dependent synaptic plasticity, Nature Neuroscience 3(9):919 to 926.
- S4: Widrow B and Hoff ME, 1960, Adaptive switching circuits, IRE WESCON Convention Record 4:96 to 104.
- S5: Morris RGM, Anderson E, Lynch GS and Baudry M, 1986, Selective impairment of learning and blockade of long-term potentiation by an N-methyl-D-aspartate receptor antagonist, AP5, Nature 319(6056):774 to 776.
- S6: Gerstner W, Lehmann M, Liakoni V, Corneil D and Brea J, 2018, Eligibility traces and plasticity on behavioral time scales: experimental support of neoHebbian three-factor learning rules, Frontiers in Neural Circuits 12:53.
- S7: Oja E, 1982, A simplified neuron model as a principal component analyzer, Journal of Mathematical Biology 15(3):267 to 273.
- S8: Bienenstock EL, Cooper LN and Munro PW, 1982, Theory for the development of neuron selectivity: orientation specificity and binocular interaction in visual cortex, Journal of Neuroscience 2(1):32 to 48.
- S9: Lillicrap TP, Santoro A, Marris L, Akerman CJ and Hinton G, 2020, Backpropagation and the brain, Nature Reviews Neuroscience 21(6):335 to 346.
- S10: Rumelhart DE, Hinton GE and Williams RJ, 1986, Learning representations by back-propagating errors, Nature 323(6088):533 to 536.

## 24. Known gaps and limitations
- Release finding: "locally available" is not defined; backpropagation, the most used update rule in machines, needs non-local error and would be excluded under a strict reading, although the translation note lists gradient descent. The class needs a declared locality criterion (signals available at the parameter's site, including broadcast modulators).
- Wanted link: Plasticity BCSO:0675 lists "BCSOR:059 governed by BCSO:0702" as a wanted Tier 2 link; it belongs in that record (lead to add).
- Wanted relation: "specifies / specified by" between an information artifact and the disposition or process it specifies; BCSOR:103 is about was used.
- The LMS bound and generic learning-rate rows are authoring judgment; a signal-processing textbook (for example Haykin, Adaptive Filter Theory) could ground the bound.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
