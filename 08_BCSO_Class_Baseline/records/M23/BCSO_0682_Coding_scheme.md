---
id: BCSO:0682
label: Coding scheme
module: M23
parent: Information content entity
constraints: A28, A34, A53
predicates: none
links:
  - BCSOR:103 BCSO:0679 | is about: a coding scheme specifies the format in which a representation carries its content
  - BCSOR:007 BCSO:0017 | a coding scheme is characterized by the represented variable and the substrate state variables it maps between
  - BCSOR:094 BCSO:0276 | a coding claim is valid at a declared scale: single unit, population, network or layer
  - BCSOR:018 BCSO:0048 | constrained by: channel capacity and the energy cost of activity limit which codes a substrate can use (favouring sparse codes)
  - BCSOR:032 BCSO:0104 | a code has decoding uncertainty set by substrate noise and code redundancy
---
# BCSO:0682 Coding scheme

## 1. Identity
ID BCSO:0682, label Coding scheme, module M23 Cognition & Learning, parent Information content entity. Tier 2, RC-3.0 draft addition.
Definition: "A specification of how values of a represented variable map onto states of a representational substrate, e.g. rate, temporal, population, sparse or distributed codes."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An information content entity: a specification (mapping) rather than the states themselves. The parent fits when the scheme is written down by an analyst or designer; for a code that a brain "uses", the scheme is the analyst's description of a regularity, so the record treats biological codes as models of the substrate. [authoring judgment]

## 3. Scope and distinctions
An instance needs a represented variable with a value domain, a substrate with a state space, and a mapping (encoding function, and ideally a decoding function) from one to the other. Rate coding of muscle force by motor-unit firing frequency, a population code for reach direction in motor cortex, a cochlear-implant processing strategy and a one-hot versus embedded token representation are instances.
- Representation BCSO:0679: the state that carries content; the coding scheme says how. Test: is the item a particular state, or the rule that relates states to values?
- Encoding BCSO:0684: the process that produces a representation; it follows a coding scheme.
- Signal BCSO:0854: a varying quantity carrying information to a receiver; a coding scheme specifies how a signal's states stand for values.
- Measurement scale BCSO:0243 and Unit of measure BCSO:0242: scales and units for recorded values; a coding scheme maps values onto substrate states, not onto numbers for a record.
- Predictive coding BCSO:0703: a subclass in which what is coded is the prediction error rather than the raw variable.

## 4. Necessary conditions
- A represented variable with a declared value domain. Without it there is nothing to code.
- A substrate with distinguishable states. A substrate whose states do not vary with the variable carries no code.
- A mapping from values to states that is systematic. Arbitrary, non-reproducible correspondence is not a scheme.

## 5. Required attributes
- `variable` and `value_domain`; `substrate` and `state_space`; `scale` (unit, population, layer) (A53).
- `code_type` (rate, temporal, population, sparse, distributed, place, one-hot, embedding, quantized).
- `encoding_function`, `decoding_function` if known, `noise_model`, `capacity` (bits per unit or per second), `version` (A34).

## 6. Connections
- is_a Information content entity (upper level).
- is about (BCSOR:103) BCSO:0679 Representation: the scheme specifies its format.
- has state variable (BCSOR:007) BCSO:0017 State variable: the variable and substrate states mapped.
- valid at scale (BCSOR:094) BCSO:0276 Scale: unit, population or layer.
- constrained by (BCSOR:018) BCSO:0048 Capacity: channel capacity and metabolic cost.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: decoding uncertainty from noise.
- Incoming: Predictive coding BCSO:0703 is a subclass; Encoding BCSO:0684 is constrained by it.

## 7. Domain profile bindings
Not warranted: coding schemes are domain-neutral specifications; no clinical terminology codes them, and engineering format standards apply only to particular artificial codes.

## 8. Physiological exemplar
Rate coding: sensory nerve fibres signal stimulus intensity by impulse frequency [S1, high]. Population coding: the direction of arm movement is predicted by the vector sum of motor cortical neurons' preferred directions weighted by their firing (population vector) [S2, high]. Sparse coding: learning a sparse code for natural images yields receptive fields resembling those of primary visual cortex simple cells [S3, high], consistent with the proposal that sensory coding reduces redundancy [S4, high]. Clinical exemplar: cochlear implants convert sound into electrode stimulation by a coding strategy; continuous interleaved sampling markedly improved speech recognition over earlier strategies [S5, high].

## 9. Failure and pathophysiology
A code fails when noise exceeds the spacing between states that stand for different values, when the substrate saturates (rate codes cannot exceed maximal firing), or when sender and receiver use different schemes. Clinical: a mismatched cochlear-implant map or strategy degrades speech perception until refitted [S5, moderate]. Reasoning failure: inferring that a variable is not represented because a single-unit rate code was not found, when it is carried by a population or temporal code (A53). In artificial systems, features stored in superposition are not readable from single units [S6, moderate].

## 10. Observables and measurement
Tuning curves and their slopes; decoding accuracy of the variable from recorded states; mutual information between variable and substrate states (bits) [S7, high]; for artificial codes, probing classifiers and dictionary-learning features [S6, moderate]. Not observed directly; inferred from systematic covariation and successful decoding. [authoring judgment]

## 11. Temporal behaviour
Rate codes need an integration window (tens to hundreds of milliseconds); temporal codes use spike timing at millisecond precision [S7, high]. Codes adapt: tuning shifts with stimulus statistics over seconds to minutes. Artificial codes are fixed at a model version and change only with retraining. [authoring judgment]

## 12. Clinical reasoning use
Question: in what format does this substrate or device carry the variable, and can the receiver read it? It guides neuroprosthetic design and fitting (cochlear implants, brain-computer interfaces) [S5, high], and it prevents concluding "no representation" from the wrong decoding method. Ignoring it compares biological and artificial systems as if the same content implied the same format. [authoring judgment]

## 13. Intervention and pharmacological evidence
- The choice of cochlear-implant processing strategy changes speech recognition in implanted patients [Evidence: observational] [S5, high].
- No drug acts on a coding scheme as such; drugs alter the substrate states (gain, firing) that a code uses, recorded in M20 and M22 classes. [authoring judgment]

## 14. Non-biological realization
One-hot versus distributed embeddings, embedding geometry, sparse autoencoder features over model activations, quantization formats (int8, fp16) and error-correcting codes. Mapping kind: functional (the class definition applies unchanged to an artificial substrate); TM0. Superposition in neural networks shows artificial codes can be denser than unit count suggests [S6, moderate]. [authoring judgment]

## 15. Mathematical representation
Encoding map E: X → S from variable domain X to substrate states S, with noise: s = E(x) + ε. Decoding D: S → X̂. Rate code for unit i: r_i = f_i(x) (tuning curve). Population vector: x̂ = Σ_i r_i·p_i, with preferred direction p_i [S2, high]. Information carried: I(X; S) = H(S) − H(S given X); Fisher information J(x) = Σ_i f_i′(x)²/f_i(x) for independent Poisson units bounds decoding variance by 1/J(x) [S7, high]. Sparse code: minimize ‖s_img − Φ·a‖² + λ·Σ_j C(a_j) [S3, high].

## 16. Parameters and ranges
- mutual information between variable and substrate states | I(X;S) | at least 0, bounded by the substrate entropy | bits | [S7, high]
- sparsity penalty weight in sparse coding | λ_sparse | model-specific | dimensionless | [S3, moderate]

## 17. Computational realization
A `CodingScheme` object: variable, value domain, substrate, code type, encoder and decoder references, noise model, scale, version. RT03 (ontology and profile resolver) stores schemes so that two components exchanging representations can be checked for the same scheme. RT04 (type and unit checker) refuses to compare or combine representations under different schemes without a declared conversion (A34, A43 by analogy). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: a typed mapping between a biological and an artificial code must declare mapping type and scope (A28) before it is used.

## 19. Executable check
Given an instance, verify variable, value domain, substrate, code type and scale. It refuses a scheme without a value domain or without a declared scale, refuses a cross-domain equivalence claim (biological code equals artificial code) without a mapping type, and returns UNKNOWN when no decoding evidence is given.

## 20. Falsifier
If motor cortical population activity failed to predict movement direction better than single units across preparations, the population-coding exemplar would be wrong; if training a sparse code on natural images produced receptive fields unlike simple cells, the sparse-coding account in field 8 would be wrong.

## 21. Competency questions
- How does this substrate or device map the variable's values onto its states?
- At what scale is the variable decodable, and with what uncertainty?
- Do sender and receiver use the same scheme?

## 22. Axiom bindings
- A28 Typed mapping: comparing a biological and an artificial code is a translation that must declare its mapping type.
- A34 Semantic determinacy: a computable scheme must declare value domain and state space.
- A53 Scale binding: a code at one scale (population) need not be visible at another (single unit).

## 23. Source register
- S1: Adrian ED and Zotterman Y, 1926, The impulses produced by sensory nerve-endings, Part 2: the response of a single end-organ, Journal of Physiology 61(2):151 to 171.
- S2: Georgopoulos AP, Schwartz AB and Kettner RE, 1986, Neuronal population coding of movement direction, Science 233(4771):1416 to 1419.
- S3: Olshausen BA and Field DJ, 1996, Emergence of simple-cell receptive field properties by learning a sparse code for natural images, Nature 381(6583):607 to 609.
- S4: Barlow HB, 1961, Possible principles underlying the transformation of sensory messages, in Rosenblith WA (ed), Sensory Communication, MIT Press, pages 217 to 234.
- S5: Wilson BS et al., 1991, Better speech recognition with cochlear implants, Nature 352(6332):236 to 238.
- S6: Elhage N et al., 2022, Toy models of superposition, Transformer Circuits Thread (web publication; arXiv 2209.10652).
- S7: Dayan P and Abbott LF, 2001, Theoretical Neuroscience: Computational and Mathematical Modeling of Neural Systems, MIT Press; chapters on neural encoding, decoding and information theory (pages to confirm).

## 24. Known gaps and limitations
- Release finding: the parent Information content entity fits a written specification but not a code that is a regularity of a biological substrate; the record treats the biological case as an analyst's model of the substrate. A dual reading (specification versus realized format) may need a profile note.
- The Adrian and Zotterman citation (S1) is given from knowledge for the 1926 rate-coding work; issue and pages to confirm.
- Relation wished: "uses format / format of" between a representation and its coding scheme; is about (BCSOR:103) is the nearest but reads the other way round semantically.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
