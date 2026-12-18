---
id: BCSO:0718
label: Pattern completion
module: M23
parent: BCSO:0014
constraints: A02, A03, A12
predicates: none
links:
  - BCSOR:026 BCSO:0707 | mediated by: retrieval from a partial cue is accomplished by pattern completion
  - BCSOR:003 BCSO:0673 | pattern completion participates in the reactivation of a stored memory trace
  - BCSOR:111 BCSO:0719 | inhibited by: separation of similar inputs at encoding limits how readily a cue completes to the wrong stored pattern
  - BCSOR:024 BCSO:0104 | over-completion from a weak cue causes uncertainty to be understated, because the recovered detail feels as complete as a recollected one
  - BCSOR:064 BCSO:0500 | maps to: completion to a stored pattern corresponds to convergence into an attractor of the network's dynamics
  - BCSOR:025 BCSO:0385 | contributes to: completion of a partial clinical picture into a familiar pattern contributes to anchoring and premature closure
---
# BCSO:0718 Pattern completion

## 1. Identity
ID BCSO:0718, label Pattern completion, module M23 Cognition & Learning, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 3).
Definition: "A process that retrieves a complete stored representation from a partial or degraded cue."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, computational in character, whose input is a partial cue and whose output is a stored representation. Parent Process BCSO:0014 fits as the general category; the class would inherit more under Retrieval BCSO:0707. [authoring judgment]

## 3. Scope and distinctions
An instance requires a stored representation, a cue that contains only part of it or a degraded version, and recovery of elements that were not in the cue: recognizing a song from two bars; recalling a whole consultation from one remark; a clinician recovering a syndrome from two of its features; CA3 output reconstructing a full place-cell ensemble from partial sensory input.
- Retrieval BCSO:0707: the general act of accessing a stored trace, including retrieval from a complete cue; pattern completion is the sub-case that fills in what is missing.
- Pattern separation BCSO:0719: the opposing computation, performed at encoding, which makes similar inputs less overlapping; the two trade off against each other.
- Generalization BCSO:0670: extending a learned response to new inputs; completion returns a specific stored pattern, generalization does not claim to.
- Predictive coding BCSO:0703: generating expectations about incoming input; completion recovers a stored item rather than predicting the next one.
- Confabulation is a clinical manifestation of over-completion, not the class.

## 4. Necessary conditions
- A stored representation, formed earlier. Completion cannot return what was never encoded, so output with no prior trace is construction, not completion.
- A cue that is a proper part of, or a degraded version of, the stored pattern.
- Recovery of elements absent from the cue. Remove this and the process is recognition or matching, not completion.
- A declared time of encoding and of retrieval (A02).

## 5. Required attributes
- `cue` with its content and degradation level, `stored_pattern_ref`, `recovered_elements[]`.
- `completion_confidence` or a marker of which elements came from the cue and which were recovered (A12).
- `encoding_time` and `retrieval_time` (A02), `verification_status` of the recovered elements.

## 6. Connections
- is_a BCSO:0014 Process (parent).
- mediated by, read as mediating (BCSOR:026) BCSO:0707 Retrieval: retrieval from a partial cue is accomplished by this process.
- participates in (BCSOR:003) BCSO:0673 Memory trace: completion acts on and reactivates a stored trace.
- inhibited by (BCSOR:111) BCSO:0719 Pattern separation: separation at encoding limits completion to the wrong pattern.
- causes (BCSOR:024) BCSO:0104 Uncertainty: over-completion understates uncertainty, because recovered detail feels like recollected detail.
- maps to (BCSOR:064) BCSO:0500 Attractor: completion is convergence into an attractor.
- contributes to (BCSOR:025) BCSO:0385 Cognitive bias: completing a partial picture into a familiar one feeds anchoring and premature closure.

## 7. Domain profile bindings
Not warranted: pattern completion is a computational process of memory, and clinical terminologies code only its failures (confabulation, false memory) rather than the process itself.

## 8. Physiological exemplar
Marr's theory of archicortex proposed that a recurrent collateral network could reconstruct a stored pattern from a fragment, and Hopfield formalized the same idea as convergence of a recurrent network to a stored attractor state [S1, high] [S2, high]. In the hippocampus, the CA3 region has the dense recurrent collateral connectivity the theory requires, and mice with CA3-restricted deletion of the NMDA receptor subunit NR1 show normal learning but impaired recall when only partial cues are available, which is the predicted selective deficit [S3, high]. Place-cell ensembles in CA3 retain a stored representation when a subset of environmental cues is removed, while CA1 and dentate representations follow the changed input more closely [S4, high]. The clinical analogue: a clinician given "chest pain and sweating" recovers the full picture of an acute coronary syndrome, including features that were never reported [authoring judgment].

## 9. Failure and pathophysiology
Two failures: completion to the wrong pattern and completion that is mistaken for perception. The first is false recognition, shown in the laboratory by the high rate of false recall of a non-presented word strongly associated with a studied list [S5, high]. The second is confabulation after frontal and medial temporal damage, where recovered content is reported with full confidence. In clinical reasoning, over-completion is the mechanism of premature closure: a few findings complete to a familiar diagnosis, after which discrepant data are assimilated rather than counted against it [S6, moderate]. Leading questions in history taking supply cue elements and so bias which pattern completes [S5, moderate].

## 10. Observables and measurement
Cued recall and recognition with systematically degraded cues; the slope of recall accuracy against cue completeness; false recognition rates for lures; and in the mnemonic similarity task, the separation of correct recognition from completion to a similar item [S5, high] [S7, moderate]. Source monitoring tasks distinguish recovered from presented elements [S5, moderate]. A confident report is not evidence that the content was stored, which is this class's most important measurement claim (A03) [authoring judgment].

## 11. Temporal behaviour
Completion is fast: recognition and cued recall unfold within hundreds of milliseconds to a few seconds, and hippocampal attractor dynamics settle within tens to hundreds of milliseconds [S2, moderate] [S4, moderate]. Its propensity changes over much longer periods: as a trace loses detail with time, a cue completes more readily to a gist or to a similar pattern, which is why false recognition increases with delay [S5, high].

## 12. Clinical reasoning use
Question: which parts of this account were actually reported, and which were supplied by the pattern? The error from ignoring the class is treating a completed history as an observed one, and the countermeasure is procedural rather than pharmacological: open questions before closed ones, recording what was asked as well as what was answered, and an explicit diagnostic time-out that re-reads the primary data [S6, moderate] [authoring judgment]. In the haemorrhage exemplar it matters at handover: a receiving team given three findings completes to a mechanism and then stops looking, which is how an occult source is missed.

## 13. Intervention and pharmacological evidence
Not warranted: no pharmacological or procedural intervention targets pattern completion itself, and the interventions that address its failures act on documentation and questioning practice, which this record treats under clinical reasoning use rather than as therapy.

## 14. Non-biological realization
Content-addressable memory: a Hopfield network or a vector store that returns the nearest stored item for a partial key, and masked reconstruction in a trained model that fills missing fields from the training distribution; in both, the returned item can be the wrong stored item and the interface does not distinguish retrieved from reconstructed fields [authoring judgment]. Mapping kind: mechanism-preserving for the Hopfield case, since the attractor dynamics are the same formal object; functional elsewhere. TM0. The mapping carries completion from partial keys and the wrong-attractor failure; an engineered store can mark which fields were supplied, which the cognitive process cannot.

## 15. Mathematical representation
In an attractor network with stored patterns ξ^μ and weights w_ij = (1/N)·Σ_μ ξ_i^μ·ξ_j^μ, the state updates as s_i ← sign(Σ_j w_ij·s_j) and converges to the stored pattern whose basin contains the cue; the energy E = −(1/2)·Σ_ij w_ij·s_i·s_j decreases monotonically. Completion succeeds when the cue overlap m^μ = (1/N)·Σ_i ξ_i^μ·s_i(0) with the intended pattern exceeds the basin threshold and exceeds the overlap with every competing pattern. Capacity is bounded: for the standard Hopfield network, the number of retrievable random patterns is about 0.14·N, above which spurious attractors dominate; this bound is the formal statement of interference.

## 16. Parameters and ranges
- cue overlap required for completion to the intended pattern | m_crit | greater than the overlap with every competing stored pattern | dimensionless | [S2, high]
- pattern capacity of a standard Hopfield network of N units | p_max | about 0.14·N | pattern | [S2, high]
- settling time of hippocampal attractor dynamics | t_settle | tens to hundreds of milliseconds | ms | [S4, moderate]
- false recall rate for a strongly associated non-presented word in list learning | p_false_DRM | high, comparable to recall of presented list items | dimensionless | [S5, high]

## 17. Computational realization
A `Completion` record `{cue, returned_pattern, recovered_elements[], provenance_per_element, competing_candidates[], confidence}` returned by any store that answers partial keys. RT03 resolves the returned pattern; RT05 refuses to treat a recovered element as an observation and requires element-level provenance (A13); RT09 (evidence) keeps competing candidates rather than only the winner, so a differential survives (A11); RT11 flags a completion whose cue overlap is below a declared threshold. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Pattern completion is the mechanism this release's provenance predicates exist to guard against: it bears on P006 EvidenceSufficient, since completed detail can make an evidence set look sufficient when the cue was thin, and on P013 ReplayValid, since a replay must distinguish what was recorded from what a reader's completion supplied.

## 19. Executable check
`validate_completion(c)` requires a cue, a returned stored pattern, and element-level provenance marking which elements came from the cue. It refuses a returned pattern with no prior encoding record (that is construction, not completion), refuses a result whose elements lack provenance, refuses to promote a recovered element to an observation record, and returns UNKNOWN when a competing candidate has an overlap within a declared margin of the winner.

## 20. Falsifier
If recall accuracy from a partial cue did not fall as the cue was degraded, and no recovered element was ever wrong, the process would not be completing from a stored pattern but reading a complete record. For the hippocampal exemplar, if CA3-restricted NMDA receptor deletion had impaired full-cue recall as much as partial-cue recall, the deficit would not be specific to completion and the localization claim would be wrong.

## 21. Competency questions
- Which elements of this account came from the cue and which were recovered?
- Could this cue complete to a different stored pattern, and what would distinguish them?
- Does the confidence attached to this recollection reflect the completeness of the cue?

## 22. Axiom bindings
- A02 State-time binding: encoding and retrieval times are part of the claim, since completion propensity changes with delay.
- A03 Observation-state separation: a recovered element is not an observation, however confidently reported.
- A12 Uncertainty explicitness: completion must declare which elements are recovered and which competing patterns were close.

## 23. Source register
- S1: Marr D, 1971, Simple memory: a theory for archicortex, Philosophical Transactions of the Royal Society of London B 262(841):23 to 81.
- S2: Hopfield JJ, 1982, Neural networks and physical systems with emergent collective computational abilities, Proceedings of the National Academy of Sciences 79(8):2554 to 2558.
- S3: Nakazawa K et al., 2002, Requirement for hippocampal CA3 NMDA receptors in associative memory recall, Science 297(5579):211 to 218.
- S4: Leutgeb JK, Leutgeb S, Moser MB and Moser EI, 2007, Pattern separation in the dentate gyrus and CA3 of the hippocampus, Science 315(5814):961 to 966.
- S5: Roediger HL and McDermott KB, 1995, Creating false memories: remembering words not presented in lists, Journal of Experimental Psychology: Learning, Memory, and Cognition 21(4):803 to 814.
- S6: Graber ML, Franklin N and Gordon R, 2005, Diagnostic error in internal medicine, Archives of Internal Medicine 165(13):1493 to 1499.
- S7: Yassa MA and Stark CE, 2011, Pattern separation in the hippocampus, Trends in Neurosciences 34(10):515 to 525.

## 24. Known gaps and limitations
The parent is BCSO:0014 Process, which gives the class no inherited content; BCSO:0707 Retrieval would be the natural parent, since every instance of completion is an instance of retrieval, and the row's choice forces this record to carry the relation as a link instead. The definition says "retrieves a complete stored representation", which assumes success and leaves completion to the wrong pattern outside the class, although that failure is the clinically important case; this record treats the returned pattern as possibly wrong and says so, which the row should allow explicitly. Wanted link, no relation available: this class and BCSO:0719 Pattern separation are a complementary pair whose trade-off is the point of both, and the release has no "trades off against" or "contrasts with" relation, so the pairing is carried by BCSOR:111 inhibited by, which is true but narrower than the relationship. BCSO:0685 Episodic memory names both classes as wanted links in its field 24; the honest relation there is BCSOR:002 has process, which only the lead can add.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
