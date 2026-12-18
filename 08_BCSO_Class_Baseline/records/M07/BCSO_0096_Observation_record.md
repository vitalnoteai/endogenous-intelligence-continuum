---
id: BCSO:0096
label: Observation record
module: M07
parent: Information content entity
constraints: A02, A13, A41
predicates: none
links:
  - BCSOR:044 BCSO:0236 | follows: the record is written after the observation act it reports
  - BCSOR:031 BCSO:0109 | has provenance: who observed, how, when, and what was done to the data
  - BCSOR:032 BCSO:0104 | has uncertainty: the reported result carries declared or inherited uncertainty
---
# BCSO:0096 Observation record

## 1. Identity
ID BCSO:0096, label Observation record, module M07 Observation & Evidence, RC-3.0 parent Information content entity.
RC-3.0 definition: "An information artifact recording or asserting the result, context, provenance, and interpretation of an observation act."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact. Parent Information content entity fits. It is about an observation act and, through it, about a feature of interest; it is neither of them (A41). [authoring judgment]

## 3. Scope and distinctions
An instance is one recorded result of one observation act with its context: "capillary refill 4 s, central, room temperature 22 C, examiner RN, 14:05". Qualitative and quantitative results both count.
- Observation act BCSO:0236: the process of observing. Test: does it have duration and a performer? The act does; the record has an author and a timestamp.
- Measurement record BCSO:0097: the subclass that reports a quantity value or category from a declared procedure with unit or scale.
- Manifestation BCSO:0095: what was observed in the world.
- Finding BCSO:0098: an interpreted observation judged relevant; an observation record may contain an interpretation but is not a finding until relevance is judged.
- Evidence item BCSO:0100: an observation record becomes evidence only when offered for or against a proposition.
- Clinical documentation BCSO:0196: the wider note or chart that contains records.

## 4. Necessary conditions
- It reports the result of an identifiable observation act (A41).
- It carries a time or interval for the observation (A02).
- It carries enough provenance to say who or what observed and by what method (A13). Remove any of these and it is an unattributed assertion, not an observation record.

## 5. Required attributes
- `act_ref` (BCSO:0236), `feature_of_interest` (BCSO:0238), `observable_property` (BCSO:0239), `result` (value, category or text), `effective_time` (when observed), `issued_time` (when recorded), `performer`, `method`, `context`, `interpretation` (optional), `status` (preliminary, final, amended, entered in error), `provenance_ref` (BCSO:0109), `uncertainty_ref` or an explicit none-declared flag.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- follows (BCSOR:044) BCSO:0236 Observation act: the record is produced by and after the act; Observation act has result (BCSOR:075) on its own record.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: origin, method, custody and time.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the result's declared or inherited uncertainty.
- Incoming: Outcome realization BCSO:0233 is recorded in (BCSOR:060) this class; Manifestation BCSO:0095 is recorded in it. Measurement record BCSO:0097 is its subclass.

## 7. Domain profile bindings
In an HL7 FHIR R4 profile the clean match is the Observation resource, whose effective[x], issued, performer, method, status, interpretation and value[x] elements carry the required attributes [S1, high].

## 8. Physiological exemplar
In the emergency department at 14:05, a nurse records for a trauma patient: heart rate 118 beats/min by ECG monitor, capillary refill 4 s at the sternum, skin cool and pale, patient anxious. Each is a separate observation record; together they describe an ATLS class II to III pattern but do not themselves assert the class [S2, high].

## 9. Failure and pathophysiology
Records fail when the effective time is replaced by the documentation time (vital signs charted in a batch an hour later appear simultaneous), when the method is omitted (cuff versus arterial line), when a copied-forward value appears as a new observation, and when an "entered in error" correction is lost so the wrong value persists downstream [authoring judgment]. In FHIR terms the distinction between effective and issued time and the status element exist to prevent these errors [S1, high].

## 10. Observables and measurement
The record is the result of measurement, not itself measured. Its own quality can be audited: completeness of required elements, lag between effective and issued time (minutes), and amendment rate [authoring judgment].

## 11. Temporal behaviour
A record is created once and should be immutable; corrections create a new version or an amendment with its own provenance, leaving the original reconstructable (A26) [authoring judgment]. Its relevance decays with the freshness of the result it carries (BCSO:0110).

## 12. Clinical reasoning use
Question: what exactly was observed, by whom, how and when? The error from ignoring the class is treating a charted value as the patient's state (A03), or treating two records as independent when one was copied from the other. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an observation record is an information artifact, and no drug or clinical intervention acts on it.

## 14. Non-biological realization
A telemetry sample in a time-series database carrying device ID, timestamp, sensor method and calibration tag. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A tuple r = (a, f, p, v, t_eff, t_iss, π, κ, s, u) with act a, feature of interest f, property p, result v, effective and issued times, provenance π, context κ, status s and uncertainty u; constraint t_eff ≤ t_iss. A record set is append-only: corrections add r' with r'.supersedes = r. [authoring judgment]

## 16. Parameters and ranges
Not warranted: an observation record has structure, not physiological parameters; numeric limits belong to its measurement or freshness classes.

## 17. Computational realization
An immutable event in RT06 (event-sourced state store). RT04 (type and unit checker) validates the result type; RT05 (semantic validator) refuses records without act, time or provenance and keeps record and state distinct, so a state estimate cites records rather than copying them. Amendments are new events, so RT12 can replay the history. [authoring judgment]

## 18. Predicate roles
No release predicate names Observation record. P006 EvidenceSufficient inspects freshness, provenance and integrity of evidence, which for observations is read from these records, so the class is an indirect input. [authoring judgment]

## 19. Executable check
`validate_observation_record(r)` refuses a record with no act reference, no effective time, an effective time after the issued time, or no performer or method; it refuses to overwrite a final record in place and requires an amendment event instead.

## 20. Falsifier
If two independent reviewers given the same record set could not reconstruct who observed, how and when for a material record, the record as specified does not carry what the definition requires.

## 21. Competency questions
- When was this observed, as distinct from when it was charted?
- What method and performer produced this result?
- Has this record been amended, and what did it say before?

## 22. Axiom bindings
- A02 State-time binding: the record carries the time of the observation, without which the state it informs cannot be indexed.
- A13 Provenance requirement: records used for high-consequence inference must carry origin, method, time and transformation.
- A41 Observation act/result separation: the record is distinct from the act that produced it and from the feature observed.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (v4.0.1), 2019, Observation resource (hl7.org/fhir/R4/observation.html).
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
The definition bundles "interpretation" into the record, which blurs the boundary with Finding BCSO:0098 (whose release parent is "Observation", not this class). The release relation set has no "derived from" or "result of" relation from record to act; BCSOR:075 points act to record only, so this record uses BCSOR:044 follows as the nearest outgoing link.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
