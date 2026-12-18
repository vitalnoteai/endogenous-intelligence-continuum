---
id: BCSO:0656
label: Synaptic transmission
module: M22
parent: BCSO:0638
constraints: A01, A02, A37
predicates: none
links:
  - BCSOR:003 BCSO:0640 | synaptic transmission is the usual carrier of driver signals between neurons
  - BCSOR:001 BCSO:0007 | part of: a synapse is the connection over which this process runs
  - BCSOR:111 BCSO:0654 | inhibited by: reuptake and enzymatic hydrolysis in the cleft terminate the transmission
  - BCSOR:071 BCSO:0227 | synaptic transmission has a latency on the order of a millisecond
---
# BCSO:0656 Synaptic transmission

## 1. Identity
ID BCSO:0656, label Synaptic transmission, module M22 Signalling & Neuromodulation, parent BCSO:0638 Signalling process (RC-3.0 draft addition, Tier 2).
Definition: "Signalling process in which a neuron releases a messenger into a confined synaptic cleft acting on closely apposed receptors, giving addressed, fast, spatially precise transmission."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process; the addressed, point-to-point signalling mode. Parent Signalling process BCSO:0638 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the presynaptic neuron, the transmitter, the cleft and the postsynaptic receptor: a sympathetic postganglionic terminal releasing noradrenaline onto alpha-1 receptors of arteriolar smooth muscle; the neuromuscular junction releasing acetylcholine onto nicotinic receptors.
- Volume transmission BCSO:0659: diffusion beyond the cleft to extrasynaptic receptors on many receivers.
- Paracrine signalling BCSO:0647: local diffusion in tissue without an apposed structure.
- Connection BCSO:0007: the synapse as a structure; transmission is the process over it.
- Driver signal BCSO:0640: the content carried; synaptic transmission is a mode that usually carries drivers but can also carry modulation.

## 4. Necessary conditions
- Release into a confined cleft between apposed membranes, so the signal is addressed to a specific receiver.
- Postsynaptic receptors facing the release site.
- Rapid termination within the cleft, which gives temporal precision.

## 5. Required attributes
- `presynaptic_ref`, `postsynaptic_ref`, `transmitter_ref`, `receptor_ref`, `cleft width`, `latency`, `termination mechanism`, `time` (A02), `scale` (A37).

## 6. Connections
- is_a BCSO:0638 Signalling process (parent).
- participates in (BCSOR:003) BCSO:0640 Driver signal: fast synaptic transmission is how driver content reaches a receiver.
- part of (BCSOR:001) BCSO:0007 Connection: read as part of, the process runs over the synaptic connection.
- inhibited by (BCSOR:111) BCSO:0654 Signal termination: reuptake and hydrolysis end the signal in the cleft.
- has latency (BCSOR:071) BCSO:0227 Latency: synaptic delay of roughly 0.5 to 1 millisecond at a fast chemical synapse.

## 7. Domain profile bindings
Not warranted: synaptic transmission is a physiological mode; clinical codes apply to disorders of transmission rather than to the process class itself.

## 8. Physiological exemplar
At fast chemical synapses, an action potential opens presynaptic calcium channels, vesicles fuse and transmitter crosses a cleft of roughly 20 to 40 nanometres to open postsynaptic ionotropic channels, with a synaptic delay of about 0.5 to 1 millisecond [S1, high]. In haemorrhage, sympathetic postganglionic terminals use this mode to deliver noradrenaline to vascular smooth muscle, which is why neural vasoconstriction is nearly immediate while hormonal vasoconstriction takes minutes [S1, high].

## 9. Failure and pathophysiology
Transmission fails presynaptically (botulinum toxin blocking release), postsynaptically (myasthenia gravis, nicotinic receptor blockade by neuromuscular blocking agents) or through termination failure (anticholinesterase poisoning) [S2, high]. Reasoning fails when weakness is attributed to the muscle while the lesion is at the junction [authoring judgment].

## 10. Observables and measurement
Electrophysiology: synaptic delay and postsynaptic potential amplitude in research; clinically, nerve conduction studies and repetitive stimulation with decrement, and train-of-four monitoring during neuromuscular blockade [S2, high].

## 11. Temporal behaviour
Sub-millisecond to millisecond onset, with the signal ending within milliseconds to tens of milliseconds; this is the fastest signalling mode in the body and the only one fast enough for motor control [S1, high].

## 12. Clinical reasoning use
Question: is this effect delivered by an addressed fast channel or by a diffuse slow one? The distinction sets the expected onset, the expected precision and where a block would act, for example separating neuromuscular blockade from sedation as the cause of an unresponsive patient [S2, high].

## 13. Intervention and pharmacological evidence
Non-depolarising neuromuscular blocking agents competitively block postsynaptic nicotinic receptors, and their action is reversed by acetylcholinesterase inhibition (neostigmine) or by encapsulation (sugammadex for aminosteroid agents) [Evidence: mechanistic] [S2, high]. Noradrenaline reuptake inhibition raises synaptic noradrenaline by slowing termination rather than by increasing release [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
A weighted point-to-point connection carrying content activations between two named units, as distinct from a broadcast variable [authoring judgment]. Mapping kind: functional; TM0. Vesicular quantal release and short-term plasticity have no counterpart in a plain weighted edge.

## 15. Mathematical representation
Postsynaptic current I(t) = g_syn(t)·(V − E_rev) with g_syn(t) = g_max·(exp(−t/tau_decay) − exp(−t/tau_rise)) after a delay t_d; release is probabilistic with probability p per vesicle site, so amplitude is quantal. [authoring judgment]

## 16. Parameters and ranges
- synaptic cleft width at a fast chemical synapse | w_cleft | about 20 to 40 | nm | [S1, high]
- synaptic delay | t_d_syn | about 0.5 to 1 | ms | [S1, high]

## 17. Computational realization
A `SignallingProcess` with `mode = synaptic`, a named pre- and postsynaptic reference and a latency in milliseconds. RT05 refuses a synaptic claim with no apposed receiver or no cleft, and refuses a latency of seconds on a declared synaptic channel; RT07 uses the mode to set the expected onset of an effect. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names Synaptic transmission in its source basis, and the predicates read system-level states rather than individual synapses.

## 19. Executable check
`validate_synaptic(p)` refuses an instance with no named postsynaptic receiver, refuses one where the receptor is not apposed to the release site, and refuses a declared latency outside the millisecond range for a fast chemical synapse.

## 20. Falsifier
If the postsynaptic response survived complete blockade of the declared postsynaptic receptor, or occurred in receivers distant from the release site with equal amplitude, the transmission is not synaptic as claimed.

## 21. Competency questions
- Which receiver is addressed by this release, and how fast does the effect start?
- Is a block presynaptic, postsynaptic or at termination?

## 22. Axiom bindings
- A01 Contextualized identity: pre- and postsynaptic partners are declared.
- A02 State-time binding: release and response are time-indexed at millisecond resolution.
- A37 Multi-scale consistency: a synaptic claim supports an organ-level claim only through the declared chain.

## 23. Source register
- S1: Kandel ER, Koester JD, Mack SH, Siegelbaum SA (eds), 2021, Principles of Neural Science, 6th edition, McGraw Hill; synaptic transmission chapters; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; neurotransmission, neuromuscular blocking agents and anticholinesterase chapters; edition and page to confirm.

## 24. Known gaps and limitations
The definition bundles "addressed, fast, spatially precise", but slow metabotropic signalling also occurs at synapses, so speed is typical rather than necessary; the record treats addressing and apposition as the necessary features. Electrical synapses (gap junctions) are excluded by the requirement of a released messenger and fall under juxtacrine signalling in Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
