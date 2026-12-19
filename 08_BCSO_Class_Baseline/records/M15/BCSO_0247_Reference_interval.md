---
id: BCSO:0247
label: Reference interval
module: M15
parent: Information content entity
constraints: A31, A45, A53
predicates: none
links:
  - BCSOR:066 BCSO:0213 | has boundary condition: the interval holds only for its reference population, method and state
  - BCSOR:031 BCSO:0109 | the interval carries provenance from the study that derived it
  - BCSOR:068 BCSO:0209 | valid in domain profile: the interval is declared for use within a named profile
---
# BCSO:0247 Reference interval

## 1. Identity
ID BCSO:0247, label Reference interval, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A context-dependent interval or region used to interpret a measurement relative to a declared reference population, state, or operating regime."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a declared region of values, with its reference population and method. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the central 95 percent of a measured quantity in a defined healthy reference population with a defined method: haemoglobin in adult women, lactate at rest, resting heart rate in adults.
- Target range BCSO:0019: where a regulated variable should be held; a target is normative, a reference interval is descriptive of a population. The M02 record of Target range already distinguishes the two.
- Decision threshold BCSO:0130: a value at which action changes, chosen by consequence (transfusion at haemoglobin 7 g/dL); it need not coincide with any reference limit.
- Viability envelope BCSO:0020: the region compatible with continued function; far wider than a reference interval.
- Detection limit BCSO:0246: a property of the procedure, not of a population.

## 4. Necessary conditions
- A declared reference population, state or operating regime (A45). An interval with no reference group is not an instance.
- A declared method or procedure, because limits are method-dependent.
- A declared coverage (for example central 95 percent) and derivation method.

## 5. Required attributes
- `observable_property_ref`, `lower`, `upper`, `unit`, `reference_population` (age, sex, state), `procedure_ref`, `coverage`, `derivation` (nonparametric, parametric, transferred, verified), `sample_size`, `source_ref`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: an adult resting interval does not hold in pregnancy, at altitude, in children, or during exercise.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: the derivation study, population and method.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: the laboratory's interval is declared for its own method and local population.
- Incoming: State variable BCSO:0017 and Observable property BCSO:0239 have reference intervals (BCSOR:082); Target range BCSO:0019 maps to it (BCSOR:064) as a contrast.

## 7. Domain profile bindings
CLSI EP28 defines how laboratories establish, transfer and verify reference intervals [S1, high]. In FHIR, Observation.referenceRange carries low, high, type, appliesTo and age, which matches this class within a clinical profile [S2, high].

## 8. Physiological exemplar
In the haemorrhage case, arterial lactate in healthy resting adults usually lies below about 2 mmol/L, and 2 mmol/L is the threshold used in the Sepsis-3 septic shock definition [S3, high]. Haemoglobin reference intervals differ by sex, method and laboratory; commonly quoted adult intervals are roughly 13.5 to 17.5 g/dL in men and 12 to 15.5 g/dL in women, but each laboratory's own interval governs [authoring judgment]. In acute haemorrhage a haemoglobin within the reference interval does not exclude major blood loss, because concentration falls only as plasma volume is restored [S5, high].

## 9. Failure and pathophysiology
Reasoning fails when "within reference interval" is read as "healthy" or "no problem" (A08), when an interval from one population or method is applied to another (A45), and when a reference limit is used as a decision threshold without consequence analysis. By construction, 5 percent of healthy people fall outside a central 95 percent interval [S1, high].

## 10. Observables and measurement
Derived from measurements in a reference sample of at least 120 individuals for nonparametric estimation, or transferred and verified with about 20 local individuals [S1, high].

## 11. Temporal behaviour
Stable for a method and population; revised on method change. Within an individual, values vary less than across the population, so a change within the reference interval can still be significant for that person [S1, high] [authoring judgment].

## 12. Clinical reasoning use
Question: is this value unusual for someone like this patient, measured this way? Ignoring the reference context leads to the false reassurance of a "normal" haemoglobin in early haemorrhage and to misclassifying children or pregnant women with adult intervals. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: interventions are triggered by decision thresholds and targets, not by reference intervals, which describe populations.

## 14. Non-biological realization
A baseline band for a server's normal CPU load under a declared workload regime, used by an anomaly detector [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
For a reference population R and procedure π, the central (1 − α) reference interval for property X is [q_α/2, q_1−α/2] of the distribution of X measured by π in R; nonparametrically, the order statistics at ranks (n + 1)·α/2 and (n + 1)·(1 − α/2) [S1, high].

## 16. Parameters and ranges
- coverage of a conventional reference interval | 1 − α | 95 | percent central | [S1, high]
- minimum reference sample for nonparametric derivation | n_ref | 120 | individuals | [S1, high]
- resting arterial lactate upper reference limit, adult | lac_URL | about 2 | mmol/L | [S3, high]

## 17. Computational realization
A `ReferenceInterval` object selected by RT03 (ontology and profile resolver) using the patient's attributes and the result's procedure. RT05 (semantic validator) refuses interpretation flags ("high", "low") when no interval matches the population and method (A45), and refuses use of a reference interval as a decision threshold unless the profile declares it so. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a reference interval as an argument; predicates use targets, viability envelopes and thresholds instead.

## 19. Executable check
`flag(value, intervals, patient, procedure)` returns high, low, within, or UNKNOWN. It refuses to flag when no interval matches the patient's population and the result's method, and refuses an interval with no reference population.

## 20. Falsifier
If population-specific and method-specific intervals never changed interpretation compared with one generic interval, the contextual attributes required here would not be needed for that profile.

## 21. Competency questions
- Which reference population and method does this interval come from?
- Does a haemoglobin within the reference interval exclude significant bleeding here?
- Is this interval being used as a decision threshold?

## 22. Axiom bindings
- A31 Boundary-condition obligation: an interval states the population and conditions it is valid for.
- A45 Reference contextuality: intervals identify population, regime and method.
- A53 Scale binding: a population-level interval is applied to an individual only with care, since individual variation is narrower.

## 23. Source register
- S1: Clinical and Laboratory Standards Institute, 2010, EP28-A3c Defining, establishing, and verifying reference intervals in the clinical laboratory, 3rd edition.
- S2: HL7 International, FHIR Release 4 (v4.0.1, 2019), Observation resource, Observation.referenceRange element. Verified 2026-12-18.
- S3: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago, ACS; shock chapter, chapter/page not verified. Verified 2026-12-18.

## 24. Known gaps and limitations
The release definition widens the class to "operating regime" and "state", which admits engineering baselines and condition-specific bands; this record keeps the population reading primary. The Sepsis-3 lactate threshold is a decision criterion, used here only as an approximate upper reference value; exact upper limits are laboratory-specific. The relation set has no relation from an interval to the reference population as a class, so the population is an attribute.
Source check 2026-12-18: former S4 (Tietz reference information tables) removed because the haemoglobin intervals could not be checked against the cited table; the intervals are now marked authoring judgment and S4 is left unused.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
