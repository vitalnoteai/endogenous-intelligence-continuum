---
id: BCSO:0684
label: Encoding
module: M23
parent: BCSO:0014
constraints: A02, A03
predicates: none
links:
  - BCSOR:044 BCSO:0683 | precedes: encoding forms the trace that consolidation then stabilizes
  - BCSOR:002 BCSO:0697 | process of: encoding is the entry process of a memory system
  - BCSOR:024 BCSO:0673 | encoding produces the initial memory trace (causal claim within the standard memory-lifecycle model)
  - BCSOR:018 BCSO:0682 | constrained by: what can be encoded and how is fixed by the substrate's coding scheme
  - BCSOR:027 BCSO:0668 | moderated by: divided or withdrawn attention reduces encoding, shown by poorer later memory
  - BCSOR:111 BCSO:0555 | inhibited by: GABA-A positive allosteric modulators such as midazolam impair encoding of new information (anterograde amnesia)
---
# BCSO:0684 Encoding

## 1. Identity
ID BCSO:0684, label Encoding, module M23 Cognition & Learning, parent BCSO:0014 Process. Tier 2, RC-3.0 draft addition.
Definition: "A process that transforms an input or experience into a representation, including initial acquisition of information into a memory system."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process with an input (stimulus or experience) and an output (a representation, and when stored, an initial memory trace). Parent Process fits. The definition covers both perceptual encoding (input to representation) and memory encoding (acquisition into a store); the record treats both. [authoring judgment]

## 3. Scope and distinctions
An instance needs an input, a system that transforms it, and a resulting representation that can be shown to exist (by later use, retrieval or decoding). A trauma team leader hearing a handover and forming a representation of "pelvic fracture, systolic 90, two units given" is one; a language model tokenizing and embedding a clinical note is another.
- Consolidation BCSO:0683: stabilizes a trace already encoded. Test: is the experience present during the process? Encoding needs it; consolidation does not.
- Retrieval BCSO:0707: reactivates a stored trace; encoding creates it. Encoding failure and retrieval failure are distinct amnesia mechanisms.
- Measurement act BCSO:0237: produces a measurement record (an external artifact); encoding produces an internal representation.
- Coding scheme BCSO:0682: the format; encoding is the process that follows it.
- Learning BCSO:0672: the whole change; encoding is its first phase.

## 4. Necessary conditions
- An input or experience. A representation generated without input (imagery, replay) is not encoding of that input.
- A transformation into a representation in the system. Passing input through unchanged to an external log is recording, not encoding.
- Evidence of the representation (later retrieval, decoding or use). An encoding claim with no downstream evidence cannot be distinguished from no encoding.

## 5. Required attributes
- `input_ref` and `time` (A02); `system_ref` and target `memory_system` if storage is claimed.
- `coding_scheme_ref`, `attention_state`, `depth_or_task` (how the input was processed).
- `evidence_of_representation` (retrieval test, decoding, subsequent-memory effect), `confounders` (sedation, intoxication).

## 6. Connections
- is_a BCSO:0014 Process.
- precedes (BCSOR:044) BCSO:0683 Consolidation: lifecycle order.
- process of (BCSOR:002) BCSO:0697 Memory system: the entry process.
- causes (BCSOR:024) BCSO:0673 Memory trace: the initial trace.
- constrained by (BCSOR:018) BCSO:0682 Coding scheme: the format.
- moderated by (BCSOR:027) BCSO:0668 Attention: divided attention reduces encoding.
- inhibited by (BCSOR:111) BCSO:0555 Positive allosteric modulator: benzodiazepine-induced anterograde amnesia.

## 7. Domain profile bindings
Not warranted: encoding is a domain-neutral cognitive and computational process with no clinical terminology or laboratory code.

## 8. Physiological exemplar
Deeper, meaning-based processing at study produces better later memory than shallow, perceptual processing (levels of processing) [S1, high]. Retrieval succeeds best when cues at test match how the item was encoded (encoding specificity) [S2, high]; divers who learned words underwater recalled them better underwater than on land [S3, high]. Brain activity in left prefrontal and medial temporal regions during study predicts which words will later be remembered (subsequent memory effect) [S4, high]. Clinical exemplar: verbal discharge instructions given while a patient is sedated with midazolam are poorly retained because encoding is impaired [S5, high] [S6, high].

## 9. Failure and pathophysiology
Encoding failure: benzodiazepine-induced anterograde amnesia [S6, high]; alcohol blackouts; divided attention at study, which reduces later memory more than divided attention at retrieval [S7, high]; medial temporal injury (H.M.), where new declarative information is not encoded into lasting storage. Reasoning failure: attributing a patient's not remembering to forgetting or non-adherence when the information was never encoded (sedation, pain, delirium during the explanation). [authoring judgment]

## 10. Observables and measurement
Later retrieval (free recall, recognition) after controlled study conditions; subsequent memory effects in functional imaging [S4, high]; decoding of stimulus identity from activity during presentation. In models: probing the embedding for the input's attributes. Encoding is inferred, not observed directly, so a failure at test does not localize to encoding without controls for retrieval. [authoring judgment]

## 11. Temporal behaviour
Perceptual encoding takes tens to hundreds of milliseconds; memory encoding occurs during the experience (seconds), after which consolidation begins (BCSO:0683). Drug-induced encoding impairment lasts as long as effective drug exposure, with recovery as concentrations fall [S6, high].

## 12. Clinical reasoning use
Question: was the information ever taken in? It separates "never encoded" (sedation, inattention, delirium, information overload in a resuscitation) from "encoded then lost" and "stored but not retrieved", which need different remedies (repeat when alert, written instructions, teach-back versus cues). Ignoring it blames patients or staff for forgetting information that was delivered when it could not be encoded. [S6, high] [S7, high]

## 13. Intervention and pharmacological evidence
- Midazolam is labelled for preoperative sedation and anterograde amnesia, a deliberate use of encoding impairment [Evidence: mechanistic] [S5, high].
- In a review of controlled human studies, benzodiazepines impaired acquisition of new information while sparing retrieval of information learned before dosing [Evidence: RCT] [S6, high].

## 14. Non-biological realization
Tokenization and a forward pass into embeddings; writing an observation into an episodic store or retrieval index. Mapping kind: functional (input transformed into a representation the system later uses); TM0. An artificial encoder, like a biological one, can only encode what its coding scheme and input window permit. [authoring judgment]

## 15. Mathematical representation
Encoding map r = E_θ(x, c, a) from input x, context c and attentional state a to representation r. Storage with strength s_0 = g(depth, a) at time t_0. Encoding specificity: P(retrieve given cue q) increases with similarity sim(q, (r, c)) [S2, high]. Subsequent memory analysis: P(remembered given activity during encoding) estimated by logistic regression on encoding-time features [S4, high]. [authoring judgment]

## 16. Parameters and ranges
- initial encoding strength as a function of processing depth and attention | s_0 | model-specific | dimensionless | [authoring judgment]
- interval during which subsequent memory is tested in encoding studies | Δt_test | minutes to days | time | [S4, moderate]

## 17. Computational realization
An `EncodingEvent`: input, time, encoder version, coding scheme, attention or load state, resulting representation reference. RT06 (event-sourced state store) logs encoding events with encoder version so that a representation can be traced to its source (A02, A35 by practice). RT05 (semantic validator) refuses to treat a representation as derived from an input when the encoder version is unknown. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: handoff predicates depend on the receiver encoding transferred state; A24 handoff sufficiency is a check on what was sent, not on what was encoded.

## 19. Executable check
Given an instance, verify input, time, system and evidence of representation. It refuses an encoding claim with no downstream evidence, refuses to classify a recall failure as encoding failure when retrieval was not tested with cues or recognition, and returns UNKNOWN when sedation or attention state during the input was not recorded.

## 20. Falsifier
If activity during study did not differ between later remembered and later forgotten items across well-powered studies, the subsequent-memory evidence for encoding as a separable stage would be wrong; if benzodiazepines impaired retrieval of material learned before dosing as much as acquisition of new material, the link to anterograde encoding failure would be wrong.

## 21. Competency questions
- Was the information presented when the receiver could encode it (alert, attending, not sedated)?
- Is a memory failure due to encoding, storage or retrieval?
- Which encoder version produced this representation?

## 22. Axiom bindings
- A02 State-time binding: encoding events and the receiver's state at that time are time-indexed.
- A03 Observation-state separation: a later test result is evidence about encoding, not the encoding itself.

## 23. Source register
- S1: Craik FIM and Lockhart RS, 1972, Levels of processing: a framework for memory research, Journal of Verbal Learning and Verbal Behavior 11(6):671 to 684.
- S2: Tulving E and Thomson DM, 1973, Encoding specificity and retrieval processes in episodic memory, Psychological Review 80(5):352 to 373.
- S3: Godden DR and Baddeley AD, 1975, Context-dependent memory in two natural environments: on land and underwater, British Journal of Psychology 66(3):325 to 331.
- S4: Wagner AD et al., 1998, Building memories: remembering and forgetting of verbal experiences as predicted by brain activity, Science 281(5380):1188 to 1191.
- S5: Midazolam injection, US prescribing information (FDA label, DailyMed), indications and clinical pharmacology sections on sedation and anterograde amnesia; version to confirm.
- S6: Ghoneim MM and Mewaldt SP, 1990, Benzodiazepines and human memory: a review, Anesthesiology 72(5):926 to 938.
- S7: Craik FIM, Govoni R, Naveh-Benjamin M and Anderson ND, 1996, The effects of divided attention on encoding and retrieval processes in human memory, Journal of Experimental Psychology: General 125(2):159 to 180.

## 24. Known gaps and limitations
- Release finding: the definition joins two senses, transformation of input into any representation (perceptual encoding) and acquisition into a memory system; the parent Process fits both, but subclasses may be needed for profiles that treat perception and memory separately.
- The BCSOR:024 causes link to Memory trace asserts causation within the standard lifecycle model; a "produces / produced by" relation without causal burden would be cleaner (also wished by the Learning record).
- Wanted link (Tier 3): BCSOR:026 BCSO:0716 Chunking (a mechanism of efficient encoding), Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
