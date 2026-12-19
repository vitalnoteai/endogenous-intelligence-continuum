---
id: BCSO:0240
label: Quantity kind
module: M15
parent: Information content entity
constraints: A27, A34, A43
predicates: none
links:
  - BCSOR:079 BCSO:0242 | has unit: a quantity kind admits a set of compatible units
  - BCSOR:080 BCSO:0243 | has scale: a quantity kind is interpreted on a declared scale type
---
# BCSO:0240 Quantity kind

## 1. Identity
ID BCSO:0240, label Quantity kind, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A kind of measurable quantity that determines dimensional meaning and compatible units."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a type label carrying a dimension and comparison rules, not a property of any particular thing. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a kind such as pressure, substance concentration, mass concentration, frequency (rate per time), volume, time, or dimensionless ratio.
- Unit of measure BCSO:0242: a particular unit (mmHg, kPa) for expressing values of a kind. Test: can it be converted to another unit of the same kind? Then it is a unit.
- Observable property BCSO:0239: a property of a feature (systolic pressure of the circulation); the kind is shared by many properties (all pressures).
- Measurement scale BCSO:0243: governs interpretation (ratio, interval, ordinal); a kind fixes dimension, the scale fixes admissible operations.
- Quantity value BCSO:0241: one value of a kind.
- Same dimension, different kinds: heart rate and radioactive decay rate both have dimension T⁻¹ but are different kinds; dimension alone does not license comparison [S1, high].

## 4. Necessary conditions
- A dimension (possibly dimension one) or, for counts and dimensionless ratios, an explicit declaration of what is counted or what is divided by what.
- A set of compatible units, or a declared unitless status.

## 5. Required attributes
- `kind_id`, `dimension` vector over SI base dimensions, `compatible_units[]`, `default_unit`, `external_ref` (QUDT or similar) (A27).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has unit (BCSOR:079) BCSO:0242 Unit of measure: pressure admits mmHg, kPa and cmH2O.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: pressure is a ratio-scale kind; a score kind such as consciousness level is ordinal.
- Incoming: Interface BCSO:0006, State variable BCSO:0017 and Functional performance BCSO:0025 declare a quantity kind; Observable property BCSO:0239 has one.

## 7. Domain profile bindings
The VIM entry "kind of quantity" and the QUDT QuantityKind vocabulary are the alignment targets; reuse rather than mint (A27) [S1, high] [S2, moderate]. LOINC's property axis (for example SCnc substance concentration, MCnc mass concentration, Pres pressure) is a clean match within a laboratory profile [S3, high].

## 8. Physiological exemplar
In the haemorrhage case: arterial pressure is the kind pressure (dimension M L⁻¹ T⁻²); lactate is substance concentration (N L⁻³); haemoglobin is usually reported as mass concentration (g/dL) but may be reported as substance concentration (mmol/L) [S3, high]. Shock index, heart rate divided by systolic pressure, is reported as a dimensionless number although its true dimension is T⁻¹ divided by pressure; it is meaningful only with the units it was defined in (beats per minute and mmHg) [S4, moderate] [authoring judgment].

## 9. Failure and pathophysiology
Reasoning fails when values of different kinds are compared because they share a number: a haemoglobin of 7 in mmol/L (about 11 g/dL) is very different from 7 g/dL, the restrictive transfusion threshold [S5, high] [authoring judgment]. A computed index with hidden dimension (shock index) breaks silently if a source switches pressure units to kPa. [authoring judgment]

## 10. Observables and measurement
Not observed; it is declared in the profile and checked by dimensional analysis [S1, high].

## 11. Temporal behaviour
Not warranted: a quantity kind is a timeless type declaration whose meaning does not change with the system's state or time.

## 12. Clinical reasoning use
Question: are these two values the same kind of quantity, and can they be compared or combined? Ignoring it leads to mixing mass and substance concentrations of haemoglobin across laboratories, or to applying a mg/dL lactate threshold to a mmol/L value (18 mg/dL is about 2 mmol/L) [S6, high].

## 13. Intervention and pharmacological evidence
Not warranted: a quantity kind is a semantic type and is never the target of a treatment or drug.

## 14. Non-biological realization
Power, data rate and latency kinds in a network management system, each with its own compatible units [S2, moderate]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A kind k has a dimension vector d(k) ∈ ℤ⁷ over the SI base dimensions (L, M, T, I, Θ, N, J) and a semantic tag τ(k). Two quantities are comparable only if d(k₁) = d(k₂) and τ(k₁) = τ(k₂), or an explicit validated conversion exists between them (A43).

## 16. Parameters and ranges
- restrictive transfusion threshold, haemoglobin mass concentration | Hb_thr | 7 | g/dL | [S5, high]
- lactate threshold in mass concentration equivalent to 2 mmol/L | lac_thr_mass | about 18 | mg/dL | [S6, high]

## 17. Computational realization
A `QuantityKind` entry resolved by RT03 (ontology and profile resolver) from an external vocabulary. RT04 (type and unit checker) refuses arithmetic or comparison across incompatible kinds and refuses a unit outside the kind's compatible set. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a quantity kind as an argument; it acts beneath the predicates as a type constraint enforced by RT04.

## 19. Executable check
`compatible(k1, k2)` returns TRUE only for equal dimension and tag. The checker refuses comparison of heart rate with a decay rate despite equal dimension, refuses a threshold in mg/dL against a value in mmol/L without a declared conversion, and refuses a dimensionless index whose source units differ from those it was defined with.

## 20. Falsifier
If a profile could compare and threshold values safely using dimension alone, with no case where equal dimension but different kind caused an error, the semantic tag required here would be unnecessary.

## 21. Competency questions
- Is this haemoglobin a mass or a substance concentration?
- Can heart rate and this threshold be compared directly?
- Which units are admissible for this kind?

## 22. Axiom bindings
- A27 External reuse: kinds are aligned to VIM and QUDT rather than minted.
- A34 Semantic determinacy: a computable profile declares the kind of every quantity.
- A43 Unit compatibility: comparison and arithmetic require compatible kinds.

## 23. Source register
- S1: JCGM 200:2012, International vocabulary of metrology, basic and general concepts and associated terms (VIM), 3rd edition, entries 1.2 kind of quantity and 1.7 quantity dimension. Verified 2026-12-18.
- S2: QUDT.org, Quantities, Units, Dimensions and Data Types (QUDT) ontologies, Quantity Kinds vocabulary, release 2.1, qudt.org. Verified 2026-12-18.
- S3: Regenstrief Institute, LOINC Users' Guide, online edition at loinc.org (section "Major parts of a LOINC term"); release version not pinned, property axis. Verified 2026-12-18.
- S4: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? Critical Care 17(4):R172.
- S5: Hébert PC et al., 1999, A multicenter, randomized, controlled clinical trial of transfusion requirements in critical care, New England Journal of Medicine 340(6):409 to 417.
- S6: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.

## 24. Known gaps and limitations
The relation set has no "has dimension" relation, so dimension is an attribute, not a link. BCSOR:079 is declared from quantity values and state variables to units; using it from a kind to its compatible units stretches the domain. Shock index exposes a gap: the RC-2.2 core, carried into RC-3.0 has no way to say that a "dimensionless" index is unit-dependent.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
