---
id: BCSO:0243
label: Measurement scale
module: M15
parent: Information content entity
constraints: A34, A54
predicates: none
links:
  - BCSOR:066 BCSO:0213 | has boundary condition: the scale type limits which operations and statistics are meaningful
  - BCSOR:095 BCSO:0277 | aggregated by: a composite score scale is built from item scores by a declared aggregation rule
---
# BCSO:0243 Measurement scale

## 1. Identity
ID BCSO:0243, label Measurement scale, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A nominal, ordinal, interval, ratio, score, or other declared scale governing interpretation of a measurement result."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a specification of values and the operations allowed on them. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a scale type plus, where needed, its value set: the ratio scale of arterial pressure, the interval scale of temperature in degrees Celsius, the ordinal ATLS haemorrhage classes I to IV, the GCS score 3 to 15, the nominal blood group.
- Unit of measure BCSO:0242: needed only on interval and ratio scales; ordinal and nominal scales have no units.
- Quantity kind BCSO:0240: fixes dimension; the scale fixes the operations allowed.
- Reference interval BCSO:0247: a region on a scale used to interpret a value.
- Score: a composite of item values (GCS = eye + verbal + motor). It is ordinal unless validated as interval; equal steps are not guaranteed [S1, high] [S2, high].

## 4. Necessary conditions
- A declared scale type (nominal, ordinal, interval, ratio, or a declared composite).
- A value set or value domain.
- For composite scores, the item scales and the aggregation rule.

## 5. Required attributes
- `scale_type`, `value_domain`, `permitted_operations[]`, `item_scales[]` and `aggregation_rule_ref` for composites, `external_ref` (LOINC answer list or instrument reference).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: on an ordinal scale, means and differences are not meaningful; a two-point GCS change at 13 is not the same as at 5.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: GCS sums eye (1 to 4), verbal (1 to 5) and motor (1 to 6).
- Incoming: Utilization BCSO:0054, Quantity kind BCSO:0240 and Quantity value BCSO:0241 have a scale.

## 7. Domain profile bindings
LOINC records a scale type for each observable (Qn quantitative, Ord ordinal, Nom nominal, Nar narrative), a clean match for this class within a laboratory or clinical profile [S3, high].

## 8. Physiological exemplar
ATLS classifies haemorrhage into four ordinal classes by estimated blood loss (under 15, 15 to 30, 30 to 40, over 40 percent) with associated changes in heart rate, pressure and mental state [S4, high]. GCS ranges from 3 to 15; the same total can arise from different item combinations, which is why the components are reported alongside the sum [S2, high]. Lactate and pressure are ratio-scale quantities: zero means none, and ratios are meaningful.

## 9. Failure and pathophysiology
Reasoning fails when ordinal values are treated as ratio: averaging ATLS classes across patients, or reading a GCS fall from 14 to 12 as "the same" deterioration as from 8 to 6 [S1, high] [authoring judgment]. Treating temperature in Celsius as a ratio scale (20 degC "twice" 10 degC) is the classic interval-scale error [S1, high].

## 10. Observables and measurement
Not observed; declared per observable and checked against the operations a program applies [S3, high].

## 11. Temporal behaviour
Not warranted: a measurement scale is a static specification whose type does not change with time or with the system's state.

## 12. Clinical reasoning use
Question: which comparisons and statistics are meaningful for this value? Ignoring it leads to arithmetic on ordinal scores and to thresholds on composite scores that hide which component changed. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a scale is an interpretive specification, and no drug or treatment acts on it.

## 14. Non-biological realization
Severity levels in an incident management system (SEV1 to SEV4) are ordinal; CPU temperature in kelvin is ratio [S1, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
Following Stevens, a scale is defined by its admissible transformations: nominal, any one-to-one map; ordinal, any strictly increasing map; interval, x' = a·x + b with a > 0; ratio, x' = a·x with a > 0 [S1, high]. A statistic is meaningful on a scale only if its conclusions are invariant under that scale's admissible transformations.

## 16. Parameters and ranges
- GCS eye, verbal and motor item ranges | GCS_E, GCS_V, GCS_M | 1 to 4, 1 to 5, 1 to 6 | ordinal points | [S2, high]
- ATLS class II estimated blood loss | L_II | 15 to 30 | percent of blood volume | [S4, high]

## 17. Computational realization
A `Scale` descriptor attached to each observable by RT03 (ontology and profile resolver). RT04 (type and unit checker) refuses operations not permitted by the scale type, such as means of ordinal values. RT05 (semantic validator) requires composite scores to carry their item values. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a scale as an argument; scales constrain the values predicates read.

## 19. Executable check
`permitted(op, scale)` refuses mean or difference on an ordinal scale, refuses ratios on an interval scale, and refuses a composite score with no item values when the profile requires components.

## 20. Falsifier
If treating a validated clinical score as interval (averaging, differencing) never led to a different decision than treating it as ordinal, the operation restrictions in this record would be unnecessary for that score.

## 21. Competency questions
- Can these ATLS classes be averaged?
- Which component of GCS changed?
- Is this score validated as interval or only ordinal?

## 22. Axiom bindings
- A34 Semantic determinacy: a computable profile defines value domains for deterministic validation.
- A54 Aggregation transparency: composite scores declare their aggregation rule and keep the components that the sum hides.

## 23. Source register
- S1: Stevens SS, 1946, On the theory of scales of measurement, Science 103(2684):677 to 680.
- S2: Teasdale G and Jennett B, 1974, Assessment of coma and impaired consciousness: a practical scale, Lancet 2(7872):81 to 84.
- S3: Regenstrief Institute, LOINC Users' Guide, online edition at loinc.org (section "Major parts of a LOINC term"); release version not pinned, scale type axis. Verified 2026-12-18.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago, ACS; shock chapter, classes of haemorrhage; chapter/page not verified. Verified 2026-12-18.

## 24. Known gaps and limitations
The release definition lists "score" beside nominal, ordinal, interval and ratio, as if it were a fifth type; a score is a composite whose type must still be declared. BCSOR:095 is declared for lower-scale elements and aggregation rules; using it for item-to-score aggregation is a stretch of the multiscale family. Original GCS has the verbal item untestable in intubated patients, which a scale descriptor must allow.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
