---
id: BCSO:0719
label: Pattern separation
module: M23
parent: BCSO:0014
constraints: A02, A03, A53
predicates: none
links:
  - BCSOR:026 BCSO:0684 | mediated by: separation is performed during encoding, on the representation being formed
  - BCSOR:111 BCSO:0696 | inhibits: making similar inputs less overlapping reduces interference between the memories formed from them
  - BCSOR:121 BCSO:0682 | modulates: separation changes the coding scheme toward sparser, less overlapping codes
  - BCSOR:064 BCSO:0873 | maps to: expansion into a sparse, less overlapping code is the inverse of compression and corresponds to it as a coding operation (heuristic)
  - BCSOR:099 BCSO:0513 | mitigated by: deliberately separating look-alike and sound-alike drug names is an error countermeasure built on the same principle
  - BCSOR:097 BCSO:0711 | coupled to: in the dentate gyrus, separation capacity is coupled to structural plasticity, including the addition of new granule cells
---
# BCSO:0719 Pattern separation

## 1. Identity
ID BCSO:0719, label Pattern separation, module M23 Cognition & Learning, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 3).
Definition: "A process that transforms similar inputs into less overlapping representations, reducing interference between memories."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, computational in character, operating on representations at encoding. Parent Process BCSO:0014 fits as the general category; Encoding BCSO:0684 would give it inherited content. [authoring judgment]

## 3. Scope and distinctions
An instance requires two or more similar inputs and output representations whose overlap is smaller than the input overlap: dentate granule cell ensembles for two similar environments; remembering where the car was parked today rather than yesterday; distinguishing this admission's chest pain episode from the last one.
- Pattern completion BCSO:0718: the complementary computation at retrieval; completion tolerates degradation, separation resists confusion, and more of one costs the other.
- Encoding BCSO:0684: forms the trace; separation is a transformation applied while it forms.
- Interference BCSO:0696: what separation reduces; the outcome, not the process.
- Generalization BCSO:0670: the opposite goal, treating similar inputs alike; a system that separates everything cannot generalize.
- Coding scheme BCSO:0682: the resulting sparse code is a property of the scheme.
- Discrimination BCSO:0390 (M08): a diagnostic-performance property of a test, not a memory computation; the names are close and the classes are not related.

## 4. Necessary conditions
- Two or more inputs with measurable similarity.
- Output representations with lower overlap than the inputs: the decorrelation must be measurable, not assumed.
- Representational capacity sufficient for the expansion, typically a larger and sparser output layer. Remove the expansion and similar inputs cannot be kept apart.
- A declared scale (A53: neural ensemble, or behavioural discrimination) and time index (A02).

## 5. Required attributes
- `input_pair` with a similarity measure, `output_representations` with an overlap measure, both using a declared metric.
- `sparsity` of the output code, `capacity` of the representational layer.
- `encoding_time` (A02), `scale` of the claim (A53).

## 6. Connections
- is_a BCSO:0014 Process (parent).
- mediated by, read as operating within (BCSOR:026) BCSO:0684 Encoding: separation is applied as the representation is formed.
- inhibits (BCSOR:111) BCSO:0696 Interference: less overlap means less interference.
- modulates (BCSOR:121) BCSO:0682 Coding scheme: it drives the scheme toward sparse codes.
- maps to (BCSOR:064) BCSO:0873 Compression: the coding counterpart, taken in its inverse direction (expansion).
- mitigated by, read as mitigating (BCSOR:099) BCSO:0513 Error: separating look-alike names is the same principle used as a safety control.
- coupled to (BCSOR:097) BCSO:0711 Structural plasticity: dentate separation capacity is tied to the addition of new granule cells.

## 7. Domain profile bindings
Not warranted: the process has no clinical code; the safety practices built on it (tall man lettering, name differentiation) are published lists rather than terminology concepts.

## 8. Physiological exemplar
Dentate granule cells form sparse, strongly decorrelated representations: when an environment is changed slightly, dentate ensembles change markedly while CA3 ensembles hold their stored pattern, so the two regions perform the complementary computations the theory predicts [S1, high]. The anatomy supports it: the entorhinal input is expanded onto a far larger number of granule cells which fire sparsely, which is the structural basis of the decorrelation [S2, high]. Adult-born granule cells contribute to behavioural discrimination between similar contexts, and reducing or enhancing neurogenesis changes that discrimination without changing learning in general [S3, moderate]. In clinical practice the demand is constant: a patient's current presentation must be stored distinguishably from a highly similar previous one, or notes from the two admissions blend [authoring judgment].

## 9. Failure and pathophysiology
Insufficient separation produces interference, which presents as confusion of similar episodes rather than as amnesia: older adults and people with mild cognitive impairment show selectively impaired discrimination of similar lures on the mnemonic similarity task while recognition of repeated items is preserved [S4, moderate]. Over-separation is the mirror failure: an item stored with no overlap at all cannot be reached by a related cue and cannot support generalization, which is the formal trade-off with pattern completion [S5, high]. The system-level version of the failure is well known in medication safety: similar names and similar packaging defeat separation and produce substitution errors [S6, moderate].

## 10. Observables and measurement
The mnemonic similarity task, which measures the ability to reject lures that are similar to studied items while recognizing repeats, is the standard behavioural assay and isolates the separation-dependent component from recognition memory [S4, moderate]. In neural recording, the overlap of population vectors between two conditions, compared with input similarity, is the direct measure [S1, high]. The behavioural score is an observation of a discrimination performance with its own criterion, not a direct read-out of the neural computation (A03) [authoring judgment].

## 11. Temporal behaviour
Separation acts during encoding, within the hundreds of milliseconds in which the representation forms [S1, moderate]. Its capacity changes slowly: adult neurogenesis adds granule cells over weeks, and the discrimination advantage attributed to new cells appears on that time scale [S3, moderate]. Age-related decline in similar-lure discrimination develops over years [S4, moderate].

## 12. Clinical reasoning use
Question: is this episode being stored and documented distinguishably from the similar one before it? The error from ignoring the class is the blending of similar episodes, which shows up as copied-forward notes, a history that describes the last admission, and medication errors between similar names [S6, moderate]. The countermeasure is structural, not cognitive: differentiate the record (dates, discriminating details, distinct names and labels) so the system does the separating rather than the clinician's memory [authoring judgment]. This is the honest clinical use of the class, and it is a design claim rather than a diagnostic one.

## 13. Intervention and pharmacological evidence
- Differentiating confusable medication names with mixed-case lettering (tall man lettering) is a recommended error-reduction practice for look-alike, sound-alike drug names, based on published name-pair lists and human-factors reasoning rather than on trial evidence [Evidence: expert consensus] [S6, moderate].
- No pharmacological intervention targets pattern separation; experimental manipulation of adult neurogenesis changes discrimination in animals but has no clinical counterpart [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
Orthogonalization, hashing and sparse expansion layers: inputs are projected into a high-dimensional sparse code (random expansion followed by a k-winners-take-all step, as in locality-sensitive hashing variants) so that nearby inputs land in distinguishable codes; the engineered version exposes the similarity threshold explicitly, which the biological one does not [authoring judgment]. Mapping kind: mechanism-preserving for the expansion-plus-sparsification form, since the formal operation is the same; TM0. The trade-off against retrieval from partial keys carries across directly: a hash that separates perfectly cannot answer a near-miss query.

## 15. Mathematical representation
With input patterns x_1 and x_2 and output patterns y_1 and y_2, separation is the condition overlap(y_1, y_2) < overlap(x_1, x_2) under a declared metric, for example cosine similarity or normalized dot product. An expansion-and-threshold layer realizes it: y = Θ(W·x − θ) with W of dimension M by N for M much larger than N and θ set so that only a fraction f of units are active; the output overlap falls with f, so sparsity is the control parameter. The trade-off with completion is explicit: the basin of attraction needed for completion shrinks as output overlap falls, so a system cannot maximize both, which is the formal content of the complementary-systems account.

## 16. Parameters and ranges
- direction of the required overlap change | d_overlap | output overlap below input overlap | dimensionless | [S1, high]
- sparsity of dentate granule cell activity (fraction active) | f_DG | low, a small percentage of cells per environment | dimensionless | [S2, moderate]
- time scale over which adult-born granule cells mature and contribute | t_neurogenesis | about 4 to 8 | week | [S3, moderate]
- behavioural assay sensitive to separation | assay_MST | lure discrimination index from the mnemonic similarity task | dimensionless | [S4, moderate]

## 17. Computational realization
A `SeparationStep` object `{input_refs[], similarity_metric, output_refs[], output_overlap, sparsity}` applied at encoding, plus a record-level counterpart: identifier and label differentiation in the data model. RT03 refuses to merge two records whose declared similarity is high but whose identifiers differ; RT05 refuses an encoding claim where output overlap is not below input overlap under the declared metric, and refuses a copy-forward of a previous episode's content into a new episode without a differentiating field; RT08 renders confusable labels differentiated. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. The class bears on P013 ReplayValid and P014 VersionClosed in a practical way: a replay can only be reconstructed if similar episodes were stored distinguishably, so separation at the data level is a precondition of audit reconstructability (A26). It also bears on P006 EvidenceSufficient, since evidence attached to the wrong one of two similar episodes is not evidence about this one.

## 19. Executable check
`validate_separation(s)` requires two or more inputs with a declared similarity metric and output representations with a measured overlap. It refuses an instance where output overlap is not lower than input overlap, refuses a claim stated without a similarity metric, refuses a separation claim made from a single input, and returns UNKNOWN when the representational capacity needed for the expansion is not declared.

## 20. Falsifier
If dentate ensembles for two similar environments overlapped as much as, or more than, their entorhinal inputs, the anatomical exemplar would be wrong. Behaviourally, if lure discrimination and repeat recognition declined together in every population tested, the class would not name a separable computation and the mnemonic similarity task would not isolate it.

## 21. Competency questions
- Are these two similar episodes stored, and documented, distinguishably?
- Does this system's coding allow a near-miss query to succeed, and should it?
- Is a confusion error here a failure of separation or of retrieval?

## 22. Axiom bindings
- A02 State-time binding: separation is asserted at the time of encoding, and capacity changes over time.
- A03 Observation-state separation: a discrimination score is an observation under a response criterion, not the computation itself.
- A53 Scale binding: neural-ensemble decorrelation and behavioural discrimination are different scales, and inference between them is declared.

## 23. Source register
- S1: Leutgeb JK, Leutgeb S, Moser MB and Moser EI, 2007, Pattern separation in the dentate gyrus and CA3 of the hippocampus, Science 315(5814):961 to 966.
- S2: Yassa MA and Stark CE, 2011, Pattern separation in the hippocampus, Trends in Neurosciences 34(10):515 to 525.
- S3: Sahay A et al., 2011, Increasing adult hippocampal neurogenesis is sufficient to improve pattern separation, Nature 472(7344):466 to 470.
- S4: Stark SM, Yassa MA, Lacy JW and Stark CE, 2013, A task to assess behavioral pattern separation (BPS) in humans: data from healthy aging and mild cognitive impairment, Neuropsychologia 51(12):2442 to 2449.
- S5: McClelland JL, McNaughton BL and O'Reilly RC, 1995, Why there are complementary learning systems in the hippocampus and neocortex, Psychological Review 102(3):419 to 457.
- S6: Institute for Safe Medication Practices, list of confused drug names and the tall man lettering recommendation, https://www.ismp.org (current version to confirm).

## 24. Known gaps and limitations
The parent is BCSO:0014 Process, which gives no inherited content; Encoding BCSO:0684 would be the natural parent, since separation is a transformation applied at encoding, and that relation has to be carried as a link here instead. The definition names the purpose ("reducing interference") inside the class, which makes the class partly teleological: an instance that decorrelates without reducing interference still satisfies the operational test used in this record, and the row should separate the operation from its benefit. The term also collides in casual use with BCSO:0390 Discrimination in M08, which is a diagnostic-accuracy property; nothing in the release warns a reader off that. Release finding on relations: BCSOR:064 maps to is used in the inverse direction to reach Compression BCSO:0873, since separation is expansion rather than compression, and a relation "inverse of" would say that honestly. Wanted link, no relation available: the trade-off with BCSO:0718 Pattern completion is the central fact about both classes and is carried only by that record's BCSOR:111 link; a "trades off against" relation is wanted in both. BCSO:0685 Episodic memory names this class in its field 24 as a wanted BCSOR:002 has process link, which only the lead can add.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
