---
id: BCSO:0685
label: Episodic memory
module: M23
parent: BCSO:0697
constraints: A02, A03, A13
predicates: none
links:
  - BCSOR:002 BCSO:0684 | has process: episodic encoding binds an event with its time, place and context in a single trace
  - BCSOR:002 BCSO:0707 | has process: episodic retrieval reinstates the event and its context from a partial cue
  - BCSOR:002 BCSO:0683 | has process: episodic traces undergo consolidation over hours to years
  - BCSOR:111 BCSO:0348 | inhibited by: neurodegeneration of the medial temporal lobe (Alzheimer disease) impairs episodic memory early
  - BCSOR:097 BCSO:0710 | episodic memory is coupled to semantic memory: repeated episodes contribute to general knowledge and semantic knowledge structures new episodes
  - BCSOR:064 BCSO:0182 | maps to: an ordered, time-stamped audit trail or event log is the artifact counterpart of an episodic store (heuristic)
---
# BCSO:0685 Episodic memory

## 1. Identity
ID BCSO:0685, label Episodic memory, module M23 Cognition & Learning, parent BCSO:0697 Memory system. Tier 2, RC-3.0 draft addition.
Definition: "A declarative memory system storing specific experienced events bound with their spatiotemporal and contextual details."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A subsystem (memory system) defined by what it stores (specific experienced events with when, where and context) and its characteristic processes. Parent Memory system fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the subsystem in a person (hippocampus and connected medial temporal, prefrontal and parietal regions) or an artificial agent that stores particular events with their context and supports their recall. Remembering "the patient in bay 3 last night whose pressure fell after the second unit" is a use of it; knowing that haemorrhage causes tachycardia is not.
- Semantic memory BCSO:0710: general, context-free knowledge. Test: does the content include when and where it was acquired or happened? Episodic does.
- Procedural memory BCSO:0704: skills expressed in performance, not declared.
- Working memory BCSO:0715: active maintenance over seconds; episodic memory stores beyond the current task.
- Memory trace BCSO:0673: a stored item; episodic memory is the system that holds such traces for events.
- Audit trail BCSO:0182: an external record of events; episodic memory is internal, reconstructive and fallible (A03, A13).

## 4. Necessary conditions
- Storage of specific events, not only general facts.
- Binding of the event to spatiotemporal and contextual details. Item memory without context is not episodic.
- Declarative access: the event can be recalled or recognized and reported. Only behavioural priming does not count.

## 5. Required attributes
- `bearer_ref` and `structures` (hippocampus, entorhinal cortex, or artificial store).
- `encoding_process`, `retrieval_process`, `retention_profile`, `capacity` if known.
- `test_procedure` and `time` for any assessment (A02); `confounders` (attention, mood, sedation).

## 6. Connections
- is_a BCSO:0697 Memory system.
- has process (BCSOR:002) BCSO:0684 Encoding: binding event and context.
- has process (BCSOR:002) BCSO:0707 Retrieval: cued reinstatement.
- has process (BCSOR:002) BCSO:0683 Consolidation: stabilization over time.
- inhibited by (BCSOR:111) BCSO:0348 Degeneration: Alzheimer disease.
- coupled to (BCSOR:097) BCSO:0710 Semantic memory: episodes feed knowledge and knowledge shapes encoding.
- maps to (BCSOR:064) BCSO:0182 Audit trail: artifact counterpart.

## 7. Domain profile bindings
Not warranted: episodic memory is a cognitive system; terminologies code its disorders (amnesia, dementia) and test scores, which belong to condition and assessment classes.

## 8. Physiological exemplar
Tulving distinguished episodic memory, for personally experienced events located in time and place, from semantic memory for general knowledge [S1, high] [S2, high]. Bilateral medial temporal resection in patient H.M. produced a severe and lasting loss of new episodic memory with preserved intellect and remote memory [S3, high]. Children with early selective hippocampal damage had severe episodic memory impairment yet acquired semantic knowledge and language in the normal range, showing a dissociation [S4, high]. Clinical exemplar: a patient after a pelvic fracture and transfusion who cannot later recall the events of the resuscitation (sedation, shock, analgesia) has an episodic gap for that interval, while knowing what a pelvic fracture is. [authoring judgment]

## 9. Failure and pathophysiology
Alzheimer disease: an early, progressive episodic memory impairment of the hippocampal type (poor free recall not normalized by cueing) is the core clinical criterion of research diagnostic frameworks [S5, high], consistent with early neurofibrillary pathology in entorhinal and hippocampal regions [S6, high]. Other failures: amnesic syndromes (Korsakoff, herpes encephalitis, transient global amnesia), source confusion and false memory. Reasoning failure: treating an eyewitness's or clinician's recollection as a record, when episodic retrieval is reconstructive and should carry provenance and confidence (A13). [authoring judgment]

## 10. Observables and measurement
Delayed free and cued recall of word lists or stories; the Free and Cued Selective Reminding Test separates encoding-storage failure (no benefit from cues) from retrieval failure [S5, high]; autobiographical memory interviews; hippocampal volume on MRI as a structural biomarker. In agents: retrieval accuracy of past trajectories by time and context. [authoring judgment]

## 11. Temporal behaviour
Encoding during the event; consolidation over hours to years (BCSO:0683); forgetting follows a decelerating curve (BCSO:0691). In Alzheimer disease, episodic decline progresses over years, preceding other domains [S5, high]. [authoring judgment]

## 12. Clinical reasoning use
Question: can this person store and recall recent specific events, and is a failure in encoding, storage or retrieval? It drives dementia evaluation, capacity and safety judgements (recalling medication taken, instructions), and the weight given to patients' and witnesses' histories. Ignoring it takes histories as records or misattributes amnesia from sedation or shock to dementia. [S5, high]

## 13. Intervention and pharmacological evidence
- Cholinesterase inhibitors produce small improvements in cognitive scores in mild to moderate Alzheimer disease [Evidence: RCT] [S7, high].
- Lecanemab slowed decline on the Clinical Dementia Rating-Sum of Boxes by 0.45 points over 18 months compared with placebo in early Alzheimer disease, with amyloid-related imaging abnormalities as an adverse effect [Evidence: RCT] [S8, high].

## 14. Non-biological realization
Event logs, episodic buffers in reinforcement-learning agents and retrieval of past trajectories or documents to condition a model's output (retrieval-augmented generation) [S9, moderate]. Mapping kind: functional for storage and cued retrieval of specific events; TM0. Unlike human episodic memory, an artificial log can be exact and tamper-evident, which is why records, not recollections, back governed decisions. [authoring judgment]

## 15. Mathematical representation
Store M = {(e_k, t_k, c_k)} of events e_k with time t_k and context c_k. Retrieval given cue q: k* = argmax_k sim(q, (e_k, c_k)), succeeding if sim exceeds a threshold θ_r. Retention of event k: P(recall at t) = f(t − t_k) decreasing (power or exponential). Context drift: temporal context c(t) = ρ·c(t−1) + β·input(t), which predicts recency and contiguity effects in free recall. [authoring judgment]

## 16. Parameters and ranges
- difference in CDR-SB decline, lecanemab versus placebo at 18 months | ΔCDRSB_lec | -0.45 | points | [S8, high]
- retrieval similarity threshold in a cued-retrieval store | θ_r | model-specific | dimensionless | [authoring judgment]

## 17. Computational realization
An `EpisodicStore` component: time-stamped, context-tagged events with retrieval by similarity. RT06 (event-sourced state store) is the governed counterpart and the authoritative record; RT07 (reasoning engine) may use agent episodic recall as evidence only with provenance and a confidence (A13). RT12 replays decisions from the authoritative log, not from an agent's episodic memory. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: evidence predicates that require provenance treat a recollection (human or agent) as evidence with its own reliability, distinct from an audit record.

## 19. Executable check
Given an instance, verify bearer, stored event type with context, and a recall or recognition procedure with time. It refuses an episodic memory claim based only on general knowledge (no context), refuses to accept a recollection as an authoritative record without provenance, and returns UNKNOWN when encoding and retrieval failure were not separated.

## 20. Falsifier
If selective hippocampal damage in development impaired semantic knowledge as much as episodic memory across cases, the episodic-semantic dissociation underlying this class would be wrong; if early Alzheimer disease typically spared episodic memory while other domains declined, the record's failure account would be wrong.

## 21. Competency questions
- Can this person recall specific recent events with their time and place?
- Is a recall failure due to encoding, storage or retrieval?
- Is this account a recollection (fallible) or a record (authoritative)?

## 22. Axiom bindings
- A02 State-time binding: episodic content is defined by its time index.
- A03 Observation-state separation: recall test results are observations of the system, not the system.
- A13 Provenance requirement: a recollection used as evidence must carry its source and reliability.

## 23. Source register
- S1: Tulving E, 1972, Episodic and semantic memory, in Tulving E and Donaldson W (eds), Organization of Memory, Academic Press, pages 381 to 403.
- S2: Tulving E, 2002, Episodic memory: from mind to brain, Annual Review of Psychology 53:1 to 25.
- S3: Scoville WB and Milner B, 1957, Loss of recent memory after bilateral hippocampal lesions, Journal of Neurology, Neurosurgery and Psychiatry 20(1):11 to 21.
- S4: Vargha-Khadem F et al., 1997, Differential effects of early hippocampal pathology on episodic and semantic memory, Science 277(5324):376 to 380.
- S5: Dubois B et al., 2007, Research criteria for the diagnosis of Alzheimer's disease: revising the NINCDS-ADRDA criteria, Lancet Neurology 6(8):734 to 746.
- S6: Braak H and Braak E, 1991, Neuropathological stageing of Alzheimer-related changes, Acta Neuropathologica 82(4):239 to 259.
- S7: Birks J, 2006, Cholinesterase inhibitors for Alzheimer's disease, Cochrane Database of Systematic Reviews (1):CD005593.
- S8: van Dyck CH et al., 2023, Lecanemab in early Alzheimer's disease, New England Journal of Medicine 388(1):9 to 21.
- S9: Lewis P et al., 2020, Retrieval-augmented generation for knowledge-intensive NLP tasks, Advances in Neural Information Processing Systems 33 (NeurIPS 2020).

## 24. Known gaps and limitations
- Wanted links (Tier 3): BCSOR:002 BCSO:0718 Pattern completion and BCSO:0719 Pattern separation (hippocampal processes of episodic memory), Tier 3.
- The audit-trail mapping is a loose analogy: an audit trail is designed to be complete and tamper-evident, episodic memory is selective and reconstructive.
- Relation wished: "stores / stored in" between a memory system and the traces or content type it holds.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
