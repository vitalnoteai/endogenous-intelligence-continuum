---
id: BCSO:0859
label: Computation
module: M28
parent: BCSO:0014
constraints: A35, A37, A53, A60
predicates: none
links:
  - BCSOR:059 BCSO:0855 | a computation proceeds according to an algorithm or rule that specifies its input-output transformation
  - BCSOR:002 BCSO:0030 | process of: computation is the process by which an estimator turns observations into state estimates
  - BCSOR:002 BCSO:0031 | process of: a controller computes control action from control error
  - BCSOR:015 BCSO:0324 | physical computation consumes free energy: neural signalling is paid for in ATP
  - BCSOR:114 BCSO:0687 | realized by: neural evidence accumulation toward a decision bound realizes a computation (drift-diffusion)
  - BCSOR:071 BCSO:0227 | every physical computation takes time, a latency that adds delay to any loop it sits in
---
# BCSO:0859 Computation

## 1. Identity
ID BCSO:0859, label Computation, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0014 Process, tier 2.
Release definition (RC-3.0 draft): "A process that transforms input representations into output representations according to a rule or algorithm."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process. Parent Process fits. A physical process counts as a computation relative to a declared mapping between its physical states and representations (an implementation mapping); without that mapping, any process could be read as computing something (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the physical carrier, the input and output representations, the rule or algorithm, the implementation mapping, and cost (time, energy). Program execution, a model inference pass, a neuron integrating synaptic input to threshold, a cardiologist computing a shock index, and a gene regulatory circuit producing a logic-like output are instances.
- Algorithm BCSO:0855: the specification; computation is its execution. A computation may follow a rule that is not an algorithm (an analogue integration with no discrete steps).
- Signal transduction BCSO:0636 (Tier 1): a biological process that transforms a signal; it is a computation only if input and output are treated as representations under a declared mapping.
- Estimator BCSO:0030 and Controller BCSO:0031: functional entities whose processes are computations.
- Evidence accumulation BCSO:0687 (Tier 2, M23): a specific neural computation.
- Interpretation act BCSO:0363 (Tier 2, M07): a human judgment; partly computational, partly not specifiable.

## 4. Necessary conditions
- Declared input and output representations.
- A rule or algorithm that the transformation follows.
- A physical process whose states map to the representations (implementation mapping).

## 5. Required attributes
- `carrier` (silicon, neurons, molecules, person), `input_repr` and `output_repr` with schemas, `rule_ref` or `algorithm_ref` with version (A35), `implementation_mapping`, `latency`, `energy_cost`, `error_rate`, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- governed by (BCSOR:059) BCSO:0855 Algorithm: the rule followed.
- process of (BCSOR:002) BCSO:0030 Estimator: state estimation.
- process of (BCSOR:002) BCSO:0031 Controller: computing control action.
- consumes (BCSOR:015) BCSO:0324 Energy currency: ATP.
- realized by (BCSOR:114) BCSO:0687 Evidence accumulation.
- has latency (BCSOR:071) BCSO:0227 Latency.
- Incoming: Algorithm BCSO:0855 is realized in Computation.

## 7. Domain profile bindings
Not warranted: computation is a domain-neutral process; software execution is identified by system and version in an engineering profile, and neural computation has no terminology code.

## 8. Physiological exemplar
Neural computation: a neuron sums synaptic currents on its membrane (capacitance and conductance set the integration time constant) and fires when threshold is crossed, a threshold-logic operation first formalized by McCulloch and Pitts [S1, high] [S2, moderate]. Perceptual decisions in primates are well described as accumulation of noisy evidence to a bound, with neurons in parietal cortex tracking the accumulated quantity [S3, moderate]. Signalling dominates the brain's energy use: most grey matter ATP goes to restoring ion gradients after action potentials and synaptic transmission, and the brain uses about 20 percent of resting oxygen consumption [S4, moderate] [S5, high]. The baroreflex computes a control action (sympathetic and vagal outflow) from the difference between sensed pressure and its set point; in haemorrhage this computation drives compensation. [authoring judgment]

## 9. Failure and pathophysiology
Computation fails through wrong inputs (corrupted representation), wrong rule (a mis-specified algorithm or version), insufficient resources (hypoxia or hypoglycaemia disrupting neural computation within seconds to minutes), and excessive latency [S5, high] [authoring judgment]. Reasoning failure: attributing a computation to a biological process without a declared implementation mapping, or projecting a cell-level computation onto organism behaviour (A37). [authoring judgment]

## 10. Observables and measurement
Inputs and outputs and their mapping (accuracy), latency (ms), throughput (operations per second), energy per operation (J), error rate; for neural computation, electrophysiology and behaviour fitted by models (drift rate, bound) [S3, moderate]. [authoring judgment]

## 11. Temporal behaviour
Computation takes time: neural integration over milliseconds to hundreds of milliseconds (decision times), molecular computations over minutes to hours, digital inference in microseconds to seconds [S3, moderate]. Latency adds delay to any control loop the computation closes. [authoring judgment]

## 12. Clinical reasoning use
Question: what representation goes in, what rule transforms it, and what comes out, with what delay and error? It supports comparing a clinician's, an algorithm's and a physiological controller's computations on the same terms (inputs, rule, cost). Ignoring it leads to treating a model's output as evidence without knowing its rule, version or input domain. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: computation is acted on through its carrier (neurons, devices) and its inputs; drugs that alter neural computation (sedatives, anaesthetics) are recorded under their targets and mechanisms, not under this general process.

## 14. Non-biological realization
Inference passes, program execution and tool calls in agent systems [authoring judgment]. Mapping kind: identity/reuse when both are computations under declared implementation mappings (the same abstract computation can run on neurons or silicon, Marr's levels) [S6, moderate]; claims that a biological circuit computes the same function as a given model are functional mappings at TM0 until validated by input-output tests.

## 15. Mathematical representation
Abstract: a function f: X → Y computed by a process P with implementation mapping m: physical states → representations such that m(P(s)) = f(m(s)) [authoring judgment]. Turing computability: f is computable iff some Turing machine computes it [S7, high]. Threshold unit: y = H(Σ_i w_i x_i − θ), with H the step function [S2, moderate]. Leaky integrator: τ dV/dt = −V + R·I(t), spike when V ≥ V_th [S1, high]. Drift-diffusion: dx = μ dt + σ dW, decision when x reaches ±a [S3, moderate]. Landauer bound on logically irreversible operations: at least k_B T ln 2 per erased bit [S8, high].

## 16. Parameters and ranges
- share of whole-body resting oxygen consumption used by the brain | f_brain,O2 | about 20 | percent | [S5, high]
- Landauer minimum heat per erased bit at 310 K | Q_L,310 | about 2.97 × 10⁻²¹ | J | [authoring judgment]
- leaky integrate-and-fire membrane dynamics | V_LIF | τ dV/dt = −V + R·I | mV | [S1, high]

## 17. Computational realization
A `Computation` run `{carrier, input_repr, output_repr, algorithm_ref and version, implementation_mapping, start, end, latency, energy, outputs}`. RT10 (executor) performs computations for actions; RT06 (event-sourced state store) records inputs, outputs and versions; RT12 (provenance and replay) reproduces them (A35, A60); RT05 (semantic validator) refuses outputs whose algorithm version or input schema is undeclared. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Computation in its source basis; computations produce the values predicates evaluate, and their reproducibility is judged by P013 ReplayValid on the trace rather than on this class.

## 19. Executable check
`check_computation(c)` refuses a run with no declared input and output representation, no algorithm or rule reference with version, or (for a biological process) no implementation mapping; it refuses replay when the recorded inputs or version are missing.

## 20. Falsifier
If the outputs of a process declared to compute f under mapping m did not match f(inputs) beyond the declared error rate across admissible inputs, the process does not compute f under m, and the record's attribution is wrong.

## 21. Competency questions
- What rule, version and inputs produced this output, and can it be replayed?
- Is the neural or physiological process here described as a computation with a declared mapping, or only by analogy?
- What latency and energy does this computation add to the loop it sits in?

## 22. Axiom bindings
- A35 Version provenance: the algorithm or model version used is identifiable.
- A37 Multi-scale consistency: cell-level computation is not projected onto organism behaviour without a declared aggregation.
- A53 Scale binding: the scale of the carrier is declared.
- A60 Executable validation: computations claimed reproducible carry replayable traces.

## 23. Source register
- S1: Hille B, 2001, Ion Channels of Excitable Membranes, 3rd edition, Sinauer; chapters on classical biophysics and excitability; page to confirm.
- S2: McCulloch WS and Pitts W, 1943, A logical calculus of the ideas immanent in nervous activity, Bulletin of Mathematical Biophysics 5:115 to 133.
- S3: Gold JI and Shadlen MN, 2007, The neural basis of decision making, Annual Review of Neuroscience 30:535 to 574.
- S4: Attwell D and Laughlin SB, 2001, An energy budget for signaling in the grey matter of the brain, Journal of Cerebral Blood Flow and Metabolism 21(10):1133 to 1145.
- S5: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapter on cerebral blood flow and brain metabolism; chapter/page to confirm.
- S6: Marr D, 1982, Vision: A Computational Investigation into the Human Representation and Processing of Visual Information, W.H. Freeman; chapter 1.
- S7: Turing AM, 1936, On computable numbers, with an application to the Entscheidungsproblem, Proceedings of the London Mathematical Society s2-42:230 to 265.
- S8: Landauer R, 1961, Irreversibility and heat generation in the computing process, IBM Journal of Research and Development 5(3):183 to 191.

## 24. Known gaps and limitations
Release finding: "transforms input representations into output representations according to a rule" is satisfied by any physical process under a suitably chosen mapping (the triviality problem in philosophy of computation); the class needs a declared implementation mapping, which the record makes a required attribute. Representation BCSO:0679 (Tier 1, M23) has parent System state, which makes "input representation" a state; that reading works for neural computation but not for symbols in a record. Wanted link: Computational complexity BCSO:0874 (Tier 3) for cost; State machine BCSO:0879 (Tier 3). Wanted relation: "implements / implemented by" between a physical process and an abstract computation, with the mapping; BCSOR:114 realized by is the nearest fit; BCSOR:059 governed by is used for the algorithm link though its family is Governance.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
