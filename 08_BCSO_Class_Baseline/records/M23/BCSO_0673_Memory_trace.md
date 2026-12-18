---
id: BCSO:0673
label: Memory trace
module: M23
parent: BCSO:0679
constraints: A02, A03, A35
predicates: none
links:
  - BCSOR:007 BCSO:0305 | a trace is carried by changed parameter values of its substrate (synaptic weights, intrinsic excitability, model weights)
  - BCSOR:070 BCSO:0222 | a trace persists for a declared duration, from minutes (labile) to a lifetime
  - BCSOR:019 BCSO:0061 | a trace can be perturbed: interference, protein-synthesis blockade after retrieval, electroconvulsive therapy, overwriting
  - BCSOR:064 BCSO:0812 | maps to: a stored record in a knowledge base is the artifact counterpart of a memory trace (heuristic)
---
# BCSO:0673 Memory trace

## 1. Identity
ID BCSO:0673, label Memory trace, module M23 Cognition & Learning, parent BCSO:0679 Representation. Tier 1, RC-3.0 draft addition.
Definition: "A persistent change in a substrate, produced by learning, that encodes acquired information and can support later retrieval (engram)."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A material change (in synapses, cells, or stored weights) that bears information. Parent Representation partly fits: a trace stands in systematic correspondence with past experience, but a dormant trace is not currently "used by the system to guide processing", which the parent's definition requires (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance needs a substrate, a change in it caused by learning, persistence beyond the learning episode, and a capacity to support retrieval. The set of hippocampal and cortical cells whose reactivation recalls a fear memory is one [S1, high]; the weight changes in a sepsis model produced by training on 2019 to 2023 admissions are another.
- Learning BCSO:0672: the process; the trace is its product.
- Representation BCSO:0679: the parent; a trace is a stored representation, possibly not currently active, whereas an active representation may be transient (a percept).
- Knowledge claim BCSO:0812: an explicit proposition in a knowledge base with provenance; the artifact counterpart (mapped). A trace has no provenance by itself.
- Observation record BCSO:0096: an external record of an observation; a trace is internal and reconstructive, not a faithful record (A03).
- Wanted Tier 2 neighbours: Consolidation BCSO:0683, Retrieval BCSO:0707, Forgetting BCSO:0691, Memory system BCSO:0697 (field 24).

## 4. Necessary conditions
- A physical change in a substrate. A memory with no substrate change is not a trace.
- Produced by learning (experience). A change from injury or development is not a trace.
- Persistence beyond the learning episode.
- Capacity to support retrieval, even if not currently accessible.

## 5. Required attributes
- `substrate` (cell ensemble, synapse set, weight tensor, store) and `scale` (A53).
- `encoding_time` (A02), `source_experience_ref`, `content_summary`.
- `stability_state` (labile, consolidated, reactivated-labile), `last_retrieval_time`, `version` for artificial stores (A35).

## 6. Connections
- is_a BCSO:0679 Representation (fit qualified; field 24).
- has state variable (BCSOR:007) BCSO:0305 Parameter: the trace is the change in slow parameters such as synaptic weights.
- persists for (BCSOR:070) BCSO:0222 Duration: labile minutes to hours, consolidated years.
- perturbed by (BCSOR:019) BCSO:0061 Perturbation: interference, reconsolidation blockade, ECT, overwriting.
- maps to (BCSOR:064) BCSO:0812 Knowledge claim: artifact counterpart.
- Incoming: Learning BCSO:0672 causes it.

## 7. Domain profile bindings
Not warranted: a memory trace is a theoretical neuroscience construct with no clinical terminology or laboratory code.

## 8. Physiological exemplar
Optogenetic reactivation of dentate gyrus cells tagged during fear conditioning elicited freezing in a different context, showing that a sparse cell ensemble is sufficient to recall the memory [S2, high]; engram research since then identifies traces as ensembles whose activity is necessary and sufficient for recall [S1, high]. Long-term potentiation can persist for hours in anaesthetized and for weeks to months in chronically implanted animals [S3, moderate]. Clinical exemplar: a clinician's memory of a specific missed splenic haemorrhage is an episodic trace that later shapes triage; like all traces it is reconstructive, so the remembered heart rate may not match the chart (A03). [authoring judgment]

## 9. Failure and pathophysiology
Encoding failure (benzodiazepine anterograde amnesia) [S4, high]; failure of consolidation; retrieval failure with an intact trace, shown in mice where engram cells retained memory under induced retrograde amnesia and could be reactivated optogenetically [S5, moderate]; distortion and false memory; interference. In artificial systems: catastrophic overwriting of weights, stale cache entries served as current. Reasoning failure: treating a recalled trace as an observation record. [authoring judgment]

## 10. Observables and measurement
Behavioural recall and recognition tests; in animals, activity-dependent tagging and reactivation of ensembles [S2, high]; synaptic potentiation measures [S3, moderate]; in artificial systems, weight diffs between versions, probes for stored content, and retrieval accuracy from a vector store. [authoring judgment]

## 11. Temporal behaviour
New traces are labile for hours and depend on protein synthesis for stabilization; retrieval can return a consolidated trace to a labile state requiring reconsolidation, and blocking protein synthesis in the amygdala just after retrieval impaired later fear memory in rats [S6, high]. Systems consolidation reorganizes traces from hippocampus toward neocortex over weeks to years [S7, moderate]. Retention declines roughly as a power function of time [S8, moderate].

## 12. Clinical reasoning use
Question: is this recalled information a memory or a record? A clinician's recollection of "the last patient like this" is a trace, subject to distortion and selective retention of vivid cases (availability). Ignoring the distinction allows a vivid trace to stand in for evidence. In amnesia, the question "storage or retrieval failure?" guides prognosis. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Benzodiazepines such as midazolam block encoding of new traces during their effect [Evidence: mechanistic] [S4, high].
- Post-retrieval propranolol was tested to weaken traumatic memory traces by blocking reconsolidation; a small randomized study reported reduced physiological responding to trauma scripts [Evidence: RCT] [S9, low]. Replication in humans has been inconsistent and it is not standard treatment. [authoring judgment]
- Protein-synthesis blockade after retrieval disrupts traces in rodents [Evidence: mechanistic] [S6, high].

## 14. Non-biological realization
Stored weights in a trained model; cache entries; records in a vector store used for retrieval-augmented generation. Mapping kind: functional (persistent change that supports later retrieval); TM0. Weight-based storage in artificial networks is distributed and superposed like biological traces, but has no consolidation or reconsolidation unless engineered. [authoring judgment]

## 15. Mathematical representation
Trace as parameter change: τ = Δθ = θ(t_enc + Δ) − θ(t_enc − ε), with persistence ∥τ(t)∥ > 0 for t ≫ t_enc. Hopfield associative memory: W = (1/N)·Σ_μ ξ^μ(ξ^μ)ᵀ with zero diagonal; retrieval by s_{t+1} = sign(W·s_t) from a partial cue; capacity about 0.14 to 0.15 N patterns for N units before retrieval errors grow [S10, moderate]. Retention: P(recall ∣ t) ≈ a·(1 + b·t)^(−c) (power-law form) [S8, moderate]. Reconsolidation: retrieval sets stability_state to labile for a window T_recon during which perturbation can alter τ [S6, high].

## 16. Parameters and ranges
- persistence of LTP in chronically implanted animals | T_LTP | days to months | time | [S3, moderate]
- Hopfield network storage capacity | p_max | about 0.14 to 0.15 times N | patterns | [S10, moderate]
- reconsolidation window: protein-synthesis blockade effective immediately after retrieval and not when delayed by hours | T_recon | under about 6 | h | [S6, moderate]

## 17. Computational realization
A `MemoryTrace` entry: substrate, content summary, encoding time, source experience, stability state, version. RT06 (event-sourced state store) holds artificial traces (weights, cached items) as versioned objects. RT05 (semantic validator) types recalled content as recall, not observation, so it cannot satisfy an evidence requirement meant for a measurement (A03). RT11 (monitor) flags stale stored items whose source data have been superseded. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P006 EvidenceSufficient requires provenance and freshness; a memory trace without provenance cannot by itself satisfy it.

## 19. Executable check
Given an instance, verify substrate, encoding time and source experience. It refuses a trace offered as an observation record, refuses a stored artificial trace without a version, and returns UNKNOWN for content whose source has been superseded.

## 20. Falsifier
If memories could be recalled after complete removal or silencing of every candidate substrate change (no ensemble, no synaptic or weight change), the claim that recall depends on a physical trace would be false; ensemble-silencing experiments that abolish recall support the claim [S1, high].

## 21. Competency questions
- Where is this information stored, since when, and from what experience?
- Is a failure of recall a storage loss or a retrieval failure?
- Is a recalled item being used where a record is required?

## 22. Axiom bindings
- A02 State-time binding: a trace has an encoding time and a stability state that changes in time.
- A03 Observation-state separation: a recalled trace is not an observation of the past state.
- A35 Version provenance: stored artificial traces (weights, cached items) need versions.

## 23. Source register
- S1: Josselyn SA and Tonegawa S, 2020, Memory engrams: recalling the past and imagining the future, Science 367(6473):eaaw4325.
- S2: Liu X et al., 2012, Optogenetic stimulation of a hippocampal engram activates fear memory recall, Nature 484(7394):381 to 385.
- S3: Abraham WC, 2003, How long will long-term potentiation last?, Philosophical Transactions of the Royal Society B 358(1432):735 to 744.
- S4: Midazolam injection, US prescribing information (FDA label, DailyMed); amnesia in clinical pharmacology; version to confirm.
- S5: Ryan TJ, Roy DS, Pignatelli M, Arons A and Tonegawa S, 2015, Engram cells retain memory under retrograde amnesia, Science 348(6238):1007 to 1013.
- S6: Nader K, Schafe GE and LeDoux JE, 2000, Fear memories require protein synthesis in the amygdala for reconsolidation after retrieval, Nature 406(6797):722 to 726.
- S7: Frankland PW and Bontempi B, 2005, The organization of recent and remote memories, Nature Reviews Neuroscience 6(2):119 to 130.
- S8: Wixted JT, 2004, The psychology and neuroscience of forgetting, Annual Review of Psychology 55:235 to 269.
- S9: Brunet A et al., 2008, Effect of post-retrieval propranolol on psychophysiologic responding during subsequent script-driven traumatic imagery in post-traumatic stress disorder, Journal of Psychiatric Research 42(6):503 to 506.
- S10: Hopfield JJ, 1982, Neural networks and physical systems with emergent collective computational abilities, Proceedings of the National Academy of Sciences 79(8):2554 to 2558.

## 24. Known gaps and limitations
- Release finding: parent Representation (BCSO:0679) requires being "used by the system to guide processing"; a dormant or silent engram is not in use, so the parent fits only active or retrievable traces. Representation's own parent System state also sits awkwardly with a structural change.
- Wanted links (Tier 2): BCSOR:044 BCSO:0683 Consolidation (follows encoding), BCSOR:003 BCSO:0707 Retrieval, BCSOR:111 BCSO:0691 Forgetting and BCSO:0696 Interference, BCSOR:001 BCSO:0697 Memory system (part of), Tier 2.
- Relation wished: "encodes / encoded by" (trace to information content).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
