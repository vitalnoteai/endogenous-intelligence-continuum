---
id: BCSO:0716
label: Chunking
module: M23
parent: BCSO:0014
constraints: A02, A03, A53
predicates: none
links:
  - BCSOR:026 BCSO:0684 | mediated by: chunking is the recoding step by which encoding compresses several elements into one unit
  - BCSOR:121 BCSO:0715 | modulates: chunking raises the effective capacity of working memory without changing the number of slots
  - BCSOR:025 BCSO:0704 | repeated chunking of a sequence contributes to its becoming a single procedural unit
  - BCSOR:111 BCSO:0053 | inhibits: recoding reduces the cognitive load a task imposes on the operator
  - BCSOR:099 BCSO:0513 | mitigated by: structured handover formats are a chunking countermeasure to information-transfer error
  - BCSOR:064 BCSO:0873 | maps to: recoding several elements into one higher-order unit corresponds to compression (heuristic)
  - BCSOR:002 BCSO:0682 | process of: chunking operates on and changes a coding scheme, the inventory of units the system uses
---
# BCSO:0716 Chunking

## 1. Identity
ID BCSO:0716, label Chunking, module M23 Cognition & Learning, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 3).
Definition: "A process that recodes multiple elements into a single higher-order unit, reducing working-memory load and enabling fluent sequences."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process whose product is a new unit in the system's coding scheme. Parent Process BCSO:0014 fits, though the class is specifically a learning or encoding process and could sit under BCSO:0672 Learning; the row's choice leaves it with no inherited content. [authoring judgment]

## 3. Scope and distinctions
An instance requires several elements that were handled separately, a recoding into one unit, and a demonstrable reduction in load or an increase in fluency: a clinician who holds "shock index raised, lactate raised, cool peripheries" as one pattern rather than three findings; a chess player who sees a board position as a few known configurations; a digit-span expert who recodes digit strings as running times; the nine-item SBAR handover remembered as four slots.
- Encoding BCSO:0684: forms a trace of an experience; chunking is a particular recoding step that may occur during encoding.
- Working memory BCSO:0715: the limited store whose effective capacity chunking raises; chunking is the process, not the store.
- Coding scheme BCSO:0682: the inventory of units; chunking adds a unit to it.
- Pattern recognition BCSO:0399: using an existing chunk to classify input; chunking is the forming of the unit.
- Procedural memory BCSO:0704 and Habit BCSO:0692: a chunked motor sequence run as one unit; chunking is upstream of that.
- Compression BCSO:0873 (M28): the formal counterpart, which is lossy or lossless in a declared sense; chunking is not required to be recoverable.

## 4. Necessary conditions
- Two or more elements previously handled as separate units.
- A single higher-order unit after the process, retrievable and usable as one item.
- A measurable consequence: more elements held or recalled, or faster execution, at the same capacity. Remove this and the recoding is a relabelling, not chunking.
- Pre-existing knowledge that supplies the higher-order unit; a chunk cannot be formed from elements with no learned relation (which is why random strings resist chunking).

## 5. Required attributes
- `elements[]` and the `chunk_unit` produced, `knowledge_base` the chunk draws on.
- `capacity_measure` before and after (span, recall, execution time), with time index (A02).
- `domain` and `expertise_level` of the bearer, `scale` (A53: the claim is about one agent, not a team, unless aggregation is declared).

## 6. Connections
- is_a BCSO:0014 Process (parent).
- mediated by (BCSOR:026) BCSO:0684 Encoding: chunking is a recoding step within encoding.
- modulates (BCSOR:121) BCSO:0715 Working memory: it raises effective capacity without changing slot count.
- contributes to (BCSOR:025) BCSO:0704 Procedural memory: repeated chunking of a sequence makes it one stored unit.
- inhibits (BCSOR:111) BCSO:0053 Load: it lowers the load a task imposes.
- mitigated by, read as mitigating (BCSOR:099) BCSO:0513 Error: structured formats chunk handover information and reduce transfer error.
- maps to (BCSOR:064) BCSO:0873 Compression: the formal counterpart.
- process of (BCSOR:002) BCSO:0682 Coding scheme: chunking changes the inventory of units in use.

## 7. Domain profile bindings
Not warranted: chunking is a cognitive process with no clinical terminology or laboratory code, and the structured formats that exploit it are local protocols rather than coded concepts.

## 8. Physiological exemplar
Miller's review set the span of immediate memory at about seven items and identified recoding into chunks as the way the limit is circumvented, since the limit is on chunks and not on information content [S1, high]. Later estimates of the pure capacity limit, with rehearsal and grouping controlled, are closer to three or four chunks [S2, high]. Chess masters reproduce realistic board positions far better than novices but lose the advantage with random positions, which shows the units are learned configurations and not visual capacity [S3, high]. A single participant trained for over 200 hours raised digit span from 7 to 79 digits by recoding digit groups as running times, with no change in the underlying span for letters [S4, high]. The clinical analogue is a recognized presentation pattern held as one unit rather than as a list of findings [authoring judgment].

## 9. Failure and pathophysiology
Chunks are domain-specific, so an expert's advantage does not transfer: the digit-span expert's letter span was unchanged [S4, high]. The failure mode of reasoning is premature chunking, in which findings are bound into a familiar pattern too early and the discrepant element is dropped with the individual items, which is the mechanism by which pattern recognition produces anchoring and premature closure (BCSO:0385, BCSO:0399) [authoring judgment]. Under high load, novices cannot chunk and must hold items separately, which is why load-shedding aids (checklists, written handover) matter most for the least experienced [S5, moderate].

## 10. Observables and measurement
Span tasks with and without structure; recall grouped by pauses, which reveals chunk boundaries; serial reaction-time tasks where within-chunk responses are faster than between-chunk transitions [S2, high] [S3, high]. In clinical practice the observable is indirect: omission rate and transfer error on handover with and without a structured format [S6, moderate]. A span measurement is an observation of performance, not a direct reading of capacity, since strategy contributes (A03) [authoring judgment].

## 11. Temporal behaviour
A single chunk can be formed within one encoding episode when the units are already known; the formation of new domain chunks takes extended practice, measured in hundreds of hours in the digit-span case and years for chess expertise [S3, high] [S4, high]. Once formed, chunks persist as long-term knowledge and can be retrieved for years. Within a sequence, chunk boundaries show up as inter-response pauses of tens to hundreds of milliseconds [S3, moderate].

## 12. Clinical reasoning use
Question: is this clinician holding the case as items or as patterns, and is the pattern the right one? Chunking is what makes expert practice fast and is also where the fast route goes wrong, so the class carries both the benefit (capacity extension under a fixed limit) and the hazard (an item dropped into a pattern it does not belong to) [S3, high] [authoring judgment]. Practically, it justifies structuring information in transfers and protocols so that receivers hold fewer units, which is the design logic behind structured handover [S6, moderate].

## 13. Intervention and pharmacological evidence
- Implementation of a structured handoff bundle including a mnemonic handover format across nine paediatric residency sites was followed by a 23 percent relative reduction in medical errors and a 30 percent relative reduction in preventable adverse events [Evidence: observational] [S6, moderate].
- No pharmacological intervention targets chunking; cognitive training effects are task-specific and do not transfer to general capacity, which follows directly from the domain specificity of chunks [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
Tokenization merges, macro-actions and compiled subroutines: a sequence of primitive operations is replaced by one named unit that the planner treats as a single step, which both shortens the plan and hides the internal structure from the planner [authoring judgment]. Mapping kind: functional; TM0. The mapping carries capacity extension and loss of internal visibility; it does not carry the knowledge dependence unless the macro library is itself learned, and an engineered macro can be expanded on demand where a cognitive chunk usually cannot.

## 15. Mathematical representation
With a capacity of k chunks and a chunk size of s elements, the number of elements held is n = k·s, so capacity grows in s with k fixed; k is the invariant the class does not change. The load of a task with m elements is L = ceil(m/s), and fluency is modelled as execution time T = Σ_i (t_within·(s_i − 1) + t_boundary) over chunks, with t_boundary greater than t_within, which predicts the pause structure. Chunk formation over practice is often fitted as a power law, s(P) = s_0·P^b, in practice amount P.

## 16. Parameters and ranges
- span of immediate memory in chunks (classical estimate) | k_span_Miller | about 7 plus or minus 2 | chunk | [S1, high]
- pure capacity limit with rehearsal and grouping controlled | k_span_Cowan | about 3 to 4 | chunk | [S2, high]
- digit span reached by one trained participant through recoding | n_digits_SF | 79 | digit | [S4, high]
- practice time over which that recoding skill was acquired | P_practice_SF | above 200 | h | [S4, high]
- relative reduction in medical errors after a structured handoff bundle | d_error_IPASS | about 23 | percent | [S6, moderate]

## 17. Computational realization
A `Chunk` record `{unit_id, elements[], domain, source_knowledge}` within a `CodingScheme`, plus a load calculator that counts chunks rather than elements. RT02 (working set) counts units against a declared capacity; RT05 refuses a capacity claim stated in elements without the chunk size; RT08 (presentation) groups fields into declared chunks for handover and refuses an unstructured transfer where a structured format is required; RT11 logs chunk boundaries so a dropped element can be traced to the chunk it was folded into. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Chunking bears on P024-free territory in the frozen set but touches P006 EvidenceSufficient indirectly: a clinician holding a case as one familiar pattern may judge evidence sufficient on fewer items than the profile requires, so evidence sufficiency must be evaluated on declared items rather than on felt fluency. It also bears on P008 ObligationsResolved, since structured formats are how obligations survive a handover without being folded into a pattern and lost.

## 19. Executable check
`validate_chunk(c, scheme)` requires at least two elements, a resulting unit present in the coding scheme, and a declared domain. It refuses a chunk of one element, refuses a chunk whose elements are not members of the declared scheme, refuses a capacity claim that counts elements while asserting a chunk limit, and returns UNKNOWN when no before-and-after load measure is supplied.

## 20. Falsifier
If recall or span in chunks were found to grow with the number of elements per chunk, the fixed-capacity claim on which the class rests would be wrong. Concretely, if the trained digit-span participant's letter span had also risen with his digit span, chunks would not be domain-specific and the class would have to be rewritten as a general capacity change.

## 21. Competency questions
- How many units, not how many facts, does this task ask the operator to hold?
- Does this clinician's speed come from a learned pattern, and does the current case fit it?
- Which structuring of this handover reduces the number of units the receiver must hold?

## 22. Axiom bindings
- A02 State-time binding: load and span measures are indexed to the time and task in which they were taken.
- A03 Observation-state separation: a span score is an observation of performance under a strategy, not a direct measure of capacity.
- A53 Scale binding: the claim is about an individual agent; team-level load requires a declared aggregation.

## 23. Source register
- S1: Miller GA, 1956, The magical number seven, plus or minus two: some limits on our capacity for processing information, Psychological Review 63(2):81 to 97.
- S2: Cowan N, 2001, The magical number 4 in short-term memory: a reconsideration of mental storage capacity, Behavioral and Brain Sciences 24(1):87 to 114.
- S3: Chase WG and Simon HA, 1973, Perception in chess, Cognitive Psychology 4(1):55 to 81.
- S4: Ericsson KA, Chase WG and Faloon S, 1980, Acquisition of a memory skill, Science 208(4448):1181 to 1182.
- S5: Sweller J, 1988, Cognitive load during problem solving: effects on learning, Cognitive Science 12(2):257 to 285.
- S6: Starmer AJ et al., 2014, Changes in medical errors after implementation of a resident handoff program, New England Journal of Medicine 371(19):1803 to 1812.

## 24. Known gaps and limitations
The parent is BCSO:0014 Process, the most general process class available, although chunking is a learning and encoding process; BCSO:0672 Learning or BCSO:0684 Encoding would give it inherited content, and the row's choice is why this record has to reconstruct the relation to encoding as a link. The definition asserts two consequences (reduced working-memory load and fluent sequences) that come from two partly separate literatures, verbal span and motor sequence production; an instance usually shows one of them, so this record requires only a measurable load or fluency consequence. Release finding on relations: BCSOR:099 mitigated by had to be used in the direction "chunking mitigates error", which is the reverse of its label reading, so the note states the reading; a one-way "mitigates" would avoid this. There is also no relation for "produces a unit in", so the tie to Coding scheme BCSO:0682 rides on BCSOR:002 process of, which is loose. Wanted link, none available: the hazard side of chunking (an element folded into the wrong pattern) belongs with BCSO:0385 Cognitive bias and BCSO:0399 Pattern recognition, but the honest relation would be "predisposes to", which the release does not have; BCSOR:098 has hazard would overstate it, since the hazard is of the misuse and not of the process.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
