---
id: BCSO:0238
label: Feature of interest
module: M15
parent: BCSO:0173
constraints: A03, A41, A53
predicates: none
links:
  - BCSOR:003 BCSO:0236 | the feature of interest takes part in an observation act as the thing observed
  - BCSOR:010 BCSO:0029 | a feature of interest is sensed by a sensor or a human observer
  - BCSOR:007 BCSO:0017 | the feature is characterized by state variables for a declared analysis
---
# BCSO:0238 Feature of interest

## 1. Identity
ID BCSO:0238, label Feature of interest, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Role (BCSO:0173).
RC-3.0 definition: "The entity, process, state, population, or system feature whose property is the target of an observation act."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role: anything (material entity, process, state, population) counts as a feature of interest by being the target of an observation act, and the RC-3.0 parent Role (BCSO:0173) says so, with the bearer attached by bears role (BCSOR:110) rather than made a subkind of Entity. [authoring judgment]

## 3. Scope and distinctions
An instance is the thing whose property is observed: the patient's arterial circulation when blood pressure is taken, the arterial blood specimen when lactate is analysed, the cohort of trauma patients when a registry reports a median shock index.
- Observable property BCSO:0239: the property observed, not its bearer. Test: is it "the circulation" (feature) or "systolic pressure of the circulation" (property)?
- System BCSO:0001: a system can be a feature of interest, but a feature need not be a system (a specimen, a population).
- Sampling process BCSO:0249: chooses which features or time points get observed.
- The specimen versus the ultimate feature: in ISO 19156 a sample is an intermediate feature that stands for a larger one (the blood specimen stands for the circulating blood). The record keeps both and requires the link between them to be declared.

## 4. Necessary conditions
- It bears at least one observable property that is the target of an observation act. Remove the act or intended act and it is just an entity.
- It is identifiable well enough to tell whether two observations concern the same feature.
- Its scale is declared where cross-scale reading could change meaning (A53): cell, organ, patient, population.

## 5. Required attributes
- `feature_id`, `feature_type` (entity, process, state, population, specimen), `scale` (A53), `ultimate_feature_ref` for a specimen or sample, `context_ref` (A01).

## 6. Connections
- is_a BCSO:0173 Role (RC-3.0 parent); the observed entity, process, state or population bears the role through bears role (BCSOR:110).
- participates in (BCSOR:003) BCSO:0236 Observation act: the circulation is the thing observed in a cuff measurement.
- sensed by (BCSOR:010) BCSO:0029 Sensor: arterial baroreceptors sense the same circulation internally, and the monitor's pressure transducer senses it externally.
- has state variable (BCSOR:007) BCSO:0017 State variable: mean arterial pressure, blood volume and lactate characterize the circulation's state.
- Incoming: observation acts (BCSO:0236) observe it.

## 7. Domain profile bindings
ISO 19156 and SOSA define the feature of interest as the thing whose property is being estimated or calculated in the course of an observation, and the sample as a feature intended to be representative of a larger one [S1, high] [S2, high]. In FHIR, Observation.subject and Observation.focus and the Specimen resource carry this role [S3, high].

## 8. Physiological exemplar
In haemorrhage, the feature of interest for a lactate measurement is an arterial blood specimen, which stands for whole-body perfusion; the feature of interest for a haemoglobin concentration is the blood, not red cell mass. After acute loss of whole blood, concentration can stay near normal for hours while red cell mass is already much reduced, until dilution by transcapillary refill and fluids lowers it [S4, high]. Choosing the wrong feature of interest, concentration rather than mass, is exactly how early bleeding is missed.

## 9. Failure and pathophysiology
Reasoning fails when the observed feature (the specimen, the forearm under a cuff) is silently equated with the feature that matters (whole-body perfusion, central aortic pressure) (A03) [authoring judgment]. In shock, peripheral vasoconstriction separates peripheral from central measurements, so the specimen or site no longer stands for the whole [S4, high].

## 10. Observables and measurement
Not measured itself; it is identified: patient identifier, specimen identifier and type, body site, or population definition [S3, high].

## 11. Temporal behaviour
Persists as long as the entity does; a specimen has a short validity, since in-vitro glycolysis raises lactate in a sample left unanalysed at room temperature [S5, moderate].

## 12. Clinical reasoning use
Question: whose property, and which part of it, was observed? Ignoring it leads to applying a cohort-level reference value to one patient, or a peripheral measurement to the central circulation (A53). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: being a feature of interest is an epistemic role; interventions act on the underlying entity under its own class.

## 14. Non-biological realization
The river reach whose water level a gauge observes, or the service whose latency is monitored [S2, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A typed identifier f ∈ F with a set of properties P(f) and a scale s(f). For a sample, a representation map ρ: f_sample → f_ultimate with declared representativeness assumptions; inference from f_sample to f_ultimate is valid only under ρ.

## 16. Parameters and ranges
Not warranted: a feature of interest is an identified target, not a quantity, so it carries no numeric parameters of its own.

## 17. Computational realization
A `FeatureOfInterest` node with identifier, type, scale and optional ultimate feature, stored in RT06 (event-sourced state store). RT05 (semantic validator) refuses a measurement record that names no feature, and refuses a population-level value attached to an individual feature without an aggregation or decomposition rule (A37). [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a feature of interest directly; predicates take system states that features of interest help identify.

## 19. Executable check
`validate_feature(f)` refuses a specimen with no ultimate feature, refuses a feature with no scale where the profile requires one, and refuses two observations to be merged into one series when their features of interest differ.

## 20. Falsifier
If separating the specimen from the ultimate feature never changed an interpretation in practice, for example if peripheral and central measurements always agreed in shock, the distinction this record demands would be unnecessary.

## 21. Competency questions
- Which entity, and which part or specimen of it, was this value observed on?
- Does this specimen stand for the feature that matters for the decision?

## 22. Axiom bindings
- A03 Observation-state separation: the observed feature and the underlying state are not identical.
- A41 Observation act/result separation: neither act nor record is identical to the feature of interest.
- A53 Scale binding: specimen, organ, patient and population features differ in meaning.

## 23. Source register
- S1: ISO 19156:2023, Geographic information, Observations, measurements and samples, 2nd edition, ISO/TC 211 (clause numbers not verified). Verified 2026-12-18.
- S2: W3C and OGC, 2017, Semantic Sensor Network Ontology (SOSA/SSN), W3C Recommendation 19 October 2017.
- S3: HL7 International, FHIR Release 4 (v4.0.1, 2019), Observation and Specimen resources. Verified 2026-12-18.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago, ACS; shock chapter, chapter/page not verified. Verified 2026-12-18.
- S5: Burtis CA and Bruns DE (eds), 2015, Tietz Fundamentals of Clinical Chemistry and Molecular Diagnostics, 7th edition, Elsevier Saunders (ISBN 978-1-4557-4165-6), specimen collection and handling, lactate; chapter/page not verified. Verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C030 replaced the parent Entity, which was too wide for a definition admitting processes, states and populations, with Role (BCSO:0173) and attaches the bearer by bears role (BCSOR:110), so what this record had to state as role-like behaviour, one entity bearing the role in one act and not in another, is now the class's position in the table. The relation set has no "has observable property" link from a feature to its property, so that link is reached only through the observation act (BCSOR:074).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
