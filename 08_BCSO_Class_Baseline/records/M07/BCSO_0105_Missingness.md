---
id: BCSO:0105
label: Missingness
module: M07
parent: Information content entity
constraints: A12
predicates: P016
links:
  - BCSOR:032 BCSO:0104 | has uncertainty: missing information is a declared source of uncertainty
  - BCSOR:031 BCSO:0109 | has provenance: who noted the gap, when, and the reason the information is absent
  - BCSOR:060 BCSO:0096 | missingness is entered explicitly in the observation record, not left as a blank
---
# BCSO:0105 Missingness

## 1. Identity
ID BCSO:0105, label Missingness, module M07 Observation & Evidence, RC-3.0 parent Information content entity.
RC-3.0 definition: "Representation that expected or potentially relevant information is unavailable, uncollected, inaccessible, or absent from the record."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a positive statement that something is absent. Parent fits. The class exists so that absence is represented rather than implied by a blank. [authoring judgment]

## 3. Scope and distinctions
An instance names the expected item and the reason it is absent: "FAST not performed, patient sent directly to theatre"; "lactate not available, analyser fault"; "allergy history unobtainable, patient intubated".
- Absent finding (a Finding BCSO:0098 with presence = absent): the item was sought and found negative. Missingness means it was not obtained. Test: was the observation made?
- Uncertainty BCSO:0104: the representation of incomplete confidence; missingness is one source of it.
- Evidence conflict BCSO:0106: items present but inconsistent.
- Data-generating process BCSO:0112: the process whose selection mechanism produces missingness patterns.

## 4. Necessary conditions
- A named expected or relevant item (from a protocol, an evidence policy or a reasoning task).
- A declaration that the item is not available.
- Ideally a reason; a missingness entry without a reason is permitted but weak.

## 5. Required attributes
- `expected_item` (what is missing), `context_ref` (task, protocol or evidence set), `reason` (not done, unavailable, inaccessible, unknown, declined, not applicable), `mechanism_class` (MCAR, MAR, MNAR, or unknown), `noted_by`, `time` (A02), `expected_by` (deadline, where relevant).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: a missing lactate widens uncertainty about perfusion.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: who recorded the gap and why.
- recorded in (BCSOR:060) BCSO:0096 Observation record: the gap is a coded entry (FHIR dataAbsentReason), not an empty field.
- Incoming: Evidence sufficiency BCSO:0103 is moderated by it; Data-generating process BCSO:0112 contributes to it.

## 7. Domain profile bindings
In an HL7 FHIR R4 profile, Observation.dataAbsentReason with the DataAbsentReason code system (for example unknown, asked-unknown, not-performed, error) is a clean match [S1, high].

## 8. Physiological exemplar
A trauma patient goes straight from the ambulance bay to theatre: no FAST, no lactate, no pelvic radiograph. Each is declared missing with reason "not performed, time-critical transfer"; the ABC score is then computed from the items present and marked as incomplete rather than as negative for the FAST item [S2, moderate] [authoring judgment].

## 9. Failure and pathophysiology
The core failure is collapsing missing into normal or negative: an untested lactate counted as normal, an unperformed FAST counted as negative (A12) [authoring judgment]. In electronic health records, whether and when a test was ordered carries information about the patient's condition, so missingness is often not at random [S3, moderate]. Complete-case analysis under data missing not at random gives biased estimates [S4, high].

## 10. Observables and measurement
Missingness is detected by comparing what was expected (protocol, evidence policy) with what is present; it is summarised as a fraction of expected items and by pattern [S4, high].

## 11. Temporal behaviour
Missingness is time-bound: an item missing at 14:15 may be available at 14:40. Entries should close when the item arrives or when it is declared no longer needed. [authoring judgment]

## 12. Clinical reasoning use
Question: what should we know but do not, and does it matter for the decision? The error from ignoring the class is the silent blank, read downstream as normal. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: missingness is a representation of absent information, and no drug or procedure acts on it.

## 14. Non-biological realization
A null-flavoured reading in a sensor stream marking a dropped packet rather than a zero value. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A missingness indicator R_j = 1 if item j is observed, 0 if not. Mechanism classes by Rubin: MCAR, P(R | Y) = P(R); MAR, P(R | Y_obs, Y_mis) = P(R | Y_obs); MNAR, dependence on Y_mis remains [S4, high].

## 16. Parameters and ranges
Not warranted: there is no universal numeric range for missingness; acceptable missing fractions are task-specific profile settings.

## 17. Computational realization
A typed `Missing` value in RT06 (event-sourced state store), distinct from null, zero and negative. RT04 (type and unit checker) refuses arithmetic on it. RT05 (semantic validator) propagates it as UNKNOWN through predicates. RT11 (monitor) can raise an obligation when a required item stays missing past its deadline. [authoring judgment]

## 18. Predicate roles
- P016 SafeAbstentionRequired(Z_t, action, Profile): required evidence that is missing makes the term UNKNOWN, which triggers abstention or escalation without a safe exception [S5, high]. The release source basis of P016 names BCSO:0174 and BCSO:0181, so this binding is by role.
- P006 EvidenceSufficient cannot return TRUE while a required item is missing (see BCSO:0101). [authoring judgment]

## 19. Executable check
`validate_missing(m)` refuses a missingness entry with no expected item, and the evaluator refuses to treat a missing value as normal, negative or zero in any predicate or score.

## 20. Falsifier
If decisions taken with missing items declared explicitly were no different in error rate from decisions where missing items were left blank, the class adds nothing for that task.

## 21. Competency questions
- Which expected items are missing, and why?
- Is the missingness likely to depend on the patient's condition (not at random)?
- Does a missing item block a decision, or is it decision-irrelevant?

## 22. Axiom bindings
- A12 Uncertainty explicitness: missing is not silently collapsed into false or normal.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (v4.0.1), 2019, Observation.dataAbsentReason and DataAbsentReason code system.
- S2: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)? Journal of Trauma 66(2):346 to 352.
- S3: Agniel D, Kohane IS and Weber GM, 2018, Biases in electronic health record data due to processes within the healthcare system: retrospective observational study, BMJ 361:k1479.
- S4: Little RJA and Rubin DB, 2019, Statistical Analysis with Missing Data, 3rd edition, Wiley, Hoboken NJ, doi:10.1002/9781119482260; chapter 1, Introduction, pp. 1 to 28; verified 2026-12-18.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006 and P016.

## 24. Known gaps and limitations
The definition covers "potentially relevant" information, which is open-ended; a profile must bound what is expected, or every record is infinitely incomplete. The RC-2.2 core, carried into RC-3.0 has no class for missingness mechanism (MCAR, MAR, MNAR); it appears as an attribute. Selection mechanism BCSO:0258 is the nearest class but is about selection into a sample.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
