---
id: BCSO:0112
label: Data-generating process
module: M07
parent: Process
constraints: A41, A44
predicates: none
links:
  - BCSOR:001 BCSO:0249 | has part: sampling is a constituent step of the data-generating process
  - BCSOR:001 BCSO:0237 | has part: measurement acts are constituent steps of the data-generating process
  - BCSOR:026 BCSO:0258 | mediated by: which records exist depends on a selection mechanism
  - BCSOR:025 BCSO:0105 | the process contributes to which information is missing and why
  - BCSOR:025 BCSO:0108 | the process contributes systematic deviation through its sampling and measurement steps
---
# BCSO:0112 Data-generating process

## 1. Identity
ID BCSO:0112, label Data-generating process, module M07 Observation & Evidence, RC-3.0 parent Process.
RC-3.0 definition: "Process by which observations or records are produced, including sampling, measurement, transformation, and selection mechanisms."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, often a composite one spanning clinical, technical and administrative steps. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the declared chain from patient state to stored record for some data: "lactate in the trauma registry: ordered at clinician discretion, arterial or venous sample, point-of-care or laboratory analyser, transmitted to the record, abstracted to the registry for patients admitted alive".
- Observation act BCSO:0236 and Measurement act BCSO:0237: single steps; the data-generating process includes them plus ordering, selection and transformation.
- Sampling process BCSO:0249: the sampling step.
- Selection mechanism BCSO:0258: the causal mechanism that decides who or what enters the data.
- Provenance record BCSO:0109: records what happened to particular data; the data-generating process is the general process that produces such data.

## 4. Necessary conditions
- A source (patient, system, population) whose state the data are about.
- At least one step that produces observations or records.
- A declared account of the selection, measurement and transformation steps, even if partial. Without it, data are taken as a direct view of reality.

## 5. Required attributes
- `source_population`, `steps[]` (ordering or trigger, sampling, measurement, transformation, selection, storage), `procedures[]` (A44), `selection_rules`, `missingness_mechanism` (BCSO:0105), `known_biases[]` (BCSO:0108), `time` span (A02), `version` of each transformation.

## 6. Connections
- is_a Process (release parent, upper level).
- has part (BCSOR:001) BCSO:0249 Sampling process: which patients and when are sampled.
- has part (BCSOR:001) BCSO:0237 Measurement act: each measurement within the chain.
- mediated by (BCSOR:026) BCSO:0258 Selection mechanism: a lactate is drawn mainly when a clinician suspects shock.
- contributes to (BCSOR:025) BCSO:0105 Missingness: values not ordered are missing, and not at random.
- contributes to (BCSOR:025) BCSO:0108 Bias: registry inclusion of admitted survivors biases severity estimates.

## 7. Domain profile bindings
Not warranted: data-generating process is a methodological concept with no clean external code in clinical terminologies.

## 8. Physiological exemplar
In electronic health records, the timing and presence of laboratory tests reflect clinicians' suspicion, and the pattern of ordering can predict outcomes better than the test values themselves [S1, moderate]. In haemorrhage research, patients who die early may never have a lactate or a transfusion recorded, so the data-generating process removes the most severe cases from some analyses [S2, moderate].

## 9. Failure and pathophysiology
Reasoning fails when data are treated as a random sample of reality: ordering-driven missingness, survivor selection and transformation errors (unit conversion, coding) then distort estimates and predictive models [S1, moderate] [S3, high]. A model trained on one hospital's data-generating process may fail in another where ordering habits differ. [authoring judgment]

## 10. Observables and measurement
The process is not measured directly; it is documented from protocols, interface specifications and audit, and checked by comparing data distributions across sites or periods [authoring judgment].

## 11. Temporal behaviour
Data-generating processes change with protocols, devices, staffing and software versions; such changes produce shifts in data that are not changes in patients. [authoring judgment]

## 12. Clinical reasoning use
Question: why do these data exist, and what would make them differ from the truth? The error from ignoring the class is mistaking patterns produced by care processes for patterns in physiology. [S1, moderate]

## 13. Intervention and pharmacological evidence
Not warranted: the data-generating process is changed by protocols and systems, not by drugs or patient treatments.

## 14. Non-biological realization
A telemetry pipeline in which devices report only on change, are sampled at varying rates and pass through aggregation before storage. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A causal graph from latent state X to stored data D through selection S, measurement M and transformation T: D = T(M(X) | S = 1). Inference about X from D requires modelling P(S | X, ·), the measurement model and T [S3, high].

## 16. Parameters and ranges
Not warranted: a data-generating process is described by its structure; its numeric parameters belong to sampling, measurement and missingness classes.

## 17. Computational realization
A declared process model per data source, held by RT03 (ontology and profile resolver). RT05 (semantic validator) uses it to attach missingness mechanisms and known biases to incoming data, and refuses to treat registry or EHR data as a random sample when the declared process says otherwise. Version changes in any step are logged in RT06 (event-sourced state store). [authoring judgment]

## 18. Predicate roles
No release predicate names Data-generating process. P006 EvidenceSufficient includes scope and independence policy, which depend on how the data were generated, so the class is an indirect input. [authoring judgment]

## 19. Executable check
`validate_dgp(source)` refuses a data source with no declared selection rule, refuses to combine sources whose processes differ in a step the profile marks material without a harmonisation rule, and refuses inference that assumes missingness at random when the declared process makes it depend on the patient's condition.

## 20. Falsifier
If data from a source showed no dependence on the declared selection or ordering mechanism (for example, missingness unrelated to patient severity when the declared process says it should be related), the declared process is wrong.

## 21. Competency questions
- How did these data come to exist, and who or what was excluded?
- Which steps could introduce missingness or bias?
- Has any step changed over the period the data cover?

## 22. Axiom bindings
- A41 Observation act/result separation: the process, its acts and the records they produce are distinct.
- A44 Procedure dependence: procedures within the process are preserved because they change results.

## 23. Source register
- S1: Agniel D, Kohane IS and Weber GM, 2018, Biases in electronic health record data due to processes within the healthcare system: retrospective observational study, BMJ 361:k1479.
- S2: Hernán MA and Robins JM, Causal Inference: What If, Chapman and Hall/CRC, 2020, chapter 8 (selection bias).
- S3: Hernán MA, Hernández-Díaz S and Robins JM, 2004, A structural approach to selection bias, Epidemiology 15(5):615 to 625.

## 24. Known gaps and limitations
The haemorrhage survivor-selection example is supported by general selection-bias sources (S2) and a trauma-specific source should be added. There is no release relation from the process to the records it produces (BCSOR:075 has result starts at an observation act), so the output side of the process cannot be linked directly.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
