---
id: BCSO:0474
label: Dataset
module: M15
parent: Information content entity
constraints: A12, A13, A35, A39, A50
predicates: none
links:
  - BCSOR:118 BCSO:0096 | has member: a dataset's records are observation records (or measurement records) of a declared schema
  - BCSOR:031 BCSO:0109 | a dataset carries a provenance record of collection, transformation and version
  - BCSOR:103 BCSO:0777 | is about: a dataset describes a declared population of individuals or systems
  - BCSOR:101 BCSO:0236 | derived from: the records originate in observation acts under declared procedures
  - BCSOR:110 BCSO:0173 | bears role: development, validation or test is a role the dataset holds in a declared analysis
  - BCSOR:101 BCSO:0376 | derivation of: a prediction model is derived from a development dataset
  - BCSOR:066 BCSO:0213 | has boundary condition: inferences from a dataset hold only within the population, setting and period it covers
---
# BCSO:0474 Dataset

## 1. Identity
ID BCSO:0474, label Dataset, module M15 Measurement, Quantity & Data Semantics, release parent Information content entity (upper level), tier 1.
Release definition (RC-3.0 draft): "An information content entity comprising a structured collection of records with declared schema, provenance, population and role (development, validation, test)."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact: a collection of records with metadata. Parent Information content entity fits. The role (development, validation, test) is not intrinsic; the same dataset can be development data for one model and test data for another, so role is held relative to an analysis (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance declares its schema (variables, types, units), its records, its provenance (source, collection procedure, transformations, version), the population it covers and the role it plays in a named analysis. The MIMIC-IV critical care database version used to train a shock-prediction model, or a single hospital's 2025 trauma registry extract used to validate it, are instances.
- Observation record BCSO:0096 and Measurement record BCSO:0097: single records; a dataset is a collection of them with shared schema.
- Evidence set BCSO:0101: evidence assembled for a proposition; a dataset becomes evidence only through an analysis.
- Population BCSO:0777 (Tier 1): the individuals the dataset describes, not the records.
- Data-generating process BCSO:0112: the process that produced the records; a dataset is its output, filtered by selection.
- Dataset shift BCSO:0811 (Tier 1, M27): a process relating two datasets (development and deployment); it presupposes this class.

## 4. Necessary conditions
- Two or more records sharing a declared schema. A single record is an observation record.
- Provenance sufficient to say where records came from and how they were transformed (A13).
- A declared population, so that what the data can say something about is stated.
- A declared role for each use; without a role, train-test leakage cannot be detected.

## 5. Required attributes
- `schema` (variables with type, unit, allowed values, missing-value codes), `n_records`, `population` (inclusion and exclusion, setting, period), `provenance_ref`, `version` and content hash (A35), `role` per analysis, `missingness` summary (A12), `known_biases[]`, `license` and access conditions, `split_ref` for derived partitions.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has member (BCSOR:118) BCSO:0096 Observation record: rows of vital signs, labs, outcomes.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: source system, extraction query, version.
- is about (BCSOR:103) BCSO:0777 Population: adult ICU admissions at named hospitals in a date range.
- derived from (BCSOR:101) BCSO:0236 Observation act: monitors, laboratory analysers, chart entries.
- bears role (BCSOR:110) BCSO:0173 Role: development, internal validation, external validation, test.
- derivation of (BCSOR:101) BCSO:0376 Prediction model: models trained on it.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the population, setting and period bound transport of anything learned from it.
- Related, not linked: Dataset shift BCSO:0811 compares a development dataset with deployment data (field 24).

## 7. Domain profile bindings
Not warranted: dataset is domain-neutral; metadata standards such as DCAT or schema.org Dataset align with it, but no single domain profile is declared here and alignment belongs in a data-governance profile.

## 8. Physiological exemplar
Not warranted: a dataset is an information artifact with no physiological instance; the clinical exemplar (a trauma registry used to develop and validate a haemorrhage-risk model) is given in fields 3 and 12.

## 9. Failure and pathophysiology
Datasets fail by unrepresentative populations, undocumented transformations, label errors, leakage between development and test sets, informative missingness and silent version changes [S1, high] [S2, high]. The reasoning failure is to treat performance on a dataset as performance in deployment: a model developed on one hospital's data can degrade when case mix, measurement practice or outcome definitions differ (dataset shift) [S3, high]. [authoring judgment]

## 10. Observables and measurement
Record count, event count (outcomes), proportion missing per variable, distributions per variable, collection period, and a content hash for version identity [S1, high] [S2, high]. Documentation standards such as datasheets record motivation, composition, collection process, preprocessing and intended uses [S2, high].

## 11. Temporal behaviour
A dataset is a snapshot: its period of collection bounds what it describes, and data drift between that period and use can invalidate inferences [S3, high]. New versions are new datasets with a derivation link, not edits. [authoring judgment]

## 12. Clinical reasoning use
Question: was the evidence or model I am relying on derived from patients like mine, collected and processed how, and was it tested on data it never saw? TRIPOD requires reporting of data sources, participants, outcome and predictor definitions, sample size and missing data for exactly this reason [S4, high]. Ignoring it leads to applying a model developed in one population to another without validation. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: datasets are not acted on therapeutically; the evidence about how datasets are built and documented is methodological and sits in fields 9, 10 and 16.

## 14. Non-biological realization
A machine-learning training and evaluation dataset with a datasheet, a fixed train-validation-test split and a version hash; the translation is close to identity because the class was built from data-science practice [S2, high]. Mapping kind: identity/reuse; TM ceiling not applicable to the class.

## 15. Mathematical representation
A dataset is a tuple D = (S, R, P, Π, ρ): schema S = {(v_j, type_j, unit_j, domain_j)}, records R = {r_i}_{i=1..n} with r_i ∈ Π_j domain_j ∪ {missing}, provenance P, population Π (inclusion predicate over units), and role function ρ: analyses → {development, validation, test}. Records are treated as draws from a distribution p_D(x, y) induced by the data-generating process and selection; dataset shift is p_D(x, y) ≠ p_deploy(x, y) [S3, high]. A valid split requires disjointness at the unit level: units(R_dev) ∩ units(R_test) = ∅. Sample size for development is bounded below by events per candidate predictor parameter or by the criteria of Riley et al. [S5, high].

## 16. Parameters and ranges
- events per predictor parameter, traditional rule of thumb for logistic models | EPV | 10 or more | events per parameter | [S6, moderate]
- minimum events for external validation of a prognostic model | E_val | at least 100, preferably 200 or more | events | [S7, moderate]
- target shrinkage for development sample-size calculation | S_target | 0.9 or more | dimensionless | [S5, high]
- unit-level overlap between development and test partitions | overlap | 0 | units | [authoring judgment]

## 17. Computational realization
A `Dataset` record `{id, version, content_hash, schema, population, provenance_ref, n, events, missingness, roles{analysis_id: role}, parent_dataset_ref, split_spec}`. RT03 (ontology and profile resolver) resolves schema variables to BCSO classes and units; RT04 (type and unit checker) validates records against the schema; RT06 (event-sourced state store) versions datasets immutably; RT12 pins dataset versions for replay so that P014 VersionClosed can be evaluated (dataset versions are named in its definition); RT05 (semantic validator) refuses a model-validation claim whose test dataset shares units with the development dataset. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Dataset in its source basis, although P014 VersionClosed lists dataset versions among the versions that must be resolvable; the dataset is an object whose version P014 checks, not a predicate argument.

## 19. Executable check
`validate_dataset(d)` refuses a dataset with no schema, no provenance, no declared population, or no version identifier; `validate_split(dev, test)` refuses overlapping units; `use_dataset(d, role, analysis)` refuses a test role for a dataset already used as development data for the same model.

## 20. Falsifier
If models validated on datasets meeting these declaration requirements transported to new settings no better than models validated on undocumented datasets, the required attributes would not be doing the job claimed for them.

## 21. Competency questions
- Which population, period and procedures does this dataset represent, and in which version?
- In what role was it used for this model, and is the test set disjoint from development?
- Is there evidence of shift between this dataset and the deployment setting?

## 22. Axiom bindings
- A12 Uncertainty explicitness: missingness is declared, not imputed silently.
- A13 Provenance requirement: high-consequence inference from a dataset needs its provenance.
- A35 Version provenance: the dataset version used in a decision stays identifiable.
- A39 Model-error allowance: models built on a dataset must represent out-of-distribution conditions.
- A50 Transportability burden: results do not transport beyond the declared population without stated assumptions.

## 23. Source register
- S1: Wilkinson MD, Dumontier M, Aalbersberg IJ et al., 2016, The FAIR Guiding Principles for scientific data management and stewardship, Scientific Data 3:160018, doi:10.1038/sdata.2016.18.
- S2: Gebru T, Morgenstern J, Vecchione B et al., 2021, Datasheets for datasets, Communications of the ACM 64(12):86 to 92.
- S3: Moreno-Torres JG, Raeder T, Alaiz-Rodríguez R, Chawla NV and Herrera F, 2012, A unifying view on dataset shift in classification, Pattern Recognition 45(1):521 to 530.
- S4: Collins GS, Reitsma JB, Altman DG and Moons KGM, 2015, Transparent reporting of a multivariable prediction model for individual prognosis or diagnosis (TRIPOD): the TRIPOD statement, Annals of Internal Medicine 162(1):55 to 63.
- S5: Riley RD, Ensor J, Snell KIE et al., 2020, Calculating the sample size required for developing a clinical prediction model, BMJ 368:m441.
- S6: Peduzzi P, Concato J, Kemper E, Holford TR and Feinstein AR, 1996, A simulation study of the number of events per variable in logistic regression analysis, Journal of Clinical Epidemiology 49(12):1373 to 1379.
- S7: Collins GS, Ogundimu EO and Altman DG, 2016, Sample size considerations for the external validation of a multivariable prognostic model: a resampling study, Statistics in Medicine 35(2):214 to 226.

## 24. Known gaps and limitations
Release finding: the definition makes role (development, validation, test) part of what a dataset is, but role is relative to an analysis; one dataset can hold different roles in different analyses. The record treats role as held via BCSOR:110 bears role in a declared analysis. The release has no class for a dataset split or partition (Tier 2 candidate). Dataset shift BCSO:0811 (Tier 1, M27, written concurrently) relates datasets but no relation fits from a dataset to the shift it undergoes; wanted relation "shifted relative to" between two datasets. Field 8 is marked not warranted because no physiological instance exists.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
