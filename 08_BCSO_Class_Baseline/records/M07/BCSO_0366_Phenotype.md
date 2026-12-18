---
id: BCSO:0366
label: Phenotype
module: M07
parent: Quality
constraints: A03, A37, A53
predicates: none
links:
  - BCSOR:117 BCSO:0001 | quality of: a phenotype inheres in an entity treated as a system (organism, patient, cell line, deployed model)
  - BCSOR:118 BCSO:0239 | has member: a phenotype is a set of observable properties
  - BCSOR:027 BCSO:0005 | moderated by: the same constitution yields different phenotypes in different environments
  - BCSOR:027 BCSO:0739 | moderated by: variants in the encoded specification change the phenotype expressed
  - BCSOR:035 BCSO:0115 | a phenotype discriminates among hypotheses in the differential set
---
# BCSO:0366 Phenotype

## 1. Identity
ID BCSO:0366, label Phenotype, module M07 Observation & Evidence, release parent Quality (upper level), tier 2.
Release definition (RC-3.0 draft): "The set of observable characteristics of an entity resulting from the interaction of its constitution with its environment and history."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A composite quality: a declared set of observable properties of a bearer at a time. Parent Quality fits for the characteristics; a phenotype profile written down is an information artifact about it (A03). [authoring judgment]

## 3. Scope and distinctions
An instance names the bearer, the property set, the time and how each was observed: "septic patient on day 1: hypotension, lactate 4 mmol/L, raised inflammatory markers, renal dysfunction (a cluster-defined subphenotype)".
- Observable property BCSO:0239: one property; a phenotype is a structured set.
- Manifestation BCSO:0095: the observable expression of a specific state or mechanism; a phenotype is the whole observable profile, whatever its causes.
- Clinical condition BCSO:0188 and Diagnosis BCSO:0124: categories and conclusions; a phenotype is the observed profile on which they rest.
- Encoded specification BCSO:0729 and Specification variant BCSO:0739 (Tier 2): the genotype side; phenotype is what is expressed.
- Subpopulation BCSO:0800 (Tier 2): a group of bearers sharing a phenotype, not the phenotype.

## 4. Necessary conditions
- A bearer entity and a declared set of properties.
- Each property is observable by a declared procedure.
- A time index: phenotypes change with history.

## 5. Required attributes
- `bearer_ref`, `properties[]` (each with value, procedure, time), `time`, `scale` (molecular, cellular, organism; A53), `definition_ref` (rule or cluster model if a named phenotype), `environment` and `history` context.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0001 System.
- has member (BCSOR:118) BCSO:0239 Observable property.
- moderated by (BCSOR:027) BCSO:0005 Environment.
- moderated by (BCSOR:027) BCSO:0739 Specification variant.
- discriminates among (BCSOR:035) BCSO:0115 Differential set.
- Incoming: Unsupervised learning BCSO:0712 contributes candidate phenotypes.

## 7. Domain profile bindings
Human genetics profile: Human Phenotype Ontology terms under HP:0000118 Phenotypic abnormality code individual abnormal characteristics [S1, moderate]. The phenotype as a whole set has no single code.

## 8. Physiological exemplar
Septic shock is heterogeneous: clustering routine clinical data identified four sepsis phenotypes (alpha, beta, gamma, delta) with different organ dysfunction patterns and mortality, the delta phenotype having more liver dysfunction and shock and the highest mortality [S2, moderate]. Phenotype in the original sense is the observable type produced by a genotype in an environment [S3, high]; deep phenotyping records many properties precisely for subgrouping [S4, moderate].

## 9. Failure and pathophysiology
Reasoning fails when a phenotype is treated as a mechanism (two patients with the same profile may have different causes, A09), when a phenotype from one time is carried forward although it has changed, and when data-derived clusters are reified without validation in another cohort [S2, moderate] [authoring judgment].

## 10. Observables and measurement
Each member property is measured by its own procedure; named phenotypes are assigned by rule or by a classification model with stated accuracy [S2, moderate].

## 11. Temporal behaviour
Phenotypes change with development, disease course and treatment; in sepsis, phenotype membership can shift over the first days [authoring judgment].

## 12. Clinical reasoning use
Question: what does this patient look like across all relevant observables, and which known subgroup does that resemble? Phenotype narrows the differential and supports subgroup-specific prognosis; ignoring heterogeneity lumps patients whose responses differ. [authoring judgment]

## 13. Intervention and pharmacological evidence
Secondary analyses suggest that treatment effects in sepsis trials may differ by phenotype, which is hypothesis-generating and not yet a basis for phenotype-guided therapy [Evidence: observational] [S2, moderate].

## 14. Non-biological realization
The observable behavioural profile of a deployed model (latency, refusal rate, output style across a test battery) versus its internal configuration (weights and code), with environment (prompt distribution) shaping behaviour [authoring judgment]. Mapping kind: structural; TM0.

## 15. Mathematical representation
A phenotype is a vector z = (z_1, …, z_m) of observable properties of a bearer at time t, z = g(c, e, h) + ε, where c is constitution (specification), e environment, h history and ε measurement error. A named phenotype is a region or cluster in z-space defined by a rule or a mixture model. [authoring judgment]

## 16. Parameters and ranges
- number of data-derived sepsis phenotypes in one derivation | k_sepsis_pheno | 4 | count | [S2, moderate]

## 17. Computational realization
A `Phenotype` profile `{bearer_ref, t, properties[{property_ref, value, procedure_ref}], definition_ref, membership_probability}` built by RT07 (reasoning engine) from state-store observations; RT03 (ontology and profile resolver) maps member properties to HPO or local codes; RT05 (semantic validator) refuses use of a named phenotype whose definition model is not validated for the population. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Phenotype; it is upstream evidence for diagnostic reasoning rather than an argument of a predicate.

## 19. Executable check
`assign_phenotype(bearer, t, definition)` refuses when required properties are missing beyond the definition's tolerance, refuses a definition derived in a population outside the bearer's profile, and refuses to treat phenotype membership as a mechanism assertion.

## 20. Falsifier
If phenotype membership predicted neither outcome nor treatment response beyond its individual member properties, the composite adds nothing for that use.

## 21. Competency questions
- Which observable properties define this phenotype, and were they all measured?
- Which subgroup does this patient's profile resemble, and how confidently?
- Does the phenotype change the differential or the prognosis?

## 22. Axiom bindings
- A03 Observation-state separation: a phenotype profile is observed; the bearer's state and mechanism are separate.
- A37 Multi-scale consistency: a cellular phenotype does not imply an organism phenotype without a model.
- A53 Scale binding: each phenotype declares its scale.

## 23. Source register
- S1: Köhler S, Gargano M, Matentzoglu N et al., 2021, The Human Phenotype Ontology in 2021, Nucleic Acids Research 49(D1):D1207 to D1217.
- S2: Seymour CW, Kennedy JN, Wang S et al., 2019, Derivation, validation, and potential treatment implications of novel clinical phenotypes for sepsis, JAMA 321(20):2003 to 2017.
- S3: Johannsen W, 1911, The genotype conception of heredity, American Naturalist 45(531):129 to 159.
- S4: Robinson PN, 2012, Deep phenotyping for precision medicine, Human Mutation 33(5):777 to 780.

## 24. Known gaps and limitations
Release finding: Phenotype sits in M07 Observation & Evidence with parent Quality; the observable characteristics are qualities of the bearer, but "set" and "observable" pull towards an information artifact. Records should keep the quality and its recorded profile apart. No release relation reads "expressed from" (phenotype to specification); BCSOR:027 moderated by is used as the nearest fit. Wished relation: "expression of / expressed as".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
