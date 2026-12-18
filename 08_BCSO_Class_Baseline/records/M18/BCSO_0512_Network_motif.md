---
id: BCSO:0512
label: Network motif
module: M18
parent: BCSO:0009
constraints: A31, A34, A37, A40
predicates: none
links:
  - BCSOR:001 BCSO:0009 | part of: a motif is a recurring subgraph of the network's topology, counted against a randomised null
  - BCSOR:004 BCSO:0013 | has function: each motif class has a characteristic dynamical function, which is why the pattern is worth naming
  - BCSOR:064 BCSO:0035 | maps to: negative autoregulation is the simplest motif and is a negative feedback loop of one component on itself
  - BCSOR:025 BCSO:0043 | contributes to: motif composition sets response speed, stability and whether a circuit is bistable
  - BCSOR:066 BCSO:0213 | has boundary condition: significance is relative to the randomisation null chosen, and the function depends on parameters the topology does not fix
  - BCSOR:097 BCSO:0507 | coupled to: modularity and motif composition are two readings of the same structure at different sizes
---
# BCSO:0512 Network motif

## 1. Identity
ID BCSO:0512, label Network motif, module M18 Multiscale, Network & Regime Dynamics, release parent BCSO:0009 Topology, tier 3.
Release definition (RC-3.0 draft): "A small connectivity pattern recurring in a network significantly more often than in randomised networks, with characteristic dynamical function."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A pattern: an information artifact describing a recurring subgraph type, with a statistical criterion for recurrence and an associated dynamical behaviour. Parent Topology BCSO:0009 fits, since a motif is a structural feature of a network. An instance in a particular network, this feedforward loop among these three components, is an occurrence of the pattern rather than the pattern itself, and a profile needs both. [authoring judgment]

## 3. Scope and distinctions
Instances are motif classes: negative autoregulation, in which a component represses its own production; the coherent and incoherent feedforward loops, in which an upstream element acts both directly and through an intermediate; single-input modules, which coordinate timing across many targets; dense overlapping regulons; and bistable switches built from mutual repression with cooperativity [S2, high] [S3, high] [S4, high].
- Topology BCSO:0009: the parent, the whole structure.
- Centrality BCSO:0510: a per-element measure. A motif is a local multi-element pattern, and the two can disagree about which part of a network matters.
- Modularity BCSO:0507: decomposition into weakly coupled groups, a larger-scale reading of the same structure.
- Mechanism BCSO:0116: a motif is a structural pattern whose dynamical behaviour is a mechanism candidate; it becomes a mechanism when parameters and context are supplied (A14).
- Negative feedback BCSO:0035 and Positive feedback BCSO:0036: the control-theoretic descriptions of what some motifs implement; the link in field 6 records the correspondence for negative autoregulation.
- Functional unit BCSO:0505: a repeated anatomical or physiological unit, not a connectivity pattern.
- Hierarchical feedback loop BCSO:0318: a control architecture spanning levels, larger than a motif.
- A frequent subgraph is not a motif unless it is frequent relative to a declared null: the statistical criterion is part of the definition, and dropping it is the most common misuse [S2, high].

## 4. Necessary conditions
- A declared network with node and edge semantics, including edge sign and direction where the motif's function depends on them.
- A subgraph pattern of small size, conventionally three or four nodes.
- Over-representation relative to a declared randomised null, with a significance criterion (remove the null and the claim is empty).
- An associated dynamical behaviour, which is what distinguishes a motif from an arbitrary over-represented pattern; the behaviour requires parameters, which the topology alone does not supply.

## 5. Required attributes
- `pattern` as a signed, directed subgraph, `size`, `network_ref` with node and edge semantics, `null_model` (degree-preserving randomisation or other), `count_observed`, `count_null` with its distribution, `z_score` or p-value, `claimed_function`, `parameter_assumptions` for that function, `scale` (A37).

## 6. Connections
- is_a BCSO:0009 Topology (frozen parent, M01).
- part of (BCSOR:001) BCSO:0009 Topology: a motif is a recurring subgraph of the topology, which is also why the statistical null is needed; a part of a structure is not interesting merely for existing.
- has function (BCSOR:004) BCSO:0013 Function: each class has a characteristic behaviour, such as sign-sensitive delay or accelerated response, which is the reason the pattern is named rather than merely counted.
- maps to (BCSOR:064) BCSO:0035 Negative feedback: negative autoregulation is a one-component negative feedback loop, so the motif vocabulary and the control vocabulary describe the same object.
- contributes to (BCSOR:025) BCSO:0043 Stability: motif composition sets response speed, noise suppression and whether a circuit has one stable state or two.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: significance depends on the randomisation null, and the dynamical function depends on rate constants and cooperativity that the topology does not determine.
- coupled to (BCSOR:097) BCSO:0507 Modularity: the two are readings of the same structure at different scales, and a motif census does not entail a modular decomposition or the reverse.
- Incoming: Centrality BCSO:0510 is the per-element counterpart; Attractor BCSO:0500 and Limit cycle BCSO:0506 are the dynamical objects that motifs with the right parameters produce; Counter-regulatory signalling BCSO:0311 in M03 is a physiological realization of the feedback motifs.

## 7. Domain profile bindings
Not warranted: a connectivity pattern has no terminology code; a profile declares the network's node and edge semantics and the motif census method, and the components a motif occurrence names carry their own codes.

## 8. Physiological exemplar
Transcriptional regulation gave the class its evidence. In the Escherichia coli transcription network, a small number of subgraph types occur far more often than in degree-matched randomised networks, among them negative autoregulation, the feedforward loop and the single-input module, and the same approach found characteristic motif sets in other biological and engineered networks [S2, high] [S3, high]. The functions were then established experimentally rather than assumed: negative autoregulation speeds the response time of a gene circuit and reduces cell-to-cell variation, demonstrated by building the circuit with and without the feedback and measuring the rise time [S5, high]; the coherent feedforward loop with AND logic acts as a sign-sensitive delay that filters brief input pulses while passing sustained ones, and the incoherent form generates a pulse and accelerates response [S4, high]. In the circulatory exemplar the honest reading is architectural: the baroreflex is a negative feedback loop and the counter-regulatory hormonal responses to haemorrhage form a coherent feedforward arrangement in which a single upstream signal drives both an immediate effector and a slower one, so the sustained-versus-transient filtering that the motif literature describes is the same thing clinicians call distinguishing a real haemorrhage from a transient stimulus [authoring judgment].

## 9. Failure and pathophysiology
Three failures. Statistics: motif significance depends on the null, and a degree-preserving randomisation is the minimum, since degree sequence alone generates apparent over-representation of several patterns; results change with the null and with the handling of subgraph overlap [S2, high] [authoring judgment]. Function by pattern: the same topology can behave in opposite ways depending on parameters, so inferring a function from a motif's shape, without rate constants, cooperativity and input statistics, is an inference the structure does not support [S4, high]. Evolutionary over-reading: over-representation is sometimes presented as evidence of selection for the function, although duplication and other structural processes can produce the same counts; the structural claim and the selection claim are separate (A14). Clinically, the failure is reading a published motif census of a pathway as a mechanism in a patient, when the census is a property of a reference network at a reference scale (A37, A53).

## 10. Observables and measurement
Counted by subgraph enumeration or sampling over the network, with counts compared against an ensemble of randomised networks preserving degree sequence and, in signed networks, the sign distribution; reported as a z-score with a count threshold and a p-value, since a large z on a handful of occurrences is not a finding [S2, high]. Functional claims are tested dynamically, by perturbation of the circuit or by simulation with measured parameters, not by the census [S4, high] [S5, high].

## 11. Temporal behaviour
The pattern is static; the function it carries is about timing, which is the class's point. Negative autoregulation shortens the rise time of a circuit relative to simple regulation, demonstrated experimentally on a time scale of tens of minutes in bacteria; the coherent feedforward loop's delay is set by the intermediate's accumulation time and is what filters inputs shorter than that delay [S4, high] [S5, high]. Networks themselves change over developmental and evolutionary time, so a census has a time index like any other structural measurement.

## 12. Clinical reasoning use
Question: does this part of the network have a structure whose dynamical behaviour explains the timing we observe, such as a delayed or filtered response to a sustained input? The error from ignoring the class is treating every regulatory arrangement as a direct link, which cannot explain why a transient stimulus produces no response while a sustained one does; the error from over-applying it is attributing a function to a shape. The release row's why_needed, which names feedforward loops, negative autoregulation and bistable switches recurring across gene, neural and engineered circuits, holds [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: a connectivity pattern is not an intervention and has no pharmacological content; the experimental evidence for motif function is cited in fields 8 and 11 where the claims are made.

## 14. Non-biological realization
Reusable circuit patterns in neural networks and control software, as the release row's translation note has it: a retry with backoff is a negative feedback motif, a debounce is a coherent feedforward loop acting as a sign-sensitive delay, and a latch is a bistable switch. These are genuine instances of the same formal patterns rather than analogies, which is unsurprising since the motif concept was applied to engineered networks in the founding work alongside biological ones [S1, high] [S2, high]. Mapping kind: structural; TM0, because no target-domain validation of the function is claimed here. [authoring judgment]

## 15. Mathematical representation
Structurally, a motif is an isomorphism class of small signed directed subgraphs with a significance statistic: z = (N_obs − ⟨N_rand⟩)/σ_rand, computed against an ensemble of networks preserving the degree sequence, with a motif declared when z exceeds a threshold, the p-value is small and the absolute count is above a minimum [S2, high]. Dynamically, each class corresponds to an equation set: negative autoregulation is dX/dt = β/(1 + (X/K)^n) − αX, whose response time to steady state is shorter than the simple regulation dX/dt = β − αX with the same steady state, which is the result that was tested experimentally [S4, high] [S5, high]. The coherent AND-gated feedforward loop is dZ/dt = β_Z·f(X)·f(Y) − α_Z·Z with Y driven by X, so Z rises only after Y crosses its threshold, giving the delay on activation and none on deactivation that defines sign-sensitivity [S4, high].

## 16. Parameters and ranges
- motif significance score threshold, with a minimum occurrence count alongside it | z_motif | above 2 | dimensionless | [S2, high]
- subgraph size conventionally enumerated in a motif census | n_motif | 3 to 4 | nodes | [S2, high]
- response time of a simply regulated gene, the baseline that autoregulation shortens | t_half_simple | ln 2 divided by the removal rate alpha | time unit of the model | [S4, high]
- Hill coefficient required for bistability in a mutual-repression switch | n_hill | above 1 | dimensionless | [S4, high]

## 17. Computational realization
A `MotifCensus` over a `Graph`: pattern enumeration, null ensemble, counts, z-scores, and a separate `MotifOccurrence` record for each instance in a specific network with its components. RT04 (type and unit checker) refuses a census whose network lacks edge sign or direction where the pattern requires them; RT05 (semantic validator) refuses a motif claim with no declared null model or with a count below the declared minimum, and refuses a functional claim derived from topology alone without parameter assumptions (A14); RT08 (planner) may use a motif's predicted timing behaviour only when the parameters supporting it are declared; RT03 carries the network and census method in the profile. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class; a motif-based mechanism claim reaches the runtime through P018 MechanismMatched, which requires the mechanism rather than the pattern.

## 19. Executable check
`motif_census(graph, size)` refuses a network without declared edge direction and sign where the pattern depends on them, refuses to report a motif without a declared randomisation null, refuses a motif call whose absolute occurrence count is below the declared minimum however large the z-score, and refuses to attach a dynamical function to an occurrence when no parameter assumptions are recorded.

## 20. Falsifier
If motif counts in a network did not differ from those in degree-preserving randomised ensembles, the pattern would not be a motif there, however familiar its shape. For the functional claims specifically: if a synthetic negative autoregulation circuit showed no faster rise to steady state than a simply regulated circuit with the same final level, the result this record relies on would be refuted; and if a coherent AND-gated feedforward loop passed brief input pulses as readily as sustained ones, the sign-sensitive delay function would be wrong.

## 21. Competency questions
- Which small connectivity patterns are over-represented in this network, against which null?
- What timing behaviour does a given occurrence predict, and which parameters does that prediction need?
- Does the observed response timing match the motif's predicted behaviour, or does it need a different structure?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the null model and the parameter assumptions are the declared limits of both the statistical and the functional claim.
- A34 Semantic determinacy: node and edge semantics, including sign and direction, are typed so a census is reproducible.
- A37 Multi-scale consistency: a motif census at one scale, such as a transcription network, is not projected to another, such as a tissue-level circuit.
- A40 Falsifiability: the functional claims are stated so that a synthetic circuit experiment could show them to be false, as the cited work did.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0512.
- S2: Milo R, Shen-Orr S, Itzkovitz S, Kashtan N, Chklovskii D and Alon U, 2002, Network motifs: simple building blocks of complex networks, Science 298(5594):824 to 827.
- S3: Shen-Orr SS, Milo R, Mangan S and Alon U, 2002, Network motifs in the transcriptional regulation network of Escherichia coli, Nature Genetics 31(1):64 to 68.
- S4: Alon U, 2007, Network motifs: theory and experimental approaches, Nature Reviews Genetics 8(6):450 to 461.
- S5: Rosenfeld N, Elowitz MB and Alon U, 2002, Negative autoregulation speeds the response times of transcription networks, Journal of Molecular Biology 323(5):785 to 793.

## 24. Known gaps and limitations
Release finding: the definition bundles a statistical criterion, over-representation against randomised networks, with a functional claim, characteristic dynamical function, as though they came together; they do not. Over-representation is established by a census and the function only by dynamics with parameters, and a pattern can satisfy either condition without the other. Field 4 keeps both as necessary conditions and field 9 records that the usual error is to infer the second from the first. Release finding: the definition does not say which null, although the result depends on it; field 5 makes the null model a required attribute. Release finding: the release provides no way to distinguish a motif class from an occurrence of it in a particular network, which a runtime needs, since the census is about the first and a mechanism claim about the second; the record carries both as separate objects in field 17. Release finding: Network motif and Centrality BCSO:0510 share the parent Topology BCSO:0009 but answer different questions and can disagree about which part of a network is important; nothing in the release records that, and BCSOR:097 coupled to is used here only between motif and modularity. No census was run in this session; all counts and functional results are cited from the founding literature.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
