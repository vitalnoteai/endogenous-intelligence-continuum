---
id: BCSO:0241
label: Quantity value
module: M15
parent: Information content entity
constraints: A12, A42, A43
predicates: none
links:
  - BCSOR:077 BCSO:0240 | has quantity kind: each value is of a declared quantity kind
  - BCSOR:079 BCSO:0242 | has unit: a numerical value is expressed in a unit
  - BCSOR:080 BCSO:0243 | has scale: a categorical or score value is read on a declared scale
  - BCSOR:032 BCSO:0245 | the value carries a measurement uncertainty
  - BCSOR:031 BCSO:0109 | the value carries provenance back to its act and procedure
---
# BCSO:0241 Quantity value

## 1. Identity
ID BCSO:0241, label Quantity value, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A numerical or categorical value associated with a quantity kind, unit or scale, uncertainty, and context."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a number or category together with what it means. Parent fits. A bare number is not an instance. [authoring judgment]

## 3. Scope and distinctions
An instance is "lactate 4.8 mmol/L, expanded uncertainty 0.2 mmol/L (k = 2), arterial whole blood, 10:42", or "ATLS class III", or "GCS 13 (E3 V4 M6)".
- Measurement record BCSO:0097: the record that holds the value along with act, procedure, feature and provenance; the value is one part.
- Unit of measure BCSO:0242: the unit alone.
- Observable property BCSO:0239: the property, which has many values over time.
- Reference interval BCSO:0247: a range of values used for interpretation, not a value of the patient.
- Censored values: "below 0.3 mmol/L" is a value with a censoring status, not a number 0.3 and not missing (A12).

## 4. Necessary conditions
- A numerical value or a category from a declared value set.
- A quantity kind and a unit or scale, or a declared unitless status. Remove the unit and "4.8" is meaningless.
- Context: the feature, time and procedure, held directly or inherited from the record.

## 5. Required attributes
- `value` (number, category, or censored bound), `censoring` (none, below, above), `quantity_kind_ref`, `unit_ref` or `scale_ref`, `uncertainty_ref`, `time`, `provenance_ref`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: substance concentration.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: mmol/L.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: ratio for lactate, ordinal for ATLS class and GCS.
- has uncertainty (BCSOR:032) BCSO:0245 Measurement uncertainty: the stated uncertainty of the lactate result.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: which act, analyser and procedure produced it.
- Incoming: Measurement record BCSO:0097 has quantity value (BCSOR:078), expected from M07.

## 7. Domain profile bindings
FHIR Quantity (value, comparator, unit, system, code) is a clean match, with UCUM as the unit system; the comparator field carries censoring ("<", ">") [S1, high] [S2, high]. VIM "quantity value" is the metrological alignment [S3, high].

## 8. Physiological exemplar
In a bleeding patient: heart rate 124 per minute, systolic pressure 88 mmHg, lactate 4.8 mmol/L, haemoglobin 9.1 g/dL, GCS 13, ATLS class III. Class III is defined in ATLS by an estimated loss of 30 to 40 percent of blood volume with tachycardia, hypotension and altered mental state [S4, high]. The ATLS class is a categorical value; it can be ordered but not averaged.

## 9. Failure and pathophysiology
Failures: unit loss in transmission (a haemoglobin of 91 g/L read as 91 g/dL), censored values coerced to their bound, uncertainty dropped so that a change of 0.2 mmol/L in lactate is read as a trend, and categorical values averaged [authoring judgment]. Silently collapsing a missing or censored value into normal violates A12. [authoring judgment]

## 10. Observables and measurement
Produced by measurement acts (BCSO:0237); its uncertainty comes from the procedure's uncertainty budget [S3, high].

## 11. Temporal behaviour
A value is fixed once recorded; it is time-indexed to its phenomenon time and loses decision relevance as it ages (freshness, BCSO:0110). [authoring judgment]

## 12. Clinical reasoning use
Question: what exactly does this number say, in which unit, with what uncertainty? Ignoring it leads to unit errors, to over-reading changes smaller than the uncertainty, and to treating "lactate < 0.3" as "lactate 0.3". [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a quantity value is a representation and is not acted on by drugs or treatments.

## 14. Non-biological realization
A stored sensor reading "21.4 degC ± 0.3 K" in a building management system, or a latency sample "212 ms" with its unit [S2, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
q = (v, c, k, u, U, t), with value v ∈ ℝ or v ∈ C (categorical set), censoring c ∈ {none, <, >}, kind k, unit or scale u, uncertainty U, time t. Conversion between units of the same kind is v' = a·v + b with declared a, b (b non-zero only for interval scales such as degrees Celsius to kelvin).

## 16. Parameters and ranges
- ATLS class III estimated blood loss | L_III | 30 to 40 | percent of blood volume | [S4, high]
- conversion of haemoglobin mass to monomer substance concentration | f_Hb | about 0.62 | mmol/L per g/dL | [authoring judgment]

## 17. Computational realization
A typed `QuantityValue` struct as in field 5, stored inside measurement records in RT06 (event-sourced state store). RT04 (type and unit checker) refuses values without kind and unit or scale, and refuses arithmetic on ordinal values. RT05 (semantic validator) refuses coercion of censored or missing values into numbers or normals (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a quantity value directly; predicates read state variables and evidence whose values are of this class.

## 19. Executable check
`validate_value(q)` refuses a number with no unit and no declared unitless status, refuses a categorical value outside its value set, refuses a censored value stored as an exact number, and refuses a mean of ordinal categories.

## 20. Falsifier
If decisions made from bare numbers (no unit, no uncertainty, no censoring flag) showed no excess of unit errors or misread trends compared with typed values, the attributes required here would not earn their place.

## 21. Competency questions
- In which unit, and with what uncertainty, was this value reported?
- Is this value exact or censored?
- Is a change from 4.8 to 4.6 mmol/L larger than the measurement uncertainty?

## 22. Axiom bindings
- A12 Uncertainty explicitness: missing, censored and uncertain values are not collapsed into normal.
- A42 Measurement determinacy: kind, value, unit, procedure, time and context are present or inherited.
- A43 Unit compatibility: values are compared only in compatible units or through validated conversion.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (v4.0.1, 2019), Quantity data type. Verified 2026-12-18.
- S2: Schadow G and McDonald CJ, The Unified Code for Units of Measure (UCUM), Regenstrief Institute and the UCUM Organization, ucum.org (specification version not verified). Verified 2026-12-18.
- S3: JCGM 200:2012, International vocabulary of metrology, basic and general concepts and associated terms (VIM), 3rd edition, entry 1.19 quantity value. Verified 2026-12-18.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago, ACS; shock chapter, classes of haemorrhage; chapter/page not verified. Verified 2026-12-18.

## 24. Known gaps and limitations
The release definition puts "uncertainty" inside the value; in practice many recorded clinical values carry no uncertainty statement, so the profile must allow an inherited, procedure-level uncertainty. The definition calls a category a "quantity value", which stretches VIM, where nominal properties have no magnitude. The haemoglobin conversion factor in field 16 rests on the monomer molar mass and should be confirmed against a laboratory reference.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
