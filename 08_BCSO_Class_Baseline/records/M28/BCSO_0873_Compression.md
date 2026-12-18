---
id: BCSO:0873
label: Compression
module: M28
parent: BCSO:0014
constraints: A13, A31, A33, A34
predicates: none
links:
  - BCSOR:018 BCSO:0863 | lossless compression is bounded by the entropy of the source: no uniquely decodable code averages fewer than H(X) bits per symbol
  - BCSOR:025 BCSO:0214 | lossy compression (a summary, a coded diagnosis, a down-sampled signal) contributes to translation loss when the discarded content mattered to the target use
  - BCSOR:114 BCSO:0703 | realized by: predictive coding transmits prediction errors rather than raw input, a redundancy-reducing compression of predictable signal
  - BCSOR:114 BCSO:0716 | realized by: chunking recodes many items into fewer familiar units, compressing what working memory must hold
  - BCSOR:003 BCSO:0178 | compression of patient state into a structured summary participates in every clinical handoff
  - BCSOR:066 BCSO:0213 | has boundary condition: compression gains depend on a model of the source; lossless coding cannot beat the entropy rate and lossy coding is bounded by the rate-distortion function for a declared distortion measure
---
# BCSO:0873 Compression

## 1. Identity
ID BCSO:0873, label Compression, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0014 Process, tier 3.
Release definition (RC-3.0 draft): "A transformation that represents information with fewer symbols by exploiting statistical redundancy, losslessly or with bounded distortion."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process that takes a representation and yields a shorter one from which the original can be recovered exactly (lossless) or within a declared distortion (lossy). Parent Process fits; the code, model and output are information artifacts that the process uses and produces. [authoring judgment]

## 3. Scope and distinctions
An instance names the source and its model, the code or method, lossless or lossy, the distortion measure and bound if lossy, and the achieved rate (bits per symbol or compression ratio). Huffman or arithmetic coding of a text, JPEG coding of a radiograph, ECG data compression, the retina's centre-surround recoding of images, and a discharge summary of a three-week admission are instances; the last is lossy with an undeclared distortion measure, which is the usual clinical problem.
Confusable classes:
- Translation loss BCSO:0214: a quality of the result (what was not preserved); compression is one process that can cause it.
- Encoding BCSO:0684 and Coding scheme BCSO:0682: mapping information into a representation; compression is encoding that exploits redundancy to shorten it.
- Error correction BCSO:0864: adds redundancy to protect against noise; compression removes redundancy. They are complementary and usually applied in sequence (source coding, then channel coding).
- Aggregation rule BCSO:0277: combines lower-scale values into a higher-scale variable by a declared rule, which may be lossy; compression is judged by recoverability, aggregation by meaning at the new scale.
- Filter BCSO:0317: removes frequency components; filtering may be part of lossy compression but is not compression unless the representation becomes shorter.

## 4. Necessary conditions
- An input representation and an output representation of fewer symbols (on average, for the declared source).
- A decoder that recovers the input exactly (lossless) or within a declared distortion bound (lossy).
- Statistical redundancy or irrelevance in the source that the method exploits; a random (maximum-entropy) source cannot be compressed losslessly.

## 5. Required attributes
- `source_ref`, `source_model`, `method` (Huffman, arithmetic, Lempel-Ziv, transform coding, learned codec, summarization), `mode` (lossless or lossy), `distortion_measure` and `distortion_bound` (lossy), `rate` (bit/symbol) or `compression_ratio`, `decoder_ref`, `provenance` linking output to input (A13), `discarded_content` declaration for lossy clinical summaries (A33).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- constrained by (BCSOR:018) BCSO:0863 Entropy: the lossless bound.
- contributes to (BCSOR:025) BCSO:0214 Translation loss: lossy summaries.
- realized by (BCSOR:114) BCSO:0703 Predictive coding: transmit errors, not predictions.
- realized by (BCSOR:114) BCSO:0716 Chunking.
- participates in (BCSOR:003) BCSO:0178 Handoff: structured patient summaries.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: entropy rate and rate-distortion bounds.

## 7. Domain profile bindings
Not warranted: compression is a domain-neutral information process; image and signal codecs are specified by technical standards (for example DICOM transfer syntaxes) in an imaging profile, not at this class.

## 8. Physiological exemplar
Efficient coding in vision: the human retina has of the order of a hundred million photoreceptors but about a million ganglion cell axons in the optic nerve, so the image is recoded before transmission [S4, high]; centre-surround receptive fields remove much of the spatial redundancy of natural images, as Barlow's redundancy-reduction hypothesis proposed [S5, high]. Predictive coding models of cortex treat feedforward signals as prediction errors, a compression of predictable input [S6, moderate]. Clinical example from the shock exemplar: an emergency department handoff compresses hours of vital signs, fluids and vasopressor titrations into a few sentences (structured formats such as I-PASS); a structured handoff programme was associated with fewer medical errors in a multicentre study [S7, moderate].

## 9. Failure and pathophysiology
Lossy compression fails when discarded content was decision-relevant: a summary that drops a falling urine output or a recent beta-blocker dose loses the evidence that compensation is masked [authoring judgment]. Overcompression in perception: illusions and filling-in arise where the brain's model replaces input [S6, low]. Technical failures: lossy image compression introducing artefacts that mimic or hide findings; compressing already-compressed or random data, which cannot shrink it [S1, high].

## 10. Observables and measurement
Rate in bits per symbol or compression ratio (input size divided by output size) [S1, high]. For lossy codes, distortion by a declared measure (mean squared error, peak signal-to-noise ratio, diagnostic accuracy in a reader study) [S1, high]. For clinical summaries, completeness against a reference list of critical items, an audit measure rather than an information-theoretic one [authoring judgment].

## 11. Temporal behaviour
Compression takes computation time and, for adaptive codes, a learning period before the source model is good; very long blocks approach the entropy rate but add delay [S1, high]. Neural adaptation adjusts sensory codes to recent stimulus statistics over seconds to minutes [S5, moderate].

## 12. Clinical reasoning use
Question: what did this summary or coded record leave out, and could it have changed the decision? Compression is unavoidable in handoffs, problem lists, codes and dashboards; reasoning about it makes the distortion measure explicit (which items must survive) and keeps a link to the uncompressed source. Ignoring it treats a summary as the full state. [authoring judgment]

## 13. Intervention and pharmacological evidence
Structured handoff programmes, which standardize what a compressed patient summary must contain, were associated with reduced medical errors and preventable adverse events in a multicentre before-and-after study in paediatric residency programmes [Evidence: observational] [S7, moderate].

## 14. Non-biological realization
Lossless file compression, transform codecs, model distillation (a small model reproduces a large one's outputs), summarization, and minimum description length learning, which chooses the model that most compresses the data [S8, high] [S9, high]. Mapping kind: identity/reuse for coding in engineered systems and for Shannon bounds in biology; functional for summarization and distillation (fewer parameters or words, judged by task-relevant distortion), TM0 until a distortion measure is validated in the target domain.

## 15. Mathematical representation
Source coding theorem: for a uniquely decodable code, expected length L ≥ H(X); Huffman codes achieve H(X) ≤ L < H(X) + 1 bit per symbol [S1, high] [S2, high] [S3, high]. Kraft inequality: Σ 2^(−l_i) ≤ 1 [S1, high]. Lossy: rate-distortion function R(D) = min over p(x̂|x) with E[d(X, X̂)] ≤ D of I(X; X̂); no code with distortion ≤ D has rate below R(D) [S1, high]. Gaussian source with squared error: R(D) = ½·log2(σ²/D) for D < σ² [S1, high]. Minimum description length: choose model M minimizing L(M) + L(data | M) [S8, high]. Compression ratio CR = size_in / size_out.

## 16. Parameters and ranges
- entropy of a fair binary source (incompressible) | H_fair | 1 | bit/symbol | [S1, high]
- Huffman expected code length bound | L_Huff | H(X) to H(X) + 1 | bit/symbol | [S3, high]
- Gaussian rate-distortion function | R_D_gauss | ½·log2(σ²/D) | bit/sample | [S1, high]
- photoreceptor to optic nerve axon ratio, human | ratio_retina | about 100 to 1 | dimensionless | [S4, moderate]

## 17. Computational realization
A `Compression` process `{input_ref, output_ref, method, mode, source_model, distortion_measure, distortion_bound, rate, discarded_content, provenance}`. RT12 (provenance and replay) keeps the link from each compressed artefact to its source so the full record can be recovered; RT05 (semantic validator) refuses a lossy summary used as decision input when its declared distortion measure omits items the decision requires (A33); RT04 (type and unit checker) keeps bit/symbol and compression ratios distinct. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Compression in its source basis; lossy summaries are judged through translation loss and P015 NoSilentSemanticLoss at the mapping level, not as arguments in their own right.

## 19. Executable check
`check_compression(c)` refuses a claimed lossless compression whose decoder output differs from the input, a lossless rate below the declared source entropy, a lossy compression with no distortion measure, and a clinical summary with no provenance link to its source record.

## 20. Falsifier
If a lossless code were shown to average fewer bits per symbol than the entropy of a correctly modelled source, or if a lossy summary judged complete by its declared distortion measure repeatedly led to decisions that differ from those made on the full record, the record's bounds or its treatment of distortion would be wrong.

## 21. Competency questions
- Is this representation lossless, and if not, which content was discarded?
- How close is this code to the entropy bound of its source?
- Does this handoff summary preserve the items the next decision depends on?

## 22. Axiom bindings
- A13 Provenance requirement: compressed artefacts keep a link to their source.
- A31 Boundary-condition obligation: entropy and rate-distortion bounds and the source model are declared.
- A33 No hidden semantic mutation: discarded content of a lossy summary is declared, not silent.
- A34 Semantic determinacy: mode, method and distortion measure are explicit.

## 23. Source register
- S1: Cover TM and Thomas JA, 2006, Elements of Information Theory, 2nd edition, Wiley-Interscience; chapters 5 (data compression) and 10 (rate distortion theory); page to confirm.
- S2: Shannon CE, 1948, A mathematical theory of communication, Bell System Technical Journal 27:379 to 423 and 623 to 656.
- S3: Huffman DA, 1952, A method for the construction of minimum-redundancy codes, Proceedings of the IRE 40(9):1098 to 1101.
- S4: Kandel ER, Koester JD, Mack SH and Siegelbaum SA (eds), 2021, Principles of Neural Science, 6th edition, McGraw-Hill; chapters on the retina; chapter/page to confirm.
- S5: Barlow HB, 1961, Possible principles underlying the transformations of sensory messages, in Rosenblith WA (ed), Sensory Communication, MIT Press, pages 217 to 234.
- S6: Rao RPN and Ballard DH, 1999, Predictive coding in the visual cortex: a functional interpretation of some extra-classical receptive-field effects, Nature Neuroscience 2(1):79 to 87.
- S7: Starmer AJ, Spector ND, Srivastava R et al., 2014, Changes in medical errors after implementation of a handoff program, New England Journal of Medicine 371(19):1803 to 1812.
- S8: Rissanen J, 1978, Modeling by shortest data description, Automatica 14(5):465 to 471.
- S9: Hinton G, Vinyals O and Dean J, 2015, Distilling the knowledge in a neural network, arXiv:1503.02531.

## 24. Known gaps and limitations
Release finding: the definition requires "statistical redundancy"; lossy compression also exploits irrelevance (content outside the distortion measure), which is how clinical summaries compress, so "redundancy or irrelevance" would be more accurate. The why_needed note links compression to Translation loss BCSO:0214, which holds only for lossy compression. BCSOR:018 constrained by is used with Entropy BCSO:0863 as the bound; Entropy is a quantity kind, not a constraint class, so a relation "bounded by" would fit better. The I-PASS study (S7) is before-and-after, not randomized. Wanted relation: "compresses / compressed into" from a source artefact to its summary, carrying the distortion measure.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
