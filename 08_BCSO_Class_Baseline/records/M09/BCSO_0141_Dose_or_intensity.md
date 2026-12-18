---
id: BCSO:0141
label: Dose or intensity
module: M09
parent: Information content entity
constraints: A34, A42, A43
predicates: none
links:
  - BCSOR:077 BCSO:0240 | has quantity kind: each dose declares what kind of quantity it is (mass, volume, rate, ratio)
  - BCSOR:079 BCSO:0242 | has unit: each dose carries a unit
  - BCSOR:018 BCSO:0152 | constrained by: dose is chosen within a therapeutic window
  - BCSOR:018 BCSO:0049 | constrained by: resource-level doses are limited by available capacity, such as blood bank stock
---
# BCSO:0141 Dose or intensity

## 1. Identity
ID BCSO:0141, label Dose or intensity, module M09 Intervention & Treatment Logic, RC-3.0 parent Information content entity.
RC-3.0 definition: "Specified magnitude, rate, frequency, strength, or resource level of an intervention."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: the specification of how much of an intervention, not the delivered amount itself. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance specifies quantity for one intervention: tranexamic acid 1 g over 10 minutes; noradrenaline 0.1 micrograms per kg per minute; plasma to red cell ratio 1:1; crystalloid bolus 1 L; a target systolic pressure that sets resuscitation intensity.
- Intervention duration BCSO:0142: how long. Dose is how much, how fast or how often.
- Therapeutic window BCSO:0152: the admissible range; the dose is a point or schedule within it.
- Control effort BCSO:0042: the internal system's effort. Dose is the external input.
- Delivered or measured exposure (drug level, units actually given) is an observation of the dose, kept separate (A03).

## 4. Necessary conditions
- Attached to a specific intervention.
- A magnitude with quantity kind and unit (or declared unitless, such as a ratio).

## 5. Required attributes
- `intervention_ref`, `dimension` (magnitude, rate, frequency, strength, resource level), `value`, `quantity_kind`, `unit`, `basis` (fixed, per kg, per m², titrated to target), `titration_rule` if titrated, `route`, `time`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: mass for tranexamic acid, mass rate per body mass for noradrenaline.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: g, mL, micrograms/kg/min.
- constrained by (BCSOR:018) BCSO:0152 Therapeutic window: resuscitation intensity limited to a systolic pressure of about 80 to 90 mmHg in uncontrolled bleeding.
- constrained by (BCSOR:018) BCSO:0049 Available capacity: a massive transfusion protocol's ratio can only be delivered if the products are available.
- Incoming: Tolerance BCSO:0076 is moderated by it.

## 7. Domain profile bindings
Not warranted: dose is a neutral quantity specification, and units are bound through the unit-of-measure class rather than a separate dose code.

## 8. Physiological exemplar
Tranexamic acid in trauma: 1 g over 10 minutes followed by 1 g over 8 hours [S1, moderate] [S2, high]. ATLS recommends an initial crystalloid bolus of 1 L in adults, after which blood products are given if there is no response [S3, moderate]. Transfusion intensity in PROPPR was specified as a ratio of plasma, platelets and red cells, 1:1:1 versus 1:1:2 [S4, high].

## 9. Failure and pathophysiology
Too little dose fails to reach the target effect; too much causes harm. In haemorrhage, excessive crystalloid dilutes coagulation factors and raising pressure too high may disrupt clot, which is why intensity is capped [S1, moderate]. Unit errors (mg for micrograms) are a classic computational failure (A43). [authoring judgment]

## 10. Observables and measurement
The specified dose is read from the order; delivered dose from pump records and transfusion logs; exposure from drug levels where they exist [S1, moderate] [authoring judgment].

## 11. Temporal behaviour
Doses may be fixed, scheduled (frequency) or titrated over time against a response; a titration rule makes the dose a function of state. [authoring judgment]

## 12. Clinical reasoning use
Question: how much, how fast, against which response, and up to what limit? The error from ignoring the class is judging nonresponse without knowing whether exposure was adequate (A20 requires adequate exposure). [authoring judgment]

## 13. Intervention and pharmacological evidence
The tranexamic acid regimen of 1 g loading and 1 g over 8 hours is the one tested in CRASH-2 [Evidence: RCT] [S2, high] and recommended in guidelines [Evidence: guideline] [S1, moderate]. Restrictive red cell transfusion at a haemoglobin threshold of 7 g/dL was not inferior to a liberal threshold of 10 g/dL in critically ill patients [Evidence: RCT] [S5, high].

## 14. Non-biological realization
Rate limits, retry counts or the fraction of traffic sent to a canary are intensity settings on an operational intervention. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A dose is a quantity value q = (v, k, u) with value v, quantity kind k and unit u, or a schedule u(t) on [t_start, t_end]; for titrated doses u(t) = g(x(t)) with g the titration rule. Cumulative exposure is ∫ u(t) dt where meaningful.

## 16. Parameters and ranges
- tranexamic acid loading dose | D_load | 1 | g over 10 min | [S1, moderate]
- tranexamic acid maintenance infusion | D_maint | 1 | g over 8 h | [S1, moderate]
- initial adult crystalloid bolus in haemorrhagic shock | V_bolus | 1 | L | [S3, moderate]
- restrictive red cell transfusion threshold, critically ill | Hb_trigger | 7 | g/dL | [S5, high]

## 17. Computational realization
A typed `Dose` value attached to each intervention. RT04 (type and unit checker) refuses doses without quantity kind and unit and refuses unit-incompatible comparisons with windows or limits (A43); RT09 (assurance kernel) refuses a dose outside its therapeutic window without an authorized exception; RT11 (monitor) records delivered dose for adequacy-of-exposure checks. [authoring judgment]

## 18. Predicate roles
No release predicate names Dose or intensity. It enters P007 ActionAdmissible through the Safety and Resources terms, and adequacy of exposure is a precondition for reading nonresponse in P017 ReassessmentRequired [S6, high].

## 19. Executable check
`validate_dose(d)` refuses a dose with no unit or quantity kind, refuses a comparison with a window in incompatible units, and refuses a titrated dose with no titration rule or target.

## 20. Falsifier
If the declared dose dimension (for example mass per kg) did not predict exposure or effect better than an undeclared fixed amount across patients of different size, the per-kg specification would be wrong for that intervention.

## 21. Competency questions
- How much, how fast, and in what unit is this intervention given?
- Was exposure adequate before nonresponse is declared?
- Is the dose within the therapeutic window and the available resource?

## 22. Axiom bindings
- A34 Semantic determinacy: units, value domains and cardinality allow deterministic validation of doses.
- A42 Measurement determinacy: a quantitative dose declares quantity kind, value and unit.
- A43 Unit compatibility: comparing doses with limits requires compatible units.

## 23. Source register
- S1: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S2: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61); specific page not verified; verified 2026-12-18.
- S4: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.
- S5: Hébert PC et al., 1999, A multicenter, randomized, controlled clinical trial of transfusion requirements in critical care, New England Journal of Medicine 340(6):409 to 417.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007 and P017.

## 24. Known gaps and limitations
The definition merges five dimensions (magnitude, rate, frequency, strength, resource level) in one class; a profile must declare which one an instance specifies, because they have different units. A target-driven intensity (resuscitate to a systolic pressure) is a titration rule rather than a magnitude and fits awkwardly. No relation separates the specified dose from the delivered dose.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
