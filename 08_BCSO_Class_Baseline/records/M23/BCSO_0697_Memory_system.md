---
id: BCSO:0697
label: Memory system
module: M23
parent: BCSO:0002
constraints: A01, A53
predicates: none
links:
  - BCSOR:002 BCSO:0684 | has process: each memory system has its own encoding process with characteristic properties
  - BCSOR:002 BCSO:0707 | has process: each memory system has its own retrieval process and cue requirements
  - BCSOR:002 BCSO:0683 | has process: stored traces in declarative systems are consolidated over time
  - BCSOR:001 BCSO:0673 | has part: the stored memory traces are parts of the memory system that holds them
  - BCSOR:018 BCSO:0048 | constrained by: each memory system has a characteristic capacity (working memory a few items, long-term stores much larger)
  - BCSOR:111 BCSO:0343 | inhibited by: injury to the structures of one system (medial temporal lobe, striatum) impairs that system and spares others
---
# BCSO:0697 Memory system

## 1. Identity
ID BCSO:0697, label Memory system, module M23 Cognition & Learning, parent BCSO:0002 Subsystem. Tier 2, RC-3.0 draft addition.
Definition: "A subsystem specialized to store and retrieve a class of information under characteristic encoding, retention and retrieval properties."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A subsystem (material system with processes), identified by the class of information it stores and its encoding, retention and retrieval properties. Parent Subsystem fits under a declared boundary (A01). [authoring judgment]

## 3. Scope and distinctions
An instance needs a declared boundary within a larger system, a class of information stored, and characteristic encoding, retention and retrieval properties that distinguish it from other memory systems (shown by dissociation). Episodic, semantic, procedural and working memory in humans, and a context window, retrieval index, weights and skill library in an artificial agent, are instances.
- Memory trace BCSO:0673: a stored item; the memory system is the subsystem that holds traces.
- Episodic memory BCSO:0685, Semantic memory BCSO:0710, Procedural memory BCSO:0704, Working memory BCSO:0715: subclasses.
- Representation BCSO:0679: content-bearing state; a memory system holds representations over time.
- Dataset BCSO:0474 and Audit trail BCSO:0182: external records; a memory system is internal to the agent.
- Buffer BCSO:0320: a reserve that absorbs fluctuations; a memory store holds information for later retrieval, not for smoothing flow.

## 4. Necessary conditions
- A declared subsystem boundary (A01). Without one, "memory" is a function of the whole system, not a system.
- Storage and retrieval of a class of information.
- Characteristic properties that differ from other memory systems, ideally shown by dissociation. Without distinguishable properties there is no separate system.

## 5. Required attributes
- `bearer_system`, `boundary` (structures or components), `information_class`.
- `encoding_properties`, `retention_profile` (duration, forgetting), `retrieval_properties` (cue dependence, declarative or not), `capacity`.
- `scale` (A53), `dissociation_evidence`.

## 6. Connections
- is_a BCSO:0002 Subsystem.
- has process (BCSOR:002) BCSO:0684 Encoding.
- has process (BCSOR:002) BCSO:0707 Retrieval.
- has process (BCSOR:002) BCSO:0683 Consolidation.
- has part (BCSOR:001) BCSO:0673 Memory trace.
- constrained by (BCSOR:018) BCSO:0048 Capacity.
- inhibited by (BCSOR:111) BCSO:0343 Injury: selective lesions.
- Incoming: subclasses Episodic memory BCSO:0685, Semantic memory BCSO:0710, Procedural memory BCSO:0704, Working memory BCSO:0715; Encoding BCSO:0684 and Consolidation BCSO:0683 are its processes.

## 7. Domain profile bindings
Not warranted: memory systems are cognitive constructs with anatomical correlates; no clean terminology code identifies a memory system as such.

## 8. Physiological exemplar
Patient H.M. lost the ability to form new declarative memories after medial temporal resection but learned a mirror-drawing skill over days without remembering the sessions, the founding dissociation between declarative and procedural memory [S1, high] [S2, high]. Amnesic patients learned a probabilistic classification task normally while unable to recall the training, and patients with Parkinson disease showed the opposite pattern, a double dissociation between medial temporal and striatal systems [S3, high]. Squire's taxonomy divides long-term memory into declarative (episodic, semantic) and nondeclarative (procedural, priming, conditioning, non-associative) systems [S4, high]. Working memory holds a limited number of items, about four chunks in adults [S5, moderate].

## 9. Failure and pathophysiology
Selective failure of one system: medial temporal amnesia (declarative) [S1, high]; Korsakoff syndrome from thiamine deficiency; striatal disease affecting habit and skill learning [S3, high]; transient global amnesia. Reasoning failure: treating "memory" as a single capacity, so that preserved skills are taken as evidence against amnesia, or a patient's intact general knowledge as evidence of intact recall of recent events. In agents, confusing what the context window holds with what the weights or index hold. [authoring judgment]

## 10. Observables and measurement
Neuropsychological dissociations across tests targeting each system (recall and recognition, skill learning, span tasks) [S3, high]; structural imaging of system structures; in agents, inspection of each store and its retrieval behaviour. [authoring judgment]

## 11. Temporal behaviour
Systems differ in retention: working memory over seconds without rehearsal [S5, moderate], episodic and semantic memory over years, procedural skills over long periods with slow acquisition [S2, high]. Consolidation transfers dependence between systems over time (BCSO:0683).

## 12. Clinical reasoning use
Question: which memory system is impaired and which is spared? It localizes lesions, guides rehabilitation (using spared procedural learning to teach routines to amnesic patients) and informs capacity and safety judgements. Ignoring it treats memory as unitary and misreads mixed performance as inconsistency or malingering. [S3, high] [S4, high]

## 13. Intervention and pharmacological evidence
- Parenteral thiamine is recommended for suspected Wernicke encephalopathy to prevent progression to Korsakoff amnesia [Evidence: guideline] [S6, high].

## 14. Non-biological realization
Separate stores in an artificial agent: context window (working memory), retrieval index or vector store (episodic or semantic), model weights (semantic and procedural), skill or tool library (procedural). Mapping kind: functional (distinct stores with distinct encoding, retention and retrieval properties); TM0. Dissociable failure applies: an index outage spares skills encoded in weights. [authoring judgment]

## 15. Mathematical representation
Memory system M_k = (I_k, E_k, ρ_k, R_k, C_k): information class I_k, encoding map E_k, retention function ρ_k(t), retrieval function R_k(cue), capacity C_k. Dissociation: a lesion or fault L with ΔPerf(tasks of M_j given L) ≈ 0 and ΔPerf(tasks of M_k given L) < 0; double dissociation when another fault reverses the pattern. [authoring judgment]

## 16. Parameters and ranges
- working memory capacity in adults | C_WM | about 3 to 5 | chunks | [S5, moderate]
- retention span of the long-term declarative systems | T_LTM | up to decades | time | [S4, high]

## 17. Computational realization
A `MemoryStore` registry in an agent architecture: each store with information class, write path, retention policy, retrieval interface, capacity and provenance. RT03 (ontology and profile resolver) records which store holds which class of information; RT06 (event-sourced state store) is the authoritative store for governed state, distinct from agent memories; RT05 (semantic validator) refuses to treat an agent store's content as authoritative state. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: provenance predicates must distinguish evidence retrieved from an agent memory store from evidence in the authoritative record.

## 19. Executable check
Given an instance, verify boundary, information class and characteristic properties. It refuses a memory system declared without a boundary or information class, refuses a claim of separate systems without dissociation evidence or a design specification, and returns UNKNOWN for capacity when not measured.

## 20. Falsifier
If performance on declarative and procedural tasks always declined together after focal lesions, with no single or double dissociations across patient groups, the multiple-systems view this class rests on would be wrong.

## 21. Competency questions
- Which memory system is impaired, and which are spared?
- In this agent, which store holds which information, with what retention?
- Is a remembered fact from an agent store or from the authoritative record?

## 22. Axiom bindings
- A01 Contextualized identity: a memory system exists only under a declared subsystem boundary and purpose.
- A53 Scale binding: memory-system claims at the person, region and component scale differ.

## 23. Source register
- S1: Scoville WB and Milner B, 1957, Loss of recent memory after bilateral hippocampal lesions, Journal of Neurology, Neurosurgery and Psychiatry 20(1):11 to 21.
- S2: Milner B, 1962, Les troubles de la mémoire accompagnant des lésions hippocampiques bilatérales, in Physiologie de l'hippocampe, Centre National de la Recherche Scientifique, Paris, pages 257 to 272.
- S3: Knowlton BJ, Mangels JA and Squire LR, 1996, A neostriatal habit learning system in humans, Science 273(5280):1399 to 1402.
- S4: Squire LR, 2004, Memory systems of the brain: a brief history and current perspective, Neurobiology of Learning and Memory 82(3):171 to 177.
- S5: Cowan N, 2001, The magical number 4 in short-term memory: a reconsideration of mental storage capacity, Behavioral and Brain Sciences 24(1):87 to 114.
- S6: Galvin R et al., 2010, EFNS guidelines for diagnosis, therapy and prevention of Wernicke encephalopathy, European Journal of Neurology 17(12):1408 to 1418.

## 24. Known gaps and limitations
- The multiple-systems view is debated (processing accounts explain some dissociations without separate systems); the record follows the mainstream taxonomy (S4).
- The has-part link to Memory trace treats a trace (a changed parameter configuration) as a part of a subsystem; a storage relation would fit better.
- Relation wished: "stores / stored in" between a memory system and the information class or traces it holds (also wished by Episodic memory BCSO:0685).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
