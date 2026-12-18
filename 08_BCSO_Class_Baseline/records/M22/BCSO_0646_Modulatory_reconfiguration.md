---
id: BCSO:0646
label: Modulatory reconfiguration
module: M22
parent: BCSO:0525
constraints: A01, A02, A56
predicates: none
links:
  - BCSOR:026 BCSO:0633 | reconfiguration is mediated by the modulatory signals that change cellular and synaptic properties
  - BCSOR:105 BCSO:0023 | triggers: arrival or withdrawal of a modulator triggers a transition between functional configurations
  - BCSOR:121 BCSO:0009 | modulates: reconfiguration changes the functional topology realized by a fixed structural topology
  - BCSOR:122 BCSO:0635 | acts at: reconfiguration is initiated at receptors on the network's neurons
---
# BCSO:0646 Modulatory reconfiguration

## 1. Identity
ID BCSO:0646, label Modulatory reconfiguration, module M22 Signalling & Neuromodulation, parent BCSO:0525 Modulation (RC-3.0 draft addition, Tier 2).
Definition: "Neuromodulation that switches a structurally fixed network among distinct functional configurations producing different outputs."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process: a modulation whose effect is a switch of operating configuration rather than a graded change of gain. Parent Modulation BCSO:0525 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the network, the modulator, and at least two distinct output patterns from the same anatomy: the crustacean stomatogastric ganglion producing different rhythms under different neuromodulators.
- Gain modulation BCSO:0631: graded scaling of an input-output slope with selectivity preserved. Test: are the outputs qualitatively different patterns, or the same pattern scaled?
- Modulatory state BCSO:0634: the joint tonic levels that define an operating mode. Reconfiguration is the process that moves between modes.
- Structural plasticity: changes the wiring; here the wiring is fixed.

## 4. Necessary conditions
- The structural connectivity is unchanged over the switch. Remove this and the change is structural, not modulatory.
- Two or more discriminable output configurations exist for the same network.
- A modulatory signal selects between them.

## 5. Required attributes
- `network_ref`, `modulator_ref`, `configurations` (list with output signatures), `switch condition`, `reversibility`, `time` (A02).

## 6. Connections
- is_a BCSO:0525 Modulation (parent).
- mediated by (BCSOR:026) BCSO:0633 Modulatory signal: amines and peptides acting on the network's neurons.
- triggers (BCSOR:105) BCSO:0023 Transition: the switch between configurations is a state transition.
- modulates (BCSOR:121) BCSO:0009 Topology: the effective functional topology differs between configurations although the anatomical graph does not.
- acts at (BCSOR:122) BCSO:0635 Receptor: configuration change begins with receptor activation on network neurons.

## 7. Domain profile bindings
Not warranted: the class comes from invertebrate circuit neuroscience and has no clinical terminology code in any current domain profile.

## 8. Physiological exemplar
In the crustacean stomatogastric nervous system, a small, fully mapped network produces many different motor patterns depending on which neuromodulators are present, because modulators change the intrinsic excitability of neurons and the strength of synapses; the same anatomy therefore supports multiple circuits [S1, high]. Equivalent state-dependent reconfiguration in mammals includes the thalamic switch between tonic relay and burst firing with cholinergic and noradrenergic tone [S2, moderate].

## 9. Failure and pathophysiology
Loss of a modulator can lock a network into one configuration, and chronic modulator excess can make an inappropriate configuration persistent [S1, moderate]. Reasoning fails when an output pattern is attributed to the wiring and a search for structural damage follows, while the cause is a modulatory state that is reversible [authoring judgment].

## 10. Observables and measurement
Network output recorded as a pattern (burst phase relations, firing modes) before and after modulator application, with connectivity verified unchanged [S1, high]. In humans the analogue is state-dependent change of evoked responses or firing mode, measured electrophysiologically [S2, moderate].

## 11. Temporal behaviour
Switches occur over seconds to minutes with peptide and amine modulation, and reverse on washout; some peptide effects outlast the exposure [S1, moderate].

## 12. Clinical reasoning use
Question: is this output pattern a property of the wiring or of the present modulatory state? Ignoring reconfiguration over-attributes behaviour to fixed structure and under-attributes it to reversible state, for example in delirium or sedation [authoring judgment].

## 13. Intervention and pharmacological evidence
Sedatives and anaesthetics switch thalamocortical networks between firing modes and states of consciousness without changing connectivity, an established mechanistic account of state change under drugs [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
Context-dependent gating or routing, as in mixture-of-experts, selecting functional sub-networks without retraining the weights [authoring judgment]. Mapping kind: mechanism-preserving for the fixed-structure, selectable-function pattern; TM0.

## 15. Mathematical representation
A parameterised dynamical system dx/dt = F(x, W, theta(m)) with fixed connectivity W and modulator-dependent parameters theta(m); reconfiguration is a change of m that moves the system between distinct attractors or limit cycles of F. [authoring judgment]

## 16. Parameters and ranges
- number of discriminable configurations recorded for one network | n_config | 2 or more | count | [S1, moderate]
- time to switch configuration after modulator application | t_switch | seconds to minutes | s | [S1, moderate]

## 17. Computational realization
A configuration registry `{network, W, configurations[{theta, output_signature}], active}` plus a selector driven by the modulatory state. RT05 refuses a reconfiguration claim where connectivity also changed; RT07 checks the modulatory state before attributing an output pattern to structure. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names Modulatory reconfiguration in its source basis, and no predicate reads network configuration directly.

## 19. Executable check
`validate_reconfiguration(r)` refuses a claim with fewer than two declared configurations, refuses one where the structural graph differs between configurations, and refuses an irreversible switch presented as modulatory without evidence of recovery on withdrawal.

## 20. Falsifier
If the declared output patterns could not be elicited from the same network with connectivity verified unchanged, only from networks differing in connectivity, the reconfiguration claim is wrong.

## 21. Competency questions
- Which configuration is this network in now, and what selects it?
- Is an abnormal output pattern reversible by changing the modulatory state?

## 22. Axiom bindings
- A01 Contextualized identity: configurations are declared for a named network in a named context.
- A02 State-time binding: the active configuration is time-indexed.
- A56 Regime awareness: the same inputs give different outputs in different configurations.

## 23. Source register
- S1: Marder E, Bucher D, 2007, Understanding circuit dynamics using the stomatogastric nervous system of lobsters and crabs, Annual Review of Physiology 69:291 to 316.
- S2: McCormick DA, 1992, Neurotransmitter actions in the thalamus and cerebral cortex and their role in neuromodulation of thalamocortical activity, Progress in Neurobiology 39(4):337 to 388.

## 24. Known gaps and limitations
"Structurally fixed" is scale-relative: synaptic strength changes are structural at one scale and parametric at another, so the record requires the declared structural graph to be named. Most direct evidence is invertebrate; mammalian claims are weaker and graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
