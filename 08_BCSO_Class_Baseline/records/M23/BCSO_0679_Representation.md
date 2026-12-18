---
id: BCSO:0679
label: Representation
module: M23
parent: BCSO:0016
constraints: A03, A28, A53
predicates: none
links:
  - BCSOR:103 BCSO:0238 | is about: a representation stands in systematic correspondence with features of interest in another domain
  - BCSOR:007 BCSO:0017 | a representation is characterized by state variables (firing rates, activations, embedding coordinates)
  - BCSOR:003 BCSO:0015 | a representation participates in the system processes it guides (perception, prediction, action selection)
  - BCSOR:094 BCSO:0276 | a representational claim holds at a declared scale (single unit, population, network, person)
---
# BCSO:0679 Representation

## 1. Identity
ID BCSO:0679, label Representation, module M23 Cognition & Learning, parent BCSO:0016 System state. Tier 1, RC-3.0 draft addition.
Definition: "A state or structure of a system that stands in a systematic, exploitable correspondence with features of another domain and is used by the system to guide processing."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A state (activation pattern) or structure (connectivity, stored weights) of a system, individuated by its correspondence to something else and its use. The parent System state fits activation patterns; it fits stored structures (weights, memory traces) poorly, though the definition includes them (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer system, a state or structure, a target domain feature, a systematic correspondence (the feature can be decoded from the state better than chance), and use by the system (downstream processing depends on it). Hippocampal place cells firing in specific locations of an environment are one [S1, high]; a clinician's illness script for haemorrhagic shock (enabling conditions, faults, consequences) is another [S2, moderate]; a sepsis model's hidden-layer embedding of a patient's vital-sign trajectory is a third.
- Observation record BCSO:0096 and Indicator BCSO:0099: external information artifacts about a system; a representation is internal to the system using it. Test: is it a state of the user, or a document?
- Internal model BCSO:0671: the subclass representing dynamics.
- Memory trace BCSO:0673: the subclass that is a persisting product of learning.
- Correlation alone: a state that merely co-varies with a feature but is not used by the system (an epiphenomenal correlate) is not a representation under this definition. Test: does perturbing it change processing in a way predicted by its content?
- Wanted Tier 2 neighbours: Coding scheme BCSO:0682, Encoding BCSO:0684 (field 24).

## 4. Necessary conditions
- A state or structure of a bearer system.
- Systematic correspondence with features of another domain (decodable above chance under a stated decoder).
- Exploitability and use: downstream processing of the system depends on it. Remove use and it is a correlate, not a representation.

## 5. Required attributes
- `bearer_ref` and `scale` (A53).
- `target_features[]` (what it is about), `coding_scheme` (rate, population, distributed, symbolic).
- `decoding_evidence` (decoder, accuracy) and `use_evidence` (perturbation or ablation result); `time` for active states.

## 6. Connections
- is_a BCSO:0016 System state (fit qualified for structures; field 24).
- is about (BCSOR:103) BCSO:0238 Feature of interest: what it corresponds to.
- has state variable (BCSOR:007) BCSO:0017 State variable: firing rates, activations.
- participates in (BCSOR:003) BCSO:0015 System process: it guides processing.
- valid at scale (BCSOR:094) BCSO:0276 Scale: representational claims are scale-bound.
- Incoming: Internal model BCSO:0671 and Memory trace BCSO:0673 are subclasses.

## 7. Domain profile bindings
Not warranted: representation is a cognitive-science construct with no clinical terminology code and no agreed measurement standard.

## 8. Physiological exemplar
Neurons in cat primary visual cortex respond selectively to oriented edges in specific receptive fields [S3, high]; hippocampal place cells fire when an animal is in a particular location [S1, high]; motor cortex population activity encodes movement direction, decodable as a population vector [S4, high]. Neural coding can be rate-based, temporal or population-based [S5, high]. Clinical exemplar: expert clinicians encapsulate biomedical knowledge into illness scripts that support rapid recognition [S2, moderate]; a missing or wrong script for occult haemorrhage in a beta-blocked patient is a representational gap.

## 9. Failure and pathophysiology
Loss of representations (semantic dementia erodes conceptual knowledge); distorted representations (body-schema disorders, hemispatial neglect of contralesional space); in artificial models, representations that encode shortcuts (hospital identity in chest radiographs) rather than the intended features [authoring judgment]. Reasoning failure: treating a decodable correlate as a representation the system uses, or treating a representation as the state it represents (A03).

## 10. Observables and measurement
Single-unit tuning curves [S3, high]; population decoding [S4, high]; representational similarity analysis comparing dissimilarity matrices across brains and models [S6, moderate]; linear probes and ablations in artificial networks [S7, moderate]. Decoding shows correspondence; perturbation is needed to show use. [authoring judgment]

## 11. Temporal behaviour
Active representations last milliseconds to seconds (a percept, a working-memory item); structural ones persist for the life of the learned weights. Place-cell maps remap when the environment changes [S1, high]. [authoring judgment]

## 12. Clinical reasoning use
Question: does the clinician or system have a representation of the relevant feature at all? Diagnostic failure can be a missing representation (never learned that elderly beta-blocked patients may not mount tachycardia), not a failed retrieval or attention. Ignoring the distinction misdirects teaching. [S2, moderate] [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no clinical or pharmacological intervention targets representation as a general class; interventions act through learning, attention or specific disorders.

## 14. Non-biological realization
Activations, embeddings and latent vectors in neural networks; symbolic data structures used by an agent [S7, moderate]. Mapping kind: functional; TM0. Whether artificial embeddings are representations in the same sense as neural codes is debated in philosophy of cognitive science; the class's decoding-plus-use test is one operational answer [S8, moderate]. [authoring judgment]

## 15. Mathematical representation
Bearer state r ∈ ℝⁿ (or structure W), target features w ∈ 𝒲 with feature map f(w). Correspondence: there is a decoder D with E[ℓ(D(r), f(w))] below chance level, equivalently mutual information I(R; f(W)) > 0. Use: for downstream process y = h(r, ·), ∂y/∂r ≠ 0 along directions that carry f(w), tested by perturbation r → r + δ. Population vector: P = Σ_i r_i·c_i with c_i the preferred direction of unit i [S4, high]. Representational dissimilarity: RDM_{jk} = 1 − corr(r_j, r_k) over stimuli j, k [S6, moderate].

## 16. Parameters and ranges
Not warranted: representation is a structural class; its quantities (tuning width, decoding accuracy, dimensionality) belong to particular coding schemes and bearers, not to the class.

## 17. Computational realization
A `Representation` descriptor attached to any internal state a runtime relies on: bearer, scale, target features, coding scheme, decoding and use evidence. RT03 (ontology and profile resolver) records what each internal model variable is about. RT05 (semantic validator) refuses to type an internal representation as an observation (A03) and refuses a claimed representation with decoding but no use evidence when it is used as a mechanism claim. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P015 NoSilentSemanticLoss forbids an adapter from silently treating a weakened construct as preserved; translating a learned representation between systems is such a case.

## 19. Executable check
Given an instance, verify bearer, scale, target features, decoding evidence and use evidence. It refuses a representation claim with no target feature, refuses one supported by correlation alone when presented as used by the system, and refuses a representation offered as an observation of the represented state.

## 20. Falsifier
If perturbing a putative representation (for example optogenetic or ablation of the decoding units, or ablation of an embedding direction) never changed the processing it is claimed to guide, the state would be a correlate, and the representation claim false for it.

## 21. Competency questions
- What is this internal state about, at what scale, and how was that shown?
- Is there evidence the system uses it, beyond decoding?
- Is a reasoning failure due to a missing representation rather than a retrieval or attention failure?

## 22. Axiom bindings
- A03 Observation-state separation: a representation is not the state it represents.
- A28 Typed mapping: saying an artificial embedding "represents" what a neural code does is a typed mapping, not identity.
- A53 Scale binding: single-unit, population and person-level representation claims differ.

## 23. Source register
- S1: O'Keefe J and Dostrovsky J, 1971, The hippocampus as a spatial map: preliminary evidence from unit activity in the freely-moving rat, Brain Research 34(1):171 to 175.
- S2: Schmidt HG and Rikers RMJP, 2007, How expertise develops in medicine: knowledge encapsulation and illness script formation, Medical Education 41(12):1133 to 1139.
- S3: Hubel DH and Wiesel TN, 1962, Receptive fields, binocular interaction and functional architecture in the cat's visual cortex, Journal of Physiology 160(1):106 to 154.
- S4: Georgopoulos AP, Schwartz AB and Kettner RE, 1986, Neuronal population coding of movement direction, Science 233(4771):1416 to 1419.
- S5: deCharms RC and Zador A, 2000, Neural representation and the cortical code, Annual Review of Neuroscience 23:613 to 647.
- S6: Kriegeskorte N, Mur M and Bandettini P, 2008, Representational similarity analysis: connecting the branches of systems neuroscience, Frontiers in Systems Neuroscience 2:4.
- S7: Bengio Y, Courville A and Vincent P, 2013, Representation learning: a review and new perspectives, IEEE Transactions on Pattern Analysis and Machine Intelligence 35(8):1798 to 1828.
- S8: Shea N, 2018, Representation in Cognitive Science, Oxford University Press.

## 24. Known gaps and limitations
- Release finding: the parent System state (BCSO:0016) fits active states but the definition also covers "structure" (stored weights, connectivity), which is not a state in the RC-2.2 sense; this affects the subclasses Memory trace BCSO:0673 and Internal model BCSO:0671 too.
- Wanted links (Tier 2): BCSOR:018 BCSO:0682 Coding scheme (constrained by its format), BCSOR:044 BCSO:0684 Encoding (follows), Tier 2.
- Relation wished: "represents / represented by"; is about (BCSOR:103) is defined for information content entities, which a neural state is not.
- Field 9's examples (semantic dementia, neglect) are marked authoring judgment; clinical sources should be added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
