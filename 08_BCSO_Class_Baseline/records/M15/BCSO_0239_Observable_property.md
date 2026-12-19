---
id: BCSO:0239
label: Observable property
module: M15
parent: Quality or disposition
constraints: A03, A44, A45
predicates: none
links:
  - BCSOR:010 BCSO:0029 | the property is sensed by a sensor
  - BCSOR:011 BCSO:0030 | a latent property that cannot be read directly is estimated by an estimator
  - BCSOR:077 BCSO:0240 | has quantity kind: a quantitative property has a declared quantity kind
  - BCSOR:082 BCSO:0247 | has reference interval: the property is interpreted against a declared reference interval
---
# BCSO:0239 Observable property

## 1. Identity
ID BCSO:0239, label Observable property, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Quality or disposition.
RC-3.0 definition: "A property of a feature of interest that can be observed, measured, estimated, or categorized under a declared procedure."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality or disposition inhering in a feature of interest (systolic pressure of the circulation, lactate concentration of the blood). Parent Quality or disposition fits. The property exists whether or not it is observed; "observable" says only that a procedure exists. [authoring judgment]

## 3. Scope and distinctions
An instance is a property type bound to a feature: arterial systolic pressure, heart rate, lactate substance concentration in arterial blood, level of consciousness, skin perfusion.
- State variable BCSO:0017: the analytic variable that stands for the property in a model; a model may hold a state variable for a property that is not observable at all (latent blood volume).
- Quantity kind BCSO:0240: the dimensional kind (pressure, substance concentration); many properties share one kind.
- Quantity value BCSO:0241: one value of the property at one time.
- Observability BCSO:0111: the degree to which states can be inferred from available outputs; this class is the property itself.
- Indicator BCSO:0099: a property or derived measure used as a sign of something else; shock index is an indicator built from two observable properties.

## 4. Necessary conditions
- It inheres in a declared feature of interest. A property of nothing is not an instance.
- At least one procedure exists that can observe, measure, estimate or categorize it. Remove every procedure and it is a latent quantity, not an observable property.

## 5. Required attributes
- `property_type`, `feature_of_interest_ref`, `quantity_kind_ref` or `categorical_value_set`, `admissible_procedures[]`, `reference_interval_ref` where interpretation needs one (A45).

## 6. Connections
- is_a Quality or disposition (release parent, upper level).
- sensed by (BCSOR:010) BCSO:0029 Sensor: arterial pressure is sensed by baroreceptors inside the body and by a pressure transducer outside it.
- estimated by (BCSOR:011) BCSO:0030 Estimator: blood volume loss is a property usually estimated, not measured, at the bedside.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: pressure for systolic pressure, substance concentration for lactate.
- has reference interval (BCSOR:082) BCSO:0247 Reference interval: lactate in healthy resting adults.
- Incoming: Sensor BCSO:0029 observes it; Measurement act BCSO:0237 and Observation act BCSO:0236 observe it.

## 7. Domain profile bindings
In a clinical profile, SNOMED CT's Observable entity hierarchy and LOINC's component-property-system axes give clean codes for many observable properties; for example, LOINC distinguishes lactate in arterial blood from lactate in venous blood by its system axis [S1, high] [S2, high]. SOSA names the class ObservableProperty [S3, high].

## 8. Physiological exemplar
In the haemorrhage case the observable properties used at the bedside are heart rate (per minute), systolic and mean arterial pressure (mmHg), arterial lactate (mmol/L), haemoglobin concentration (g/dL), capillary refill time (s) and level of consciousness (GCS) [S4, high]. Blood volume, the property that matters most, is not directly observable in the emergency department and is estimated from these [S4, high].

## 9. Failure and pathophysiology
Reasoning fails when a convenient observable property is taken as the property of interest: heart rate is not control effort, and it can fall during phase II decompensation at roughly 30 percent blood loss [S5, moderate]. A second failure is merging properties that differ only by system (arterial against venous lactate). [authoring judgment]

## 10. Observables and measurement
Each property lists its admissible procedures and units: systolic pressure by oscillometric cuff or arterial catheter in mmHg; lactate by amperometric analyser in mmol/L; level of consciousness by GCS, an ordinal 3 to 15 score [S4, high] [S6, high].

## 11. Temporal behaviour
Properties change at their own rates: arterial pressure beat to beat, lactate over minutes to hours, haemoglobin over hours after a bleed [S4, high]. The sampling interval must match that rate. [authoring judgment]

## 12. Clinical reasoning use
Question: which property was actually observed, and is it the property the decision needs? Ignoring the class leads to proxy substitution: treating the normalization of an easy observable (pressure) as normalization of the property of interest (perfusion). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: interventions target the physiological quality itself under classes such as Regulated variable, not its status as observable.

## 14. Non-biological realization
Air temperature of a room, or request latency of a web service, each with declared procedures [S3, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A function x_p: F × T → V_k, from feature and time to the value space of quantity kind k (or a categorical set), with a set Π_p of procedures each defining an observation map h_π: V_k → V_obs. The property is observable if Π_p is non-empty.

## 16. Parameters and ranges
- Glasgow Coma Scale range | GCS | 3 to 15 | ordinal score points | [S6, high]
- blood volume loss at which phase II sympathoinhibition typically appears | L_phaseII | about 30 | percent of blood volume | [S5, moderate]

## 17. Computational realization
A `ObservableProperty` entry in the profile's vocabulary, resolved by RT03 (ontology and profile resolver) to its quantity kind, value set, admissible procedures and reference interval. RT04 (type and unit checker) uses the quantity kind to accept or refuse a value's unit. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes an observable property as an argument; properties enter predicates through state variables and measurement records.

## 19. Executable check
`validate_property(p)` refuses a property with no feature of interest, refuses a property with no admissible procedure (it should be modelled as a latent state variable), and refuses a value whose quantity kind differs from the property's.

## 20. Falsifier
If the same property name observed by two admissible procedures gave values that could never be reconciled even after accounting for procedure, the record's claim that both observe one property would be wrong; they are two properties.

## 21. Competency questions
- Which property, on which feature, does this value describe?
- Can this property be observed directly, or must it be estimated?
- Is heart rate here being used as a stand-in for a property it does not measure?

## 22. Axiom bindings
- A03 Observation-state separation: the property is distinct from any observation of it.
- A44 Procedure dependence: admissible procedures are listed per property because they change results.
- A45 Reference contextuality: the property's reference interval names its population and method.

## 23. Source register
- S1: SNOMED International, SNOMED CT Editorial Guide, online edition at docs.snomed.org, Domain specific modeling, Observable entity (continuously updated; version not pinned). Verified 2026-12-18.
- S2: Regenstrief Institute, LOINC Users' Guide, online edition at loinc.org (section "Major parts of a LOINC term"); release version not pinned, six-axis model. Verified 2026-12-18.
- S3: W3C and OGC, 2017, Semantic Sensor Network Ontology (SOSA/SSN), W3C Recommendation 19 October 2017.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago, ACS; shock chapter, chapter/page not verified. Verified 2026-12-18.
- S5: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S6: Teasdale G and Jennett B, 1974, Assessment of coma and impaired consciousness: a practical scale, Lancet 2(7872):81 to 84.

## 24. Known gaps and limitations
The definition includes "estimated", which blurs the boundary with latent state variables: blood volume can be "estimated under a declared procedure" from other observations. The record treats a property as observable only when a procedure acts on the feature itself; inference from other properties belongs to Estimator BCSO:0030. The relation BCSOR:077 is declared for measurement records and state variables, so its use from a property stretches the domain slightly.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
