---
id: BCSO:0613
label: Allometric scaling
module: M21
parent: BCSO:0509
constraints: A31, A39, A45, A50
predicates: none
links:
  - BCSOR:103 BCSO:0577 | is about: clearance is scaled with body weight to an exponent near 0.75
  - BCSOR:103 BCSO:0583 | is about: volume of distribution is scaled with body weight to an exponent near 1
  - BCSOR:025 BCSO:0422 | contributes to: scaled parameters are the starting point for model-informed paediatric and first-in-human dose selection
  - BCSOR:066 BCSO:0213 | size scaling alone fails where maturation, protein binding or pathway differences dominate (neonates, cross-species metabolism)
  - BCSOR:086 BCSO:0264 | carrying a parameter from adults to children, or from animals to humans, rests on a transportability assumption
---
# BCSO:0613 Allometric scaling

## 1. Identity
ID BCSO:0613, label Allometric scaling, module M21 Pharmacokinetics & Exposure, parent BCSO:0509 Scaling relation (RC-3.0 Tier 3 addition).
Definition: "Power-law relation between a kinetic parameter and body size used to extrapolate across individuals or species."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a fitted or theory-based relation P = a·W^b. Parent Scaling relation (BCSO:0509) fits; this class narrows it to kinetic parameters and body size. [authoring judgment]

## 3. Scope and distinctions
An instance is one declared power relation for one parameter, one size measure and one population span: clearance scaled to (WT/70)^0.75 from adults to children over 2 years [S1, moderate].
- Scaling relation BCSO:0509 (parent): any size or resource relation; this one is restricted to disposition parameters.
- Kinetic covariate BCSO:0601: body weight is the covariate; allometric scaling is one functional form for its effect. Test: a linear or categorical weight effect is a covariate model but not allometric.
- Dose adjustment BCSO:0401: the action; scaling only supplies the predicted parameter.
- Body-surface-area dose conversion: a scaling with exponent about 0.67 applied to dose rather than to a kinetic parameter (FDA starting-dose method) [S2, high].

## 4. Necessary conditions
- A kinetic parameter as the dependent quantity.
- A body size measure (weight, lean weight, surface area) as the independent quantity.
- A power-law form with a declared exponent and reference size.
- A declared span of sizes or species over which it is applied.

## 5. Required attributes
- `parameter_ref`, `size_measure`, `exponent`, `reference_size`, `reference_value`, `population_span` (age, species), `maturation_term` (present or not), `basis` (theory-fixed or estimated).

## 6. Connections
- is_a BCSO:0509 Scaling relation (parent).
- is about (BCSOR:103) BCSO:0577 Clearance (exponent about 0.75) and BCSO:0583 Volume of distribution (exponent about 1).
- contributes to (BCSOR:025) BCSO:0422 Model-informed dose individualization: paediatric and first-in-human doses start from scaled parameters.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: invalid where maturation or species-specific metabolism dominates.
- depends on assumption (BCSOR:086) BCSO:0264 Transportability assumption: that disposition differs between the source and target groups only by size.

## 7. Domain profile bindings
Not warranted: allometric scaling is a model relation with no clean code in clinical, laboratory or anatomical terminologies.

## 8. Physiological exemplar
A 20 kg child given an agent with adult clearance 10 L/h at 70 kg: predicted CL = 10·(20/70)^0.75 = about 3.9 L/h, versus 2.9 L/h by linear per-kg scaling, so per-kg doses in children are higher than adult per-kg doses [S1, moderate] [authoring judgment]. In the shock exemplar, noradrenaline is titrated to MAP, so scaling sets only a starting rate and the dose is ordered per kg or as a fixed rate [S3, high] [authoring judgment].

## 9. Failure and pathophysiology
In neonates and infants, enzyme and renal maturation lower clearance below the size prediction; omitting a maturation function overdoses them [S1, moderate]. Across species, scaling fails for agents with species-specific metabolism or binding; the first-in-human method therefore adds a safety factor [S2, high]. In obesity, total weight overstates clearance-relevant size for many agents. [authoring judgment]

## 10. Observables and measurement
The exponent is estimated by regressing log parameter on log size across individuals or species, or fixed from theory (0.75 for clearance, 1 for volume) and tested by goodness of fit [S1, moderate].

## 11. Temporal behaviour
Within one individual the relation tracks growth over months to years; the maturation term approaches adult values over the first years of life [S1, moderate].

## 12. Clinical reasoning use
Question: what dose gives a child, or the first human, the exposure seen in the reference group? Ignoring it (linear per-kg scaling) underdoses small children for clearance-driven exposure and, without maturation, overdoses neonates. [authoring judgment] Paediatric dose finding is a named reason for the class [S1, moderate].

## 13. Intervention and pharmacological evidence
FDA guidance converts animal no-adverse-effect doses to human-equivalent doses by body surface area, then applies a default safety factor of 10 [Evidence: guideline] [S2, high]. Allometric scaling with maturation for paediatric clearance is supported by pooled population analyses [Evidence: observational] [S1, moderate].

## 14. Non-biological realization
Scaling laws in computing: processing throughput or loss modelled as a power law of model size or compute, used to predict a larger instance from smaller ones. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
P_i = P_ref·(W_i/W_ref)^b. For clearance b = 0.75, for volume b = 1, so the half-life scales as W^0.25. With maturation: CL_i = CL_ref·(W_i/70)^0.75·F_mat(PMA). Human-equivalent dose (mg/kg) = animal dose (mg/kg)·(W_animal/W_human)^0.33. [S1, moderate] [S2, high]

## 16. Parameters and ranges
- allometric exponent for clearance on body weight | theta_WT_CL | 0.75 | dimensionless | [S1, moderate]
- allometric exponent for volume on body weight | theta_WT_V | 1 | dimensionless | [S1, moderate]
- reference body weight used for scaling | WT_ref | 70 | kg | [S1, moderate]
- body-surface-area exponent for human-equivalent dose | b_BSA | about 0.67 | dimensionless | [S2, high]
- default safety factor on human-equivalent dose | SF_FIH | 10 | dimensionless | [S2, high]

## 17. Computational realization
A `ScalingRelation{parameter, size_measure, exponent, W_ref, P_ref, span, maturation}` attached to a kinetic model. RT07 (reasoning engine) computes individual parameters; RT05 (semantic validator) refuses application outside the declared span or below the age where maturation is required (A31, A50); RT04 checks size units. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Scaled parameters feed exposure predictions that P007 ActionAdmissible uses to screen a first dose in a new population. [authoring judgment]

## 19. Executable check
`scale(P_ref, W, W_ref, b)` returns P with unit. It refuses a weight outside the declared span, refuses a neonate or infant without a maturation term, refuses an exponent for a parameter it was not declared for, and refuses weight in lb against a kg reference.

## 20. Falsifier
If, in a pooled paediatric analysis over 2 to 18 years, clearance scaled linearly with weight (exponent near 1) with no maturation or obesity explanation, the 0.75 exponent in this record would be wrong for that agent class.

## 21. Competency questions
- What clearance should be predicted for this child from adult data?
- Is this patient inside the size and age span over which the relation was derived?
- What human starting dose follows from this animal dose?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the span and the maturation limit are declared.
- A39 Model-error allowance: the exponent is an approximation; individual agents deviate.
- A45 Reference contextuality: the relation names its reference size and population.
- A50 Transportability burden: carrying parameters across ages or species carries the burden of the assumption.

## 23. Source register
- S1: Anderson BJ and Holford NHG, 2008, Mechanism-based concepts of size and maturity in pharmacokinetics, Annual Review of Pharmacology and Toxicology 48:303 to 332.
- S2: US Food and Drug Administration, 2005, Guidance for Industry: Estimating the Maximum Safe Starting Dose in Initial Clinical Trials for Therapeutics in Adult Healthy Volunteers.
- S3: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, dosage and administration.

## 24. Known gaps and limitations
The definition says "kinetic parameter", but the most used regulatory scaling (body surface area for first-in-human dose) scales dose, not a kinetic parameter; the record notes it in field 3 rather than claiming it as an instance. Whether 0.75 is a universal exponent is contested; the record treats it as a default. Release finding: BCSOR:086 depends on assumption has a causal claim as its domain, and a scaling relation is a predictive claim; it is used because no "assumes" relation exists for predictive models.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
