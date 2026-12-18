---
id: BCSO:0694
label: Homeostatic plasticity
module: M23
parent: BCSO:0675
constraints: A04, A53
predicates: none
links:
  - BCSOR:003 BCSO:0039 | homeostatic plasticity participates in homeostatic regulation of neuronal and network activity as its slow effector
  - BCSOR:008 BCSO:0018 | has target: the regulated activity has a target state (set-point firing rate or activity range)
  - BCSOR:005 BCSO:0035 | the disposition is realized in negative feedback: deviation of activity from set point drives compensating change in synaptic strength or excitability
  - BCSOR:126 BCSO:0036 | counteracts: homeostatic plasticity opposes the positive feedback of Hebbian potentiation that would otherwise run away
  - BCSOR:064 BCSO:0312 | maps to: normalization layers and adaptive thresholds act as automatic gain control in artificial networks (heuristic)
---
# BCSO:0694 Homeostatic plasticity

## 1. Identity
ID BCSO:0694, label Homeostatic plasticity, module M23 Cognition & Learning, parent BCSO:0675 Plasticity. Tier 2, RC-3.0 draft addition.
Definition: "Plasticity that adjusts connection strengths or intrinsic excitability to hold a unit's or network's activity near a set-point, e.g. synaptic scaling."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A disposition, a subclass of Plasticity, whose realizations are negative-feedback changes in synaptic or intrinsic parameters. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer (neuron, network, model layer), a regulated activity measure with a set point, a sensor of deviation, and a compensating change in connection strengths or excitability over time. Scaling up of all excitatory synaptic strengths in cortical neurons after activity is blocked, and recovery of visual cortical firing rates days after monocular deprivation, are instances.
- Plasticity BCSO:0675 (Hebbian forms): input-specific, positive-feedback change; homeostatic plasticity is global or cell-wide negative feedback. Test: does the change scale all inputs together toward a set point, or strengthen the co-active ones?
- Metaplasticity BCSO:0698: change in the rules or thresholds of plasticity; the BCM sliding threshold is both metaplastic and homeostatic.
- Homeostatic regulation BCSO:0039: the regulatory process it serves, at many scales.
- Desensitization BCSO:0328: receptor-level loss of response to an agonist; homeostatic plasticity is activity-driven and set-point-seeking.
- Gain modulation BCSO:0631: fast, modulator-driven change in gain; homeostatic scaling is slow and activity-driven.

## 4. Necessary conditions
- A regulated activity measure with a set point (or target range). Without one, change is not homeostatic.
- A change in synaptic strength or intrinsic excitability. Change elsewhere (for example in input) is not this class.
- Direction opposite to the deviation (negative feedback). Change that amplifies deviation is not homeostatic.

## 5. Required attributes
- `bearer_ref` and `scale` (synapse set, neuron, network, layer) (A53).
- `regulated_measure` and `set_point` or target range (A04); `sensor` (calcium, activity integrator).
- `adjusted_parameters` (quantal amplitude, channel densities, thresholds), `time_constant`, `perturbation` that triggered it.

## 6. Connections
- is_a BCSO:0675 Plasticity.
- participates in (BCSOR:003) BCSO:0039 Homeostatic regulation: slow effector of activity regulation.
- has target (BCSOR:008) BCSO:0018 Target state: the set point.
- realized in (BCSOR:005) BCSO:0035 Negative feedback.
- counteracts (BCSOR:126) BCSO:0036 Positive feedback: runaway Hebbian potentiation.
- maps to (BCSOR:064) BCSO:0312 Gain: normalization in artificial networks.

## 7. Domain profile bindings
Not warranted: homeostatic plasticity is a cellular and network property with no clinical terminology or laboratory code.

## 8. Physiological exemplar
Blocking activity in cultured neocortical neurons with tetrodotoxin for about two days increased the amplitude of miniature excitatory postsynaptic currents, and blocking inhibition decreased it, with all synapses scaled multiplicatively (synaptic scaling) [S1, high] [S2, high]. Neurons also adjust intrinsic excitability by changing ion-channel densities after activity deprivation [S3, high]. In freely behaving rodents, visual cortical firing rates fell after monocular deprivation and returned toward baseline over the following days despite continued deprivation [S4, high]. Homeostatic mechanisms are proposed to stabilize Hebbian plasticity, which alone is unstable [S5, high].

## 9. Failure and pathophysiology
Homeostatic plasticity after deafferentation can become maladaptive: computational models show homeostatic gain increase after cochlear damage producing tinnitus-related hyperactivity [S6, moderate], and after chronic cortical isolation producing epileptiform activity in post-traumatic epileptogenesis [S7, moderate]. Failure of homeostasis allows runaway excitation or silencing. Reasoning failure: treating a slow compensatory change as primary pathology, or expecting removal of a cause to restore activity at once when homeostatic change has occurred (A56 by analogy). [authoring judgment]

## 10. Observables and measurement
Miniature postsynaptic current amplitude distributions before and after activity manipulation, with multiplicative scaling shown by rank-ordered comparison [S1, high]; intrinsic excitability (input-output curves) [S3, high]; chronic single-unit recordings of firing rates [S4, high]. In models: activation statistics and normalization parameters. [authoring judgment]

## 11. Temporal behaviour
Slow relative to Hebbian plasticity: synaptic scaling develops over hours to days [S2, high]; firing-rate recovery in vivo over days [S4, high]. The slowness is what allows fast Hebbian learning to encode information while long-term activity remains bounded. [S5, high]

## 12. Clinical reasoning use
Question: has the system compensated for a chronic change in input by resetting its gain, and will removing the cause now overshoot? It frames tinnitus after hearing loss, post-traumatic epileptogenesis and withdrawal phenomena as possible homeostatic overshoot. The clinical applications are hypotheses; ignoring the class risks reading slow compensation as primary disease. [S6, moderate] [S7, moderate]

## 13. Intervention and pharmacological evidence
- Chronic tetrodotoxin or GABA-A antagonist exposure produces opposite homeostatic scaling in cultured neurons [Evidence: mechanistic] [S1, high].
- No clinical intervention is established that targets homeostatic plasticity directly. [authoring judgment]

## 14. Non-biological realization
Normalization layers (batch normalization [S8, moderate], layer normalization), weight decay, activity regularization and adaptive thresholds that keep unit activity in a working range. Mapping kind: functional (activity held near a target by parameter adjustment); TM0. [authoring judgment]

## 15. Mathematical representation
Synaptic scaling: dw_i/dt = (1/τ_H)·w_i·(r_target − r), scaling all inputs of a unit multiplicatively toward a target rate r_target [S5, high]. Intrinsic plasticity: dθ/dt = (r − r_target)/τ_θ for a firing threshold θ. BCM sliding threshold θ_M = E[y²] is a related homeostatic metaplastic form. Stability requires τ_H much larger than the Hebbian time scale. [authoring judgment]

## 16. Parameters and ranges
- duration of activity blockade producing synaptic scaling in culture | T_scale | about 48 | h | [S1, high]
- time constant of homeostatic scaling relative to Hebbian change | τ_H | hours to days | time | [S2, moderate]
- target firing rate of the regulated unit | r_target | cell-type-specific | spikes per second | [S4, moderate]

## 17. Computational realization
A `HomeostaticRule` attached to a plastic component: regulated measure, target, adjusted parameters, time constant. RT03 (ontology and profile resolver) stores the rule; RT11 (monitor) tracks activity statistics against target; RT05 (semantic validator) refuses a learning configuration whose positive-feedback rules have no declared stabilizer when it is marked for unsupervised continual adaptation. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: regulation predicates that require a declared target (A04) apply to the activity this plasticity holds near set point.

## 19. Executable check
Given an instance, verify a regulated measure, a set point, an adjusted parameter and a direction of change opposite to the deviation. It refuses a homeostatic claim without a set point or with change in the same direction as the deviation, and returns UNKNOWN when time course was not measured (fast changes may be Hebbian or modulatory).

## 20. Falsifier
If chronic activity blockade and enhancement did not produce opposite, multiplicative changes in synaptic strength across preparations, synaptic scaling as described would be wrong; if firing rates did not recover toward baseline during continued deprivation in vivo, the set-point account would not hold in intact circuits.

## 21. Competency questions
- What activity measure is held near which set point, by which parameters?
- Has the system compensated for a chronic change in input, and on what time scale?
- Which positive-feedback learning rules have a stabilizer?

## 22. Axiom bindings
- A04 Targeted regulation: the regulated activity references a set point or target range.
- A53 Scale binding: synaptic, neuronal and network homeostasis are different claims.

## 23. Source register
- S1: Turrigiano GG, Leslie KR, Desai NS, Rutherford LC and Nelson SB, 1998, Activity-dependent scaling of quantal amplitude in neocortical neurons, Nature 391(6670):892 to 896.
- S2: Turrigiano GG, 2008, The self-tuning neuron: synaptic scaling of excitatory synapses, Cell 135(3):422 to 435.
- S3: Desai NS, Rutherford LC and Turrigiano GG, 1999, Plasticity in the intrinsic excitability of cortical pyramidal neurons, Nature Neuroscience 2(6):515 to 520.
- S4: Hengen KB, Lambo ME, Van Hooser SD, Katz DB and Turrigiano GG, 2013, Firing rate homeostasis in visual cortex of freely behaving rodents, Neuron 80(2):335 to 342.
- S5: Abbott LF and Nelson SB, 2000, Synaptic plasticity: taming the beast, Nature Neuroscience 3(Suppl):1178 to 1183.
- S6: Schaette R and Kempter R, 2006, Development of tinnitus-related neuronal hyperactivity through homeostatic plasticity after hearing loss: a computational model, European Journal of Neuroscience 23(11):3124 to 3138.
- S7: Houweling AR, Bazhenov M, Timofeev I, Steriade M and Sejnowski TJ, 2005, Homeostatic synaptic plasticity can explain post-traumatic epileptogenesis in chronically isolated neocortex, Cerebral Cortex 15(6):834 to 845.
- S8: Ioffe S and Szegedy C, 2015, Batch normalization: accelerating deep network training by reducing internal covariate shift, Proceedings of the 32nd International Conference on Machine Learning, PMLR 37:448 to 456.

## 24. Known gaps and limitations
- The counteracts link (BCSOR:126) is defined for a mechanism of action or intervention opposing a maintained mechanism; here an endogenous mechanism opposes another endogenous mechanism. The reading is mechanistic rationale, which BCSOR:126 asserts, but the domain is stretched.
- Clinical applications (tinnitus, post-traumatic epilepsy) rest on computational models (S6, S7); graded moderate.
- Batch normalization was introduced for training stability, not as a model of homeostasis; the mapping is functional at most and marked heuristic.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
