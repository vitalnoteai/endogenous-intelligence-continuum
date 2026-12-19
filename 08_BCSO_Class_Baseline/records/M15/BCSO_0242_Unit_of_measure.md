---
id: BCSO:0242
label: Unit of measure
module: M15
parent: Information content entity
constraints: A27, A34, A43
predicates: none
links:
  - BCSOR:077 BCSO:0240 | has quantity kind: each unit belongs to one quantity kind
  - BCSOR:068 BCSO:0209 | valid in domain profile: the profile declares which unit vocabulary and which units are admissible
---
# BCSO:0242 Unit of measure

## 1. Identity
ID BCSO:0242, label Unit of measure, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A standardized unit used to express a quantity value, preferably reused from an external unit vocabulary."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a reference quantity by convention. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is mmHg, kPa, mmol/L, g/dL, g/L, /min, mL/kg/h, s.
- Quantity kind BCSO:0240: the kind a unit belongs to; mmHg and kPa share the kind pressure.
- Measurement scale BCSO:0243: governs interpretation; ordinal scores have scales but no units.
- Quantity value BCSO:0241: a number expressed in a unit.
- Annotated units: UCUM permits annotations in braces (for example {beats}/min); the annotation carries no dimensional meaning and must not be used to distinguish kinds [S1, high].

## 4. Necessary conditions
- A defined magnitude relative to a coherent unit of its kind, or a definition as a base or derived unit.
- Membership in one quantity kind.
- A code in a declared unit vocabulary, preferably UCUM (A27).

## 5. Required attributes
- `ucum_code`, `display`, `quantity_kind_ref`, `conversion_to_coherent` (factor and offset).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: mm[Hg] belongs to pressure.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: the emergency profile admits mmHg for arterial pressure and both g/dL and g/L for haemoglobin, with declared conversions.
- Incoming: Capacity BCSO:0048, State variable BCSO:0017, Target range BCSO:0019 and Quantity value BCSO:0241 have units; Quantity kind BCSO:0240 admits units.

## 7. Domain profile bindings
UCUM is the standard unit code system in HL7 FHIR and LOINC, with codes such as mm[Hg], mmol/L, g/dL and /min [S1, high] [S2, high]. The SI Brochure defines the coherent SI units; its 8th edition lists the millimetre of mercury among other non-SI units, with its value in pascals [S3, high].

## 8. Physiological exemplar
Arterial pressure is reported in mmHg in most clinical settings and in kPa in some; 1 kPa is about 7.5 mmHg [S3, high]. In the arterial line, a 10 cm height error of the transducer relative to the heart corresponds to about 7.4 mmHg, because 1 mmHg equals about 1.36 cmH2O [S4, high]. Haemoglobin is reported in g/dL in some countries and in g/L in others, a factor of 10 [S2, high].

## 9. Failure and pathophysiology
Unit errors cause dosing and interpretation errors: a haemoglobin of 90 g/L read as 90 g/dL, or a weight-based dose computed from pounds read as kilograms [authoring judgment]. A free-text unit ("mmhg", "mm Hg") that does not resolve to a code cannot be checked. [authoring judgment]

## 10. Observables and measurement
Not observed; validated by parsing the unit code against the vocabulary and checking its kind [S1, high].

## 11. Temporal behaviour
Not warranted: units are fixed conventions whose definitions change only by rare international redefinition, outside any patient time scale.

## 12. Clinical reasoning use
Question: in which unit is this value, and is it compatible with the threshold I am applying? Ignoring it leads to ten-fold errors when hospitals using g/L and g/dL exchange haemoglobin values. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a unit is a convention for expressing values and is not targeted by any drug or treatment.

## 14. Non-biological realization
Units in an engineering telemetry system (bar, kPa, psi), coded in UCUM or QUDT [S1, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A unit u has kind k(u) and an affine map to the coherent unit of k: x_coherent = a_u·x_u + b_u. For ratio-scale kinds b_u = 0. Conversion between units u₁, u₂ of the same kind: x₂ = (a₁·x₁ + b₁ − b₂)/a₂.

## 16. Parameters and ranges
- millimetre of mercury in pascals | a_mmHg | about 133.322 | Pa per mmHg | [S3, high]
- centimetre of water per millimetre of mercury | r_cmH2O | about 1.36 | cmH2O per mmHg | [S4, high]

## 17. Computational realization
A `Unit` lookup in a UCUM library behind RT04 (type and unit checker), which parses codes, checks kinds and performs conversions. RT03 (ontology and profile resolver) supplies the profile's admissible units. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a unit as an argument; units are enforced by RT04 beneath the predicate layer.

## 19. Executable check
`parse_unit(code)` refuses a code that does not parse in UCUM, refuses a unit whose kind differs from the property's kind, and refuses conversion between units of different kinds.

## 20. Falsifier
If free-text units in a profile produced no more interpretation errors than coded UCUM units, the preference for a coded external vocabulary would not be justified for that profile.

## 21. Competency questions
- Which UCUM code expresses this value?
- Can this value in g/L be compared with a threshold in g/dL, and by what factor?

## 22. Axiom bindings
- A27 External reuse: units are reused from UCUM and the SI, not minted.
- A34 Semantic determinacy: a computable profile defines units for every quantitative value.
- A43 Unit compatibility: comparison requires compatible units or validated conversion.

## 23. Source register
- S1: Schadow G and McDonald CJ, The Unified Code for Units of Measure (UCUM), Regenstrief Institute and the UCUM Organization, ucum.org (specification version not verified). Verified 2026-12-18.
- S2: Regenstrief Institute, LOINC Users' Guide, online edition at loinc.org (section "Major parts of a LOINC term"); release version not pinned, example units. Verified 2026-12-18.
- S3: Bureau International des Poids et Mesures, 2006, The International System of Units (SI Brochure), 8th edition, Table 8, other non-SI units (lists the millimetre of mercury, 1 mmHg ≈ 133.322 Pa); page not verified. Verified 2026-12-18.
- S4: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (ISBN 978-0-323-59712-8), pressure measurement and units; chapter/page not verified. Verified 2026-12-18.

## 24. Known gaps and limitations
"Preferably reused" leaves profiles free to mint local units; the record recommends refusal of non-UCUM units in consequence-bearing use. Counts per time (heart rate, respiratory rate) have the dimension of frequency; UCUM annotations distinguish them only informally.
Source check 2026-12-18: S3 re-cited from the SI Brochure 9th edition (2019) to the 8th edition (2006), because the millimetre of mercury was found in the 8th edition's Table 8 but not in the 9th edition's list of accepted non-SI units.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
