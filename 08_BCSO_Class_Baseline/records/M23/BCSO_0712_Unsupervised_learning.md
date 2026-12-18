---
id: BCSO:0712
label: Unsupervised learning
module: M23
parent: BCSO:0672
constraints: A15, A29, A31
predicates: none
links:
  - BCSOR:024 BCSO:0679 | unsupervised learning produces representations (receptive fields, categories, embeddings) from input statistics alone
  - BCSOR:025 BCSO:0366 | clustering of clinical data contributes candidate phenotypes (for example sepsis subphenotypes)
  - BCSOR:112 BCSO:0814 | tested by: structure found without targets must be checked by validation on independent data before it is used
  - BCSOR:027 BCSO:0463 | moderated by: in developing sensory cortex, input statistics shape receptive fields most strongly during critical periods
---
# BCSO:0712 Unsupervised learning

## 1. Identity
ID BCSO:0712, label Unsupervised learning, module M23 Cognition & Learning, parent BCSO:0672 Learning. Tier 2, RC-3.0 draft addition.
Definition: "Learning that extracts statistical structure from input without explicit targets or evaluative feedback, e.g. Hebbian and statistical learning."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process (a kind of learning). Parent Learning fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a learner, an input stream or dataset, a lasting change that captures its statistical structure (correlations, clusters, regularities, low-dimensional structure), and no target or evaluative signal. Eight-month-old infants who, after two minutes of an unsegmented syllable stream, distinguished "words" from part-words by transitional probabilities [S1, high]; V1-like receptive fields emerging in a network trained to code natural images sparsely [S2, high]; k-means clustering of sepsis patients' admission data into subphenotypes [S3, high] are instances.
- Error-driven learning BCSO:0686: needs a target for each instance. Test: is there a correct output supplied per example? Then not unsupervised.
- Reinforcement learning BCSO:0678: needs an evaluative signal.
- Habituation BCSO:0693: non-associative decline of a response to a repeated stimulus; a narrow kind of input-driven learning that extracts no general structure.
- Self-supervised learning (predicting held-out parts of the input) is usually counted as unsupervised because the targets come from the input itself (field 24).

## 4. Necessary conditions
- No external target per instance and no evaluative signal.
- A lasting change in the learner. A one-off summary computed and discarded is analysis, not learning.
- Dependence of the change on input statistics: different input distributions give different learned structure.

## 5. Required attributes
- `learner_ref`, `input_source` with distribution description, `objective_or_rule` (Hebbian, sparse coding, reconstruction, clustering criterion).
- `learned_structure` (representation, cluster assignments), `time`, `validation_status` (A29), `boundary_conditions` (population, site, period) (A31).

## 6. Connections
- is_a BCSO:0672 Learning.
- causes (BCSOR:024) BCSO:0679 Representation.
- contributes to (BCSOR:025) BCSO:0366 Phenotype.
- tested by (BCSOR:112) BCSO:0814 Model validation.
- moderated by (BCSOR:027) BCSO:0463 Critical period.

## 7. Domain profile bindings
Not warranted: unsupervised learning is a computational and cognitive process type with no clinical, laboratory or device terminology code.

## 8. Physiological exemplar
Kittens reared seeing only vertical or only horizontal stripes developed visual cortical neurons biased to the experienced orientation, showing that input statistics shape receptive fields during development [S4, high]. Infants segment words from speech by tracking syllable transitional probabilities after brief exposure, without feedback [S1, high]. A learning rule that seeks sparse codes for natural images yields localized, oriented, bandpass receptive fields like those of V1 simple cells [S2, high]. Hebbian rules with normalization extract the principal component of their input [S5, high].

## 9. Failure and pathophysiology
Abnormal input during development produces lasting abnormal representations (amblyopia after early visual deprivation) [S4, moderate]. In data science, clusters found without targets can reflect site, measurement or missingness artefacts rather than biology, and the number of clusters is an analyst's choice [authoring judgment]. Reasoning failure: treating a data-driven cluster as a cause or mechanism (A15) or applying it outside the population it was derived in (A31).

## 10. Observables and measurement
In infants: preference or looking-time tests after exposure [S1, high]. In neural systems: receptive-field changes after altered rearing [S4, high]. In models: reconstruction error, cluster stability under resampling, and agreement of clusters with external variables in validation cohorts [S3, moderate]. [authoring judgment]

## 11. Temporal behaviour
Statistical learning in infants occurs within minutes of exposure [S1, high]; developmental receptive-field shaping occurs over weeks within critical periods [S4, high]; model training runs over many passes through data. [authoring judgment]

## 12. Clinical reasoning use
Question: is a proposed subgroup or pattern found without outcome labels real, reproducible and useful? It applies to data-driven phenotypes (sepsis subphenotypes) and to how clinicians build unlabelled pattern knowledge from exposure. Ignoring it promotes clusters to diagnostic categories before validation, or attributes outcome differences to cluster membership without causal evidence. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no drug or procedure acts on unsupervised learning as a class; interventions affect learning generally or specific substrates covered by other classes.

## 14. Non-biological realization
Clustering, principal component analysis, autoencoders that learn compressed codes by reconstruction [S6, high], and self-supervised pretraining of language models by masked-token prediction [S7, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Oja's rule converges to the first principal component: Δw = η·y·(x − y·w) [S5, high]. Sparse coding: minimize Σ_x ‖x − Φ·a‖² + λ·Σ_i S(a_i) over basis Φ and coefficients a [S2, high]. k-means: minimize Σ_k Σ_{x∈C_k} ‖x − μ_k‖² [S3, moderate]. Autoencoder: minimize ‖x − g(f(x))‖² [S6, high].

## 16. Parameters and ranges
- exposure time after which 8-month-old infants distinguished words by transitional probability | T_SL_infant | 2 | min | [S1, high]
- number of sepsis subphenotypes derived by clustering in a large cohort | k_sepsis | 4 | clusters | [S3, high]
- number of clusters in k-means | k | form: chosen by the analyst with stability criteria | clusters | [S3, moderate]
- sparsity penalty weight | λ_sparse | form: tuned per dataset | dimensionless | [S2, high]

## 17. Computational realization
An `UnsupervisedLearningRun`: input dataset with version and population, algorithm and hyperparameters, learned structure, stability analysis, validation results. RT05 (semantic validator) refuses to use a derived cluster as a diagnosis or treatment criterion until validation (A29) is recorded; RT03 (ontology and profile resolver) attaches the population and period as boundary conditions (A31). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P012 MappingEntitled must hold before a phenotype derived in one population is applied in another.

## 19. Executable check
Given an instance, verify input source and version, algorithm, and absence of targets or evaluative signals in training. It refuses a run that used outcome labels in training (that is supervised), refuses use of derived clusters as decision criteria without external validation, and refuses application outside the declared population.

## 20. Falsifier
If learned structure did not depend on input statistics (the same receptive fields or clusters regardless of input), the class would not apply [S4, high]; if derived sepsis subphenotypes did not reproduce in independent cohorts, they would not be valid outputs of the process [S3, moderate].

## 21. Competency questions
- What structure was learned from which data, without which labels?
- Has a data-driven phenotype been validated in independent data?
- Is the learned structure explained by artefacts of measurement or site?

## 22. Axiom bindings
- A15 Association non-equivalence: structure found without targets is associational, not causal.
- A29 Target-domain validation: clusters and representations must be validated before use in a decision domain.
- A31 Boundary-condition obligation: learned structure holds for the input distribution it came from.

## 23. Source register
- S1: Saffran JR, Aslin RN and Newport EL, 1996, Statistical learning by 8-month-old infants, Science 274(5294):1926 to 1928.
- S2: Olshausen BA and Field DJ, 1996, Emergence of simple-cell receptive field properties by learning a sparse code for natural images, Nature 381(6583):607 to 609.
- S3: Seymour CW et al., 2019, Derivation, validation, and potential treatment implications of novel clinical phenotypes for sepsis, JAMA 321(20):2003 to 2017.
- S4: Blakemore C and Cooper GF, 1970, Development of the brain depends on the visual environment, Nature 228(5270):477 to 478.
- S5: Oja E, 1982, A simplified neuron model as a principal component analyzer, Journal of Mathematical Biology 15(3):267 to 273.
- S6: Hinton GE and Salakhutdinov RR, 2006, Reducing the dimensionality of data with neural networks, Science 313(5786):504 to 507.
- S7: Devlin J, Chang MW, Lee K and Toutanova K, 2019, BERT: pre-training of deep bidirectional transformers for language understanding, Proceedings of NAACL-HLT 2019, pages 4171 to 4186.

## 24. Known gaps and limitations
- Release finding: "without explicit targets" is ambiguous for self-supervised learning, where targets are derived from the input itself; the translation note counts it as unsupervised, which the record follows, but the definition should say "without externally supplied targets".
- Wanted relation: "produces / produced by" for a process and its lasting output; BCSOR:024 causes was used for Representation.
- Blakemore and Cooper's stripe-rearing result has had mixed replication in its strong form; graded high for the qualitative point only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
