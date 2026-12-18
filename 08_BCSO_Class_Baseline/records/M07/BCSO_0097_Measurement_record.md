---
id: BCSO:0097
label: Measurement record
module: M07
parent: Observation record
constraints: A42, A43, A44, A45
predicates: none
links:
  - BCSOR:044 BCSO:0237 | follows: the record is written after the measurement act it reports
  - BCSOR:077 BCSO:0240 | has quantity kind: pressure, concentration, rate or ratio
  - BCSOR:078 BCSO:0241 | has quantity value: the number or category reported
  - BCSOR:080 BCSO:0243 | has scale: ratio, interval, ordinal or nominal interpretation
  - BCSOR:081 BCSO:0245 | has measurement uncertainty: procedure-linked uncertainty of the result
  - BCSOR:082 BCSO:0247 | has reference interval: the declared normal region for this method and population
---
# BCSO:0097 Measurement record

## 1. Identity
ID BCSO:0097, label Measurement record, module M07 Observation & Evidence, RC-3.0 parent Observation record.
RC-3.0 definition: "An observation record that reports a quantity value or category obtained by a declared measurement procedure, unit or scale, context, and uncertainty where applicable."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact, a subclass of Observation record BCSO:0096. The release parent fits and is itself a BCSO class. [authoring judgment]

## 3. Scope and distinctions
An instance reports a value with procedure and unit or scale: "arterial lactate 4.1 mmol/L, blood gas analyser, arterial sample, 14:12". An ordinal score with a declared scale (GCS 14) also counts.
- Observation record BCSO:0096: the parent; a free-text "skin cool and clammy" is an observation record but not a measurement record because it has no declared scale.
- Quantity value BCSO:0241: the value representation alone; the record adds procedure, time, context and provenance.
- Measurement act BCSO:0237: the process; the record is its result.
- Indicator BCSO:0099: a variable used as evidence; one measurement record may supply a value of an indicator.

## 4. Necessary conditions
- A quantity value or category (BCSOR:078).
- A unit, a declared unitless status, or a scale (A42).
- A declared procedure (A42, A44).
- A time of measurement, inherited from the parent class (A02). Without the unit, "4.1" cannot be compared with any threshold (A43).

## 5. Required attributes
- Parent attributes plus `quantity_kind` (BCSO:0240), `value` (BCSO:0241), `unit` (UCUM code) or `unitless: true`, `scale` (BCSO:0243), `procedure` (BCSO:0244), `specimen` or site where relevant, `device_ref` with calibration state (BCSO:0248), `measurement_uncertainty` (BCSO:0245) where applicable, `reference_interval` (BCSO:0247) with its population and method (A45), `detection_limit` (BCSO:0246) where applicable.

## 6. Connections
- is_a Observation record BCSO:0096 (release parent).
- follows (BCSOR:044) BCSO:0237 Measurement act: the record reports the act that produced it.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: amount-of-substance concentration for lactate, pressure for blood pressure.
- has quantity value (BCSOR:078) BCSO:0241 Quantity value: 4.1, with its unit.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: ratio for lactate, ordinal for GCS.
- has measurement uncertainty (BCSOR:081) BCSO:0245 Measurement uncertainty: the analyser's stated uncertainty, or the validation limits of a cuff device.
- has reference interval (BCSOR:082) BCSO:0247 Reference interval: lactate below about 2 mmol/L in adults at rest.

## 7. Domain profile bindings
In an HL7 FHIR R4 profile: Observation with valueQuantity coded in UCUM, and the observable coded in LOINC, for example 8867-4 heart rate, 8480-6 systolic blood pressure, 8462-4 diastolic blood pressure [S1, high] [S2, high].

## 8. Physiological exemplar
Trauma bay, 14:12: non-invasive blood pressure 96/72 mmHg by oscillometric cuff, left arm, supine; heart rate 118 beats/min by ECG; arterial lactate 4.1 mmol/L by blood gas analyser; shock index computed as 118/96 = 1.23. The pressure and lactate are measurement records; the shock index is a derived indicator that cites both [S3, moderate].

## 9. Failure and pathophysiology
Measurement records mislead when the unit is missing or wrong (lactate in mg/dL read as mmol/L differs by a factor of about 9), when the procedure is lost (an oscillometric cuff can read differently from an arterial line in shock and in arrhythmia), when the device is out of calibration, and when the reference interval belongs to a different population or method (A45) [S4, high] [authoring judgment].

## 10. Observables and measurement
Accuracy of a record is bounded by its procedure. A validated non-invasive blood pressure device must show a mean difference from reference of 5 mmHg or less with a standard deviation of 8 mmHg or less [S5, moderate]. Pulse oximeters are specified by an accuracy root-mean-square error over a declared saturation range [S6, moderate].

## 11. Temporal behaviour
A measurement record is a snapshot at its effective time; its usefulness falls as the measured state changes (BCSO:0110). Some values have pre-analytic time limits: a blood gas sample left at room temperature continues to produce lactate, so delay between sampling and analysis raises the reported value [S4, moderate].

## 12. Clinical reasoning use
Question: can this number be compared with that threshold? The error from ignoring the class is comparing values with different units, methods or populations, or comparing a cuff pressure with an arterial-line threshold as if they were the same quantity. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a measurement record is an information artifact; interventions act on the patient or device, not the record.

## 14. Non-biological realization
A calibrated pressure transducer reading in a process plant historian, stored with engineering unit, instrument tag, calibration date and stated accuracy. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A record m = (q, v, u, σ, P, t, κ, R) with quantity kind q, value v, unit u, standard uncertainty σ, procedure P, time t, context κ and reference interval R. Comparison m₁ ≤ m₂ is defined only if q₁ = q₂ and u₁ converts to u₂ by a validated factor (A43). Expanded uncertainty U = k·σ with coverage factor k [S7, high].

## 16. Parameters and ranges
- validated cuff device mean difference from reference | d_max | 5 or less | mmHg | [S5, moderate]
- validated cuff device standard deviation of differences | sd_max | 8 or less | mmHg | [S5, moderate]
- coverage factor for about 95 percent coverage | k | 2 | dimensionless | [S7, high]
- upper limit of normal arterial lactate | Lac_uln | about 2 | mmol/L | [S8, high]

## 17. Computational realization
A typed event in RT06 (event-sourced state store). RT04 (type and unit checker) enforces quantity kind and unit and refuses arithmetic across incompatible kinds or units (A43). RT05 (semantic validator) refuses a record with no procedure and attaches the reference interval only when its population and method match the context (A45). Derived values such as shock index are new records that cite their inputs. [authoring judgment]

## 18. Predicate roles
No release predicate names Measurement record. Predicates that test state against targets (P001 Viable, P002 Compensated) read their variables from measurement records through state estimation, so this class is an indirect input. [authoring judgment]

## 19. Executable check
`validate_measurement(m)` refuses a numeric value with no unit and no unitless flag, refuses a comparison between incompatible quantity kinds or units without a declared conversion, refuses a record with no procedure, and refuses a reference interval whose declared population or method does not match.

## 20. Falsifier
If two records with identical declared quantity kind, unit, procedure, time and context, taken on the same feature, routinely disagree by more than their declared uncertainties, the declared uncertainty or procedure is wrong.

## 21. Competency questions
- What quantity, unit, procedure and device produced this value?
- Can this value be compared with that threshold, and under what conversion?
- Which reference interval applies to this patient and method?

## 22. Axiom bindings
- A42 Measurement determinacy: kind, value, unit, procedure, time and context are required.
- A43 Unit compatibility: comparison and arithmetic need compatible kinds and units.
- A44 Procedure dependence: cuff versus arterial line changes the result, so the procedure is kept.
- A45 Reference contextuality: the reference interval names its population and method.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (v4.0.1), 2019, Observation resource and vital signs profile.
- S2: Regenstrief Institute, LOINC version 2.83, codes 8867-4 Heart rate, 8480-6 Systolic blood pressure and 8462-4 Diastolic blood pressure, all status ACTIVE (checked against the LOINC 2.83 code system on the HL7 terminology server tx.fhir.org); verified 2026-12-18.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: Burtis CA and Bruns DE (eds), 2014, Tietz Fundamentals of Clinical Chemistry and Molecular Diagnostics, 7th edition, Elsevier Saunders, St Louis; pre-analytical variables and lactate (chapter/page not verified); verified 2026-12-18.
- S5: Stergiou GS et al., 2018, A universal standard for the validation of blood pressure measuring devices: AAMI/ESH/ISO collaboration statement, Hypertension 71(3):368 to 374.
- S6: ISO 80601-2-61:2017, Medical electrical equipment, Part 2-61: Particular requirements for basic safety and essential performance of pulse oximeter equipment, 2nd edition, ISO/IEC, published 2017-12 (clause not verified); verified 2026-12-18.
- S7: JCGM 100:2008, Evaluation of measurement data: Guide to the expression of uncertainty in measurement (GUM), section 6.
- S8: Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18):1726 to 1734.

## 24. Known gaps and limitations
There is no release relation from a measurement record to its unit: BCSOR:079 has unit takes a quantity value or state variable as domain, so the unit rides on the quantity value. There is no release relation from record to procedure (BCSOR:076 starts at the act) or to detection limit. Derived indicators such as shock index have no frozen "derived from" relation to their input records.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
